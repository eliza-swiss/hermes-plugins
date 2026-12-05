"""Knopf-Karten (Stufe 3): Freigaben, Rückfragen und Bestätigungen von Hermes.

Das Plugin sendet eine Rückfrage als Karte mit Knöpfen (``send_actions``) und merkt sie sich
unter ihrer ``seq``. Die erste Antwort des Besitzers (``action_reply``) nimmt die Karte aus dem
Speicher; jede weitere Antwort auf dieselbe Karte findet sie nicht mehr und bewirkt nichts.
"""

from __future__ import annotations

import re
from collections import OrderedDict
from dataclasses import dataclass
from typing import Literal, Optional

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
class Card:
    """Eine offene Karte: was sie fragt und wie eine Antwort in Hermes aufgelöst wird."""

    kind: Literal["approval", "clarify", "slash"]
    chat_id: str
    topic: Optional[str]
    text: str  # wie gesendet (Klartext, gekürzt)
    labels: dict[str, str]  # Knopf-ID → Beschriftung; nur diese Knöpfe gelten
    session_key: str
    request_id: Optional[str] = None  # Freigabe: genau diese Anfrage in tools.approval
    ref_id: Optional[str] = None  # Rückfrage: clarify_id; Bestätigung: confirm_id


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
