"""Knopf-Karten für Hermes und das ELIZA-Menü.

Das Plugin sendet eine Rückfrage als Karte mit Knöpfen (``send_actions``) und merkt sie sich
unter ihrer ``seq``. Die erste Antwort des Besitzers (``action_reply``) nimmt die Karte aus dem
Speicher; jede weitere Antwort auf dieselbe Karte findet sie nicht mehr und bewirkt nichts.
"""

from __future__ import annotations

import re
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Awaitable, Callable, Literal, Optional

# Eine Karte ist immer eine einzige Nachricht (Grenze der Bridge), nie in Stücken
CARD_TEXT_LIMIT = 4000
BUTTON_LABEL_LIMIT = 80
# Höchstens acht Knöpfe je Karte (Bridge); eine Rückfrage braucht zusätzlich «Andere Antwort …»
MAX_BUTTONS = 8
ELLIPSIS = "…"

# Texte auf der Karte
CARD_INVALID = "Diese Rückfrage ist nicht mehr gültig."
OUTCOME_EXPIRED = "⏱ Abgelaufen"
OUTCOME_TYPE_ANSWER = "✍️ Schreib deine Antwort als Nachricht."
CLARIFY_OTHER_ID = "other"
CLARIFY_OTHER_LABEL = "Andere Antwort …"
SLASH_LABELS = {"once": "Einmal", "always": "Immer", "cancel": "Abbrechen"}

# Offene Karten begrenzen: Eine Bestätigung läuft in Hermes ab, ohne dass das Plugin davon erfährt
MAX_OPEN_CARDS = 256
# Geschlossene Karten merken, damit eine späte Antwort das Ergebnis nicht überschreibt
MAX_CLOSED_CARDS = 1024


def fit_text(text: str, limit: int = CARD_TEXT_LIMIT) -> str:
    """Auf ``limit`` Zeichen kürzen: zehn Zeichen Luft und «…» (4000 → 3990 plus «…»)."""
    if len(text) <= limit:
        return text
    return text[: max(0, limit - 10)] + ELLIPSIS


def with_outcome(text: str, outcome: str) -> str:
    """Kartentext mit dem Ergebnis darunter; gekürzt wird der Text, nie das Ergebnis."""
    tail = f"\n\n{outcome}"
    return fit_text(text, CARD_TEXT_LIMIT - len(tail)) + tail


def utf16_len(text: str) -> int:
    """Länge in UTF-16-Einheiten (so zählen Core und Bridge; ein Emoji zählt doppelt)."""
    return len(text.encode("utf-16-le", "surrogatepass")) // 2


def clarify_choice_text(choice) -> str:
    """Auswahl einer Rückfrage zur Anzeige. Hermes hängt «(Recommended)» fest auf Englisch an die
    erste Auswahl (tools/clarify_tool.py); aufgelöst wird weiterhin mit Hermes' Wortlaut."""
    return re.sub(r"\(Recommended\)\s*$", "(empfohlen)", str(choice), flags=re.IGNORECASE)


def button_label(text: str) -> str:
    """Knopf-Beschriftung, höchstens 80 UTF-16-Einheiten (gekürzt mit «…»).

    Gekürzt wird zeichenweise, damit kein Surrogat-Paar zerschnitten wird.
    """
    label = " ".join(str(text).split())
    if utf16_len(label) <= BUTTON_LABEL_LIMIT:
        return label
    kept: list[str] = []
    used = 0
    budget = BUTTON_LABEL_LIMIT - utf16_len(ELLIPSIS)
    for char in label:
        width = utf16_len(char)
        if used + width > budget:
            break
        kept.append(char)
        used += width
    return "".join(kept) + ELLIPSIS


@dataclass
class ChoicePicker:
    """Hermes liefert Werte und Callback. Der Chat kennt nur Indizes der sichtbaren Seite."""

    title: str
    choices: list[dict]
    # Menübefehle gehen über den normalen Nachrichteneingang, ohne Hermes-Callback.
    on_choice_selected: Optional[Callable[[str, str], Awaitable[str]]]
    cancel: bool = True
    page: int = 0
    started: float = field(default_factory=time.monotonic)

    def page_content(self) -> tuple[str, dict[str, str]]:
        size = MAX_BUTTONS - int(self.cancel)
        if len(self.choices) > size:
            size -= 2
        pages = (len(self.choices) + size - 1) // size
        start = self.page * size
        title = self.title
        if pages > 1:
            title += f" ({self.page + 1}/{pages})"
        labels = {}
        for index, choice in enumerate(self.choices[start:start + size], start):
            label = str(choice.get("label") or choice["value"])
            if choice.get("is_current"):
                label = "✓ " + label
            if utf16_len(label) > BUTTON_LABEL_LIMIT:
                # Hinweise zu Kosten und ähnlich beginnende lange Namen lesbar lassen.
                title += f"\n{index + 1}. {label}"
                label = f"{index + 1}. {label}"
            labels[f"c{index}"] = button_label(label)
        if self.page:
            labels["prev"] = "← Vorherige Seite"
        if self.page + 1 < pages:
            labels["next"] = "Nächste Seite →"
        if self.cancel:
            labels["cancel"] = "Abbrechen"
        return fit_text(title), labels


@dataclass
class ModelPicker:
    """Ein Dialog für das Thema des /model-Befehls. Jede Seite ist eine neue Einmal-Karte."""

    providers: list[dict]
    current_model: str
    current_provider: str
    on_model_selected: Callable[[str, str, str], Awaitable[str]]
    provider_index: Optional[int] = None
    page: int = 0
    provider_page: int = 0
    pending_model: Optional[str] = None
    started: float = field(default_factory=time.monotonic)

    def __post_init__(self):
        if len(self.providers) == 1:
            self.provider_index = 0

    def navigate(self, button: str) -> None:
        if button == "next":
            self.page += 1
        elif button == "prev":
            self.page -= 1
        elif button == "back":
            self.provider_index = None
            self.page = self.provider_page
        else:  # p<Index>
            self.provider_page = self.page
            self.provider_index = int(button[1:])
            self.page = 0

    def page_content(self) -> tuple[str, dict[str, str]]:
        """Nur Indizes reisen als Knopf-ID. Lange Modellnamen bleiben für Hermes vollständig."""
        labels = {}
        provider = self.providers[self.provider_index] if self.provider_index is not None else None
        if provider is None:
            title = "Anbieter auswählen"
            entries = [p.get("name") or p["slug"] for p in self.providers]
        else:
            title = f"Modell auswählen · {provider.get('name') or provider['slug']}"
            entries = provider["models"]

        back = provider is not None and len(self.providers) > 1
        capacity = MAX_BUTTONS - 1 - int(back)  # Abbrechen, ggf. zurück zu den Anbietern
        size = capacity if len(entries) <= capacity else capacity - 2
        pages = (len(entries) + size - 1) // size
        if pages > 1:
            title += f" ({self.page + 1}/{pages})"
        text = f"{title}\nAktuell · {self.current_model or '–'} ({self.current_provider or '–'})"
        if provider is not None and provider.get("plan_line"):
            text += f"\n{provider['plan_line']}"
        start = self.page * size
        for index in range(start, min(start + size, len(entries))):
            name = entries[index]
            if provider is None:
                entry = self.providers[index]
                active = entry.get("is_current") or entry["slug"] == self.current_provider
                key = f"p{index}"
            else:
                active = name == self.current_model and (
                    provider.get("is_current") or provider["slug"] == self.current_provider
                )
                tag = provider.get("model_labels", {}).get(name)
                if tag:
                    name = f"{name} ({tag})"
                key = f"m{index}"
            label = ("✓ " if active else "") + name
            # Auch ähnlich beginnende lange IDs sollen sich unterscheiden lassen.
            if utf16_len(label) > BUTTON_LABEL_LIMIT:
                label = f"{label[:24]}…{label[-14:]}"
            labels[key] = button_label(label)
        if self.page:
            labels["prev"] = "← Vorherige Seite"
        if self.page + 1 < pages:
            labels["next"] = "Nächste Seite →"
        if back:
            labels["back"] = "← Anbieter"
        labels["cancel"] = "Abbrechen"
        return fit_text(text), labels


@dataclass
class Card:
    """Eine offene Karte: was sie fragt und wie eine Antwort in Hermes aufgelöst wird."""

    kind: Literal["approval", "clarify", "slash", "model", "choice"]
    chat_id: str
    topic: Optional[str]
    text: str  # wie gesendet (Klartext, gekürzt)
    labels: dict[str, str]  # Knopf-ID → Beschriftung; nur diese Knöpfe gelten
    session_key: str
    request_id: Optional[str] = None  # Freigabe: genau diese Anfrage in tools.approval
    ref_id: Optional[str] = None  # Rückfrage: clarify_id; Bestätigung: confirm_id, Modell: session_key
    picker: Optional[ModelPicker] = None
    choice: Optional[ChoicePicker] = None


class CardStore:
    """Offene Karten nach ``seq``. ``pop`` nimmt eine Karte heraus und merkt sie als geschlossen."""

    def __init__(self, max_open: int = MAX_OPEN_CARDS, max_closed: int = MAX_CLOSED_CARDS) -> None:
        self._open: OrderedDict[int, Card] = OrderedDict()
        self._closed: OrderedDict[int, None] = OrderedDict()
        self._max_open = max_open
        self._max_closed = max_closed

    def put(self, seq: int, card: Card) -> None:
        self._open[seq] = card
        self._closed.pop(seq, None)
        while len(self._open) > self._max_open:
            # Die älteste Karte vergessen; eine Antwort darauf gilt dann als «nicht mehr gültig»
            self._open.popitem(last=False)

    def get(self, seq: int) -> Optional[Card]:
        return self._open.get(seq)

    def pop(self, seq: int) -> Optional[Card]:
        card = self._open.pop(seq, None)
        if card is not None:
            self._closed[seq] = None
            while len(self._closed) > self._max_closed:
                self._closed.popitem(last=False)
        return card

    def pop_by_ref(self, ref_id: str, kind: Optional[str] = None) -> Optional[tuple[int, Card]]:
        """Karte zu einer clarify_id oder confirm_id (optional nur dieser Art) herausnehmen."""
        for seq, card in self._open.items():
            if card.ref_id == ref_id and (kind is None or card.kind == kind):
                self.pop(seq)
                return seq, card
        return None

    def was_closed(self, seq: int) -> bool:
        """Schon beantwortet oder vom Plugin geschlossen (nicht nur unbekannt)."""
        return seq in self._closed
