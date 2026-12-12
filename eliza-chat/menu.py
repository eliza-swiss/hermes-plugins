"""ELIZA-Menü. Die Auswahl enthält nur Befehle, die wieder durch das Gateway laufen."""

from __future__ import annotations

import re


def options(*items: tuple[str, str]) -> list[dict]:
    return [{"value": command, "label": label} for command, label in items]


MAIN = options(
    ("/model --session", "🧠 Modell wählen"),
    ("/reasoning", "💭 Denkintensität"),
    ("/fast", "⚡ Geschwindigkeit"),
    ("/voice status", "🎙 Sprachausgabe"),
    ("/menu info", "📊 Verbrauch und Status"),
    ("/menu skills", "📚 Skills"),
    ("/sessions full", "💬 Sitzungen"),
    ("/menu settings", "⚙️ Weitere Einstellungen"),
)

SETTINGS = options(
    ("/personality", "Persönlichkeit"),
    ("/busy", "Neue Nachrichten während der Arbeit"),
    ("/help", "Hilfe"),
    ("/menu", "← Hauptmenü"),
)
INFO = options(
    ("/usage", "Verbrauch und Limits"),
    ("/context", "Kontextfenster"),
    ("/insights", "Nutzungsstatistik"),
    ("/menu", "← Hauptmenü"),
)
VOICE = options(
    ("/voice on", "Sprachnachrichten mit Sprache beantworten"),
    ("/voice tts", "Alle Antworten vorlesen"),
    ("/voice off", "Nur Text"),
    ("/menu", "← Hauptmenü"),
)
BUSY = options(
    ("/busy queue", "Neue Nachricht einreihen"),
    ("/busy steer", "Laufende Aufgabe ergänzen"),
    ("/busy interrupt", "Laufende Aufgabe unterbrechen"),
    ("/menu", "← Hauptmenü"),
)


def skill_options(query: str, allowed) -> list[dict]:
    """Nur im Chat aufrufbare Skills des Profils. /skills bleibt der Freigabebefehl."""
    from agent.skill_commands import get_skill_commands
    from agent.skill_utils import get_disabled_skill_names
    from hermes_cli.commands import resolve_command
    from hermes_cli.plugins import get_plugin_commands

    disabled = get_disabled_skill_names(platform="eliza-chat")
    plugins = get_plugin_commands()
    result = []
    for command, skill in sorted(get_skill_commands().items()):
        if not re.fullmatch(r"/[a-z0-9][a-z0-9_-]*", command) or command == "/menu":
            continue
        if not allowed(command[1:]) or resolve_command(command[1:]) is not None:
            continue
        if command[1:].replace("_", "-") in plugins or skill.get("name") in disabled:
            continue
        if query.casefold() in f"{command} {skill.get('name')} {skill.get('description')}".casefold():
            result.append({"value": command, "label": command})
    return result


def listing_options(command: str, reply: str) -> list[dict]:
    """Für diese beiden Befehle liefert Hermes nur Text. Nur bekannte Zeilen anbieten.
    Kein Zugriff auf andere Sitzungen per Datenbank. /resume prüft die Berechtigung erneut.
    """
    if command == "sessions":
        rows = re.findall(r"^\d+\. \*\*(.+?)\*\* — `([a-zA-Z0-9][a-zA-Z0-9_-]*)`", reply, re.M)
        return options(*[(f"/resume {sid}", f"{name} · {sid}") for name, sid in rows])
    rows = re.findall(r"^• `([^`\r\n]+)` — ", reply, re.M)
    return [{"value": "/personality " + name.removesuffix(" ✓"), "label": name} for name in rows]
