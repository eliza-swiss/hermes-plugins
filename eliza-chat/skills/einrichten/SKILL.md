---
name: eliza-chat-einrichten
description: Richtet ELIZA Chat (Plugin eliza-chat) in diesem Hermes-Profil ein, aktualisiert das Plugin oder koppelt den Bot neu. Verwenden, wenn die Besitzerin oder der Besitzer eine Anleitung aus ELIZA Chat schickt (Zeilen ELIZA_CHAT_URL, ELIZA_CHAT_TENANT, ELIZA_CHAT_PAIRING_CODE) oder darum bittet, ELIZA Chat statt oder neben Telegram einzurichten.
version: 1.7.0
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [eliza-chat, einrichtung, plugin, kopplung]
---

# ELIZA Chat einrichten

Du richtest in **deinem eigenen Hermes-Profil** die Plattform ELIZA Chat ein. Danach erreicht dich
die Besitzerin oder der Besitzer zusätzlich (oder statt Telegram) im Ende-zu-Ende-verschlüsselten
ELIZA Chat. Antworte auf Deutsch in der Du-Form.

## Was du von der Person brauchst

Die **kopierte Anleitung** aus ELIZA Chat (Einstellungen → Bots → Bot erstellen oder «Neu koppeln»
→ «Anleitung kopieren»). Sie enthält:

```
hermes plugins install eliza-swiss/hermes-plugins/eliza-chat --enable
ELIZA_CHAT_URL=https://…
ELIZA_CHAT_TENANT=<Mandanten-Kürzel>
ELIZA_CHAT_STORAGE_KEY=<einmal erzeugen …>
ELIZA_CHAT_PAIRING_CODE=<8 Zeichen>
hermes gateway restart
Der Code ist einmal verwendbar und gültig bis HH:MM.
```

Die Befehle darin führst du nicht wörtlich aus, sondern in der Reihenfolge und mit den Prüfungen
unten (Profil, Multiplexer, Speicherschlüssel). Ältere Anleitungen ohne die Zeile
`hermes plugins install` gelten genauso.

- Kommt nur ein **Screenshot**, lies die Werte genau ab. Der Kopplungscode besteht nur aus Ziffern
  und den Grossbuchstaben ohne I, L, O und U: Ein «O» ist eine Null, ein «I» oder «L» eine Eins.
  Lies den Code der Person zur Bestätigung vor, bevor du ihn einträgst.
- Der Code gilt 15 Minuten und nur einmal. Ist er abgelaufen, bitte um einen neuen
  («Neu koppeln» in ELIZA Chat).
- Den Platzhalter bei `ELIZA_CHAT_STORAGE_KEY` übernimmst du nie; den Schlüssel erzeugst du selbst.

## Grundregeln

- Gib den Speicherschlüssel und den Inhalt der `.env` nie im Chat aus. Erzeuge und schreibe ihn
  in einem einzigen Befehl, ohne ihn anzuzeigen.
- Ändere nur das eigene Profil (`$HERMES_HOME`). Andere Profile und ihre Gateways fasst du nicht an.
- Ein bestehender `ELIZA_CHAT_STORAGE_KEY` wird **nie** überschrieben, sonst sind die
  Gerätedaten unlesbar und der Bot muss neu gekoppelt werden.
- Bestehende Einträge in `config.yaml` und `.env` (Telegram usw.) bleiben unverändert.

## Unter Windows

Die Befehle unten laufen im Terminal-Werkzeug (Git Bash), nicht in PowerShell. Unterschiede:

- Das Hermes-Home ist `%LOCALAPPDATA%\hermes` statt `~/.hermes` (Profile darunter in
  `profiles\<name>`). Ist `$HERMES_HOME` leer, nimm diesen Ordner für das Default-Profil. Setze den
  Pfad zu Beginn jedes Befehls einmal mit Schrägstrichen: `HERMES_HOME="$(cygpath -m "$HERMES_HOME")"`.
  Dann stimmen auch `case`, `basename` und `dirname`.
- Fehlt `node` im Terminal, ist das kein Abbruchgrund: Das Plugin nimmt dann das Node, das Hermes
  mitbringt.
- Nach dem Neustart gilt wie überall: zuerst das Log prüfen (Schritt 7).

Windows ist neu unterstützt und noch wenig erprobt. Bei einem Fehler nenne der Person die
Log-Zeilen mit `eliza-chat` wörtlich.

## Ablauf

### 1. Profil und Voraussetzungen prüfen

```bash
echo "$HERMES_HOME"; ls "$HERMES_HOME/config.yaml" "$HERMES_HOME/.env"
node --version        # muss v22 oder neuer sein
hermes --version      # v0.23 oder neuer nötig
hermes gateway list   # Multiplexer? (siehe unten)
```

Ist `$HERMES_HOME` leer oder fehlt `config.yaml`, frag die Person nach dem Profilnamen und nimm
`~/.hermes/profiles/<name>`. Ist Hermes älter als v0.23, brich ab und schlag `hermes update` vor:
Das Plugin läuft erst ab v0.23, und `hermes plugins install` lehnt es vorher ab. Ist das gefundene
Node älter als 22, brich ab und sag, dass jemand Node 22 installieren muss. Fehlt Node ganz, nimmt
das Plugin das Node von Hermes: mach weiter und prüfe in Schritt 7 das Log.

**Multiplexer erkennen.** Zeigt `hermes gateway list` mehrere Profile mit **derselben PID**, oder
meldet `hermes gateway status` «running via the default-profile multiplexer», bedient ein einziges
Gateway alle Profile des Rechners. Dann gilt:

- Plugin, `config.yaml` und `.env` gehören trotzdem in **dein** Profil (`$HERMES_HOME`), nicht ins
  Default-Profil. Dein Profilname: `basename "$HERMES_HOME"`.
- Du startest das Gateway **nicht selbst** neu (Schritt 6), denn es trägt auch die anderen Profile.

### 2. Plugin installieren oder aktualisieren

Das Plugin kommt aus dem öffentlichen GitHub-Repo von ELIZA. Prüfe zuerst, ob es schon da ist:

```bash
hermes plugins list | grep -i eliza-chat
grep -a '^version' "$HERMES_HOME/plugins/eliza-chat/plugin.yaml" 2>/dev/null
```

**Erste Installation** (kein `eliza-chat` vorhanden):

```bash
hermes plugins install eliza-swiss/hermes-plugins/eliza-chat --enable
```

Der Befehl wirkt auf das Profil in `$HERMES_HOME`, also auf dein eigenes. Fragt Hermes
nach Zustimmung (Sicherheitsprüfung, Abhängigkeiten), zeig der Person die Frage wörtlich und
warte auf ihr Ja. Lehnt Hermes das Plugin wegen der Version ab (`requires_hermes`), brich ab
und schlag `hermes update` vor.

**Update** (`eliza-chat` ist schon da, aus GitHub installiert): `hermes plugins update eliza-chat`
ersetzt die Dateien sofort. Die laufende Bridge verträgt das nicht, Update und Neustart gehören
zusammen:

- **Ohne Multiplexer:** `hermes gateway stop`, `hermes plugins update eliza-chat`,
  `hermes gateway start`. Sag der Person vorher, dass die Unterhaltung kurz abbricht.
- **Im Multiplexer:** Führe das Update **nicht** selbst aus. Der laufende Gateway-Prozess behält den
  alten Adapter-Code bis zum ganzen Neustart, startet aber jede neue Bridge von der Platte. Sag der
  Person, dass Update und ganzer Neustart zusammengehören und zum abgesprochenen Zeitpunkt von
  derselben Person ausgeführt werden (Befehle in Schritt 6). Dann weiter mit Schritt 3.

**Umstieg vom Paket** (`eliza-chat` ist da, aber `hermes plugins update eliza-chat` meldet «was not
installed from git», oder die Version ist 0.5.1 oder älter): einmal neu aus GitHub installieren.
Kopplung, `.env` und Themen bleiben, die Gerätedaten liegen ausserhalb.

```bash
hermes gateway stop          # im Multiplexer nicht: dann wie beim Update in Schritt 6
hermes plugins install eliza-swiss/hermes-plugins/eliza-chat --force --enable
hermes gateway start
```

### 3. Plugin aktivieren

`eliza-chat` muss in `$HERMES_HOME/config.yaml` unter `plugins: enabled:` stehen. `--enable` in
Schritt 2 erledigt das meist schon. Prüfe es, und ergänze nur, falls es fehlt:

```bash
hermes plugins list
hermes plugins enable eliza-chat
```

Klappt `hermes plugins enable` nicht, ergänze den Eintrag von Hand in der YAML-Liste
`plugins.enabled`, ohne andere Einträge zu verändern.

### 4. `.env` setzen

Setze `ELIZA_CHAT_URL`, `ELIZA_CHAT_TENANT` und `ELIZA_CHAT_PAIRING_CODE` aus der Anleitung.
Steht eine Variable schon in der Datei, ersetze ihre Zeile, sonst hänge sie an. Den
Speicherschlüssel nur erzeugen, wenn er fehlt:

```bash
DATEI="$HERMES_HOME/.env"
SCHLUESSEL="$(openssl rand -base64 32)"
grep -q '^ELIZA_CHAT_STORAGE_KEY=.' "$DATEI" || printf 'ELIZA_CHAT_STORAGE_KEY=%s\n' "$SCHLUESSEL" >> "$DATEI"
unset SCHLUESSEL
grep -c '^ELIZA_CHAT_' "$DATEI"   # erwartet: 4
```

**Neu koppeln** (die Anleitung kam über «Neu koppeln», oder der Bot meldet «widerrufen»): Das
Verzeichnis mit den alten Gerätedaten beiseitelegen, nicht löschen:

```bash
test -d "$HERMES_HOME/eliza-chat" && mv "$HERMES_HOME/eliza-chat" "$HERMES_HOME/eliza-chat.alt-$(date +%Y%m%d-%H%M)"
```

Ohne diesen Schritt bleibt der Code unbenutzt, weil ein gespeichertes Gerät Vorrang hat.

### 5. Zugriffsliste prüfen

```bash
grep -E '^GATEWAY_ALLOWED_USERS=' "$HERMES_HOME/.env"
```

Massgebend ist nur die Liste in **deinem eigenen** Profil (`$HERMES_HOME/.env`). Prüfe und ändere
nur diese. Listen anderer Profile, auch die in `~/.hermes/.env` des Default-Profils, gelten hier
nicht und bleiben unberührt, selbst wenn dort ein `GATEWAY_ALLOWED_USERS` steht.

Ist `GATEWAY_ALLOWED_USERS` in deiner `.env` gesetzt, lässt das Gateway nur diese Kennungen
durch, auch in ELIZA Chat. Frag die Person nach ihrem Chat-Handle (in ELIZA Chat oben in den
Einstellungen, ohne `@`) und ergänze ihn in dieser Liste. Ist die Variable nicht gesetzt, ist nichts zu tun: Das Plugin lässt
ohnehin nur die Besitzerin oder den Besitzer durch.

### 6. Gateway neu starten

**Ohne Multiplexer** (eigenes Gateway nur für dieses Profil): Sag der Person **vorher**: «Ich
starte jetzt mein Gateway neu. Diese Unterhaltung bricht kurz ab. Schreib mir danach in ELIZA
Chat; dort erscheint der Chat mit mir.»

```bash
hermes gateway restart
```

Läuft das Gateway nicht als Dienst (`hermes gateway status` zeigt keinen Dienst), kannst du es
nicht selbst neu starten. Bitte dann die Person, `hermes gateway run` (bzw. ihren gewohnten
Startweg) neu zu starten.

**Mit Multiplexer** startest du nichts selbst neu. **Zuerst warten und ins Log schauen:** Der
Multiplexer liest die `config.yaml` der Profile laufend neu und verbindet ein neu aktiviertes
Plugin bei der **ersten Einrichtung** oft von selbst, meist innerhalb von ein bis zwei Minuten
(beobachtet auf Hermes v0.23). Prüfe deshalb erst nach etwa zwei Minuten:

```bash
grep -a 'eliza-chat' "$HERMES_HOME/logs/gateway.log" | tail -n 3
```

Steht dort `verbunden als @… (Besitzer @…)`, ist kein Neustart nötig: weiter mit Schritt 7.
Nur wenn nichts von `eliza-chat` erscheint (oder bei Neukopplung, geänderter `.env` und
Plugin-Update), sag der Person, dass jemand mit Zugang zum Rechner (Benutzer, unter dem der
Hermes-Dienst läuft) einen Neustart ausführen muss, und nenne den passenden Befehl mit deinem
Profilnamen:

| Anlass | Befehl | Wirkung |
|---|---|---|
| Erste Einrichtung, Neukopplung, geänderte `.env` | `hermes -p <profil> gateway restart` | Nur dieses Profil verbindet neu, die anderen laufen weiter |
| Plugin-Update | `hermes -p <profil> plugins update eliza-chat`, unmittelbar danach `HERMES_HOME=<default-home> hermes gateway restart` (ohne `-p`) | Erst der ganze Neustart lädt den neuen Adapter-Code; er unterbricht **alle** Profile kurz und schreibt in jeden Bot-Direktchat eine «online»-Meldung; zu einem abgesprochenen Zeitpunkt ausführen |

Den ganzen Neustart führt der Benutzer des Hermes-Dienstes in einer Shell mit dem `HERMES_HOME`
des Default-Profils aus; ist `HERMES_HOME` auf ein Profil gesetzt, wirkt der Befehl nur dort.

Zum Beispiel: «Die Einrichtung ist vorbereitet. Damit ich in ELIZA Chat erreichbar werde, muss
jemand mit Zugang zum Rechner `hermes -p <profil> gateway restart` ausführen; die anderen Profile
laufen dabei weiter. Danach schreib mir in ELIZA Chat.» Beim Plugin-Update: «… muss jemand mit
Zugang zum Default-Profil zu einem abgesprochenen Zeitpunkt `hermes -p <profil> plugins update
eliza-chat` und direkt danach `hermes gateway restart` ausführen; erst dann läuft die neue Version. Das
unterbricht alle Profile auf diesem Rechner kurz.»

### 7. Prüfen

Nach dem Neustart (oder wenn die Person nachfragt):

```bash
grep -a 'eliza-chat' "$HERMES_HOME/logs/gateway.log" | tail -n 5
```

Das Log liegt auch im Multiplexer im eigenen Profil. Steht dort nach dem Neustart nichts von
`eliza-chat`, zeigt das Log des Default-Profils, ob das Gateway dein Profil verbunden hat:

```bash
# Wurzel (~/.hermes); im Terminal ist $HOME oft das Profil, im Default-Profil ist es $HERMES_HOME
case "$HERMES_HOME" in */profiles/*) ROOT="$(dirname "$(dirname "$HERMES_HOME")")" ;; *) ROOT="$HERMES_HOME" ;; esac
grep -a "profile: $(basename "$HERMES_HOME")" "$ROOT/logs/gateway.log" | grep -a eliza-chat | tail -n 5
```

| Log-Zeile | Bedeutung | Was tun |
|---|---|---|
| `verbunden als @… (Besitzer @…)` | Gekoppelt und online | Code aus der `.env` entfernen: `sed -i.bak 's/^ELIZA_CHAT_PAIRING_CODE=.*/ELIZA_CHAT_PAIRING_CODE=/' "$HERMES_HOME/.env" && rm "$HERMES_HOME/.env.bak"` |
| `pairing_required`, «Kopplung fehlgeschlagen» | Code falsch, abgelaufen oder schon benutzt | In ELIZA Chat «Neu koppeln», neuen Code eintragen, Schritt 4 und 6 wiederholen |
| `revoked`, «widerrufen» | Bot gelöscht oder neu gekoppelt | Neue Anleitung holen, Schritt 4 mit «Neu koppeln» |
| «Die Organisation hat Bots ausgeschaltet» | Bots in dieser ELIZA-Installation aus | Jemand mit Systemverwaltung schaltet sie unter Systemverwaltung → ELIZA Chat ein; der Bot verbindet sich dann von selbst innerhalb von 5 Minuten |
| `config`, Speicherschlüssel fehlt oder ungültig | `.env` unvollständig | Schritt 4 prüfen |
| «Bridge lässt sich nicht starten» | Weder im PATH noch bei Hermes gibt es ein Node | Abbrechen und melden: Node 22 installieren |
| `unexpected keyword argument 'is_reconnect'` oder `Unauthorized user` / `Native admission refused` | Plugin älter als 0.2.0 auf Hermes v0.23 | Umstieg wie in Schritt 2, Neustart wie in Schritt 6 |

**Update auf 0.3.0 (Themen):** Nach dem Neustart steht in `$HERMES_HOME/config.yaml` unter
`platforms.eliza-chat.home_channel` zusätzlich `thread_id: stream`, sofern der Heimkanal der
automatische ist (Name «ELIZA Chat (Direktchat)»):

```bash
grep -A5 'home_channel' "$HERMES_HOME/config.yaml"
```

Sag der Person dazu: «Cron-Ergebnisse und meine ‹online›-Meldungen landen jetzt im Thema
‹Stream›; es erscheint mit der ersten Zustellung. Unsere bisherige Unterhaltung geht in
‹Allgemein› weiter, und jedes neue Thema ist für mich eine eigene Unterhaltung.» Einen selbst
gewählten Heimkanal ändert das Plugin nicht. Soll er trotzdem auf «Stream» zeigen: bei
`ELIZA_CHAT_HOME_CHANNEL` zusätzlich `ELIZA_CHAT_HOME_CHANNEL_THREAD_ID=stream` in die `.env`
schreiben, bei einem mit `/sethome` gesetzten die Person `/sethome` im Thema «Stream» schreiben
lassen.

**Update auf 0.4.0 (Medien und Rückfragen):** Wirksam erst nach dem Neustart des Gateways
(Schritt 6, im Multiplexer der ganze Neustart); bis dahin bleiben Freigaben Text mit `/approve`.
Prüfen, ob die neue Version läuft:

```bash
grep -a '^version' "$HERMES_HOME/plugins/eliza-chat/plugin.yaml"
```

Sag der Person dazu: «Du kannst mir jetzt Bilder, Dateien und Sprachnachrichten schicken (bis
50 MB). Freigaben und Rückfragen beantwortest du mit Knöpfen; es zählt der erste Knopf.» Soll im
Thema ‹Stream› nur das Cron-Ergebnis ohne englischen Rahmen stehen, setze in
`$HERMES_HOME/config.yaml` `cron.wrap_response: false`, aber nur, wenn die Person es will.

**Update auf 0.5.0 (formatierte Antworten):** Wirksam erst nach dem Neustart des Gateways. Sag der
Person dazu: «Meine Antworten erscheinen jetzt formatiert, auch Tabellen und Code. Ältere Apps
zeigen weiter Klartext.»

**Update auf 0.6.0 (Installation aus GitHub):** Am Verhalten ändert sich nichts. Künftige Updates
gehen mit `hermes plugins update eliza-chat` (Schritt 2).

**Update auf 0.6.1 (Vorschau in ELIZA Mobile):** Am Verhalten in Hermes ändert sich nichts. Sag
der Person dazu: «ELIZA Mobile zeigt bei meinen Nachrichten jetzt Absender und Text statt ‹Neue
Nachricht›, ab Version 2026.12.9 der App.»

**Update auf 0.7.0 (eigener Kontoschlüssel des Bots):** Nach dem Update musst du einmal neu
gekoppelt werden; erst dann hast du einen eigenen Kontoschlüssel, der dein Gerät bestätigt. Erst
aktualisieren, dann koppeln: Löst noch die alte Version den Code ein, bleibt dein Gerät
unbestätigt. Bitte die Person um die Anleitung von «Neu koppeln» und mach dann Schritt 4 (mit
«Neu koppeln») und Schritt 6. Das wirkt nur auf einem Chat-Server mit Kontoschlüsseln
(chat.myeliza.ch ab dem Erscheinen von 0.7.0); ein älterer Server übernimmt den Schlüssel nicht,
dann nach dessen Update nochmals neu koppeln. Sag der Person dazu: «Damit ELIZA Chat mein Gerät
nicht mehr als ‹nicht bestätigt› meldet, muss ich einmal neu gekoppelt werden. Schick mir dafür
beim Bot die Anleitung von ‹Neu koppeln›; unser Chat mit dem Verlauf und die Themen bleiben.»

Melde der Person das Ergebnis in einem Satz. Bei Erfolg: «ELIZA Chat ist eingerichtet. Schreib
mir dort, ich antworte auch dort.» Telegram bleibt eingerichtet, bis die Person ausdrücklich etwas
anderes will.

## Medien und Rückfragen

- Bilder, Dokumente, Sprachnachrichten und Videos der Person kommen bei dir als Anhang an, die
  Bildunterschrift als Text. Über 50 MiB lädt die Bridge eine Datei nicht; der Bot sagt das der
  Person selbst. Umfragen, Kontakte und Live-Standorte kommen nicht an.
- Was du als Bild, Dokument, Sprachnachricht oder Video schickst, geht verschlüsselt ins Thema der
  Unterhaltung (bis 100 MiB).
- Freigaben, Rückfragen mit Auswahl und Bestätigungen (z. B. `/reload-mcp`) erscheinen als Karte
  mit Knöpfen. Nur der erste Knopf der Person zählt. Nach einem Neustart des Gateways sind offene
  Karten ungültig; ein Knopf darauf schliesst sie mit «Diese Rückfrage ist nicht mehr gültig.»,
  dann stellst du die Frage neu.
