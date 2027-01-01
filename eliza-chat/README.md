# Hermes-Plugin «eliza-chat»

Verbindet einen [Hermes-Agenten](https://github.com/NousResearch/hermes-agent) (Nous Research)
mit [ELIZA Chat](https://eliza.swiss). Der Bot ist ein eigenes, Ende-zu-Ende-verschlüsseltes
Chat-Gerät und schreibt nur im Direktchat mit seiner Besitzerin bzw. seinem Besitzer. Das Plugin
startet die mitgelieferte Node-Bridge (`bridge/bridge.mjs`) als Kindprozess und übersetzt deren
JSON-Zeilen in Hermes-Nachrichten.

Lizenz: MIT (`LICENSE`). Die in der Bridge gebündelten Pakete stehen unter ihren eigenen
Lizenzen (`bridge/THIRD_PARTY_LICENSES.txt`).

## Voraussetzungen

- Hermes **v0.23 oder neuer**. Ältere Versionen lehnt `hermes plugins install` ab
  (`requires_hermes`); das Plugin nutzt Funktionen, die es erst ab v0.23 gibt.
- Node 22 oder neuer (`node --version`). Steht keines im PATH, nimmt das Plugin das Node, das
  Hermes mitbringt.
- macOS, Linux oder Windows. Windows ist vorbereitet, auf einem echten Windows-Rechner aber noch
  wenig erprobt (siehe «Windows»).
- Ein Konto bei ELIZA Chat, und Bots sind für deine Organisation eingeschaltet. Du hast in
  ELIZA Chat unter Einstellungen → Bots einen Bot angelegt und einen Kopplungscode erzeugt
  (8 Zeichen, 15 Minuten gültig, einmal verwendbar). Pro Person sind höchstens 5 Bots möglich.

## Installation

```bash
hermes plugins install eliza-swiss/hermes-plugins/eliza-chat --enable
```

Für ein anderes Profil als das Default-Profil: `hermes -p <profil> plugins install …`. Danach
liegen das Plugin in `$HERMES_HOME/plugins/eliza-chat/` und die Bridge in
`$HERMES_HOME/plugins/eliza-chat/bridge/`; sie wird automatisch gefunden.

Dann in `$HERMES_HOME/.env` eintragen:

```
ELIZA_CHAT_URL=https://chat.myeliza.ch
ELIZA_CHAT_TENANT=<Mandanten-Kürzel>
ELIZA_CHAT_STORAGE_KEY=<Ausgabe von: openssl rand -base64 32>
ELIZA_CHAT_PAIRING_CODE=<Kopplungscode aus ELIZA Chat>
```

Am einfachsten kopierst du diese Zeilen in ELIZA Chat mit **«Anleitung kopieren»** beim Bot; dort
stehen Server und Mandanten-Kürzel schon richtig. `ELIZA_CHAT_TENANT` ist das Mandanten-Kürzel,
z. B. `muster` für muster.myeliza.ch (nicht die ganze Domain).

Den Speicherschlüssel einmal erzeugen und danach nie mehr ändern, sonst ist der Bot neu zu
koppeln. Optional: `ELIZA_CHAT_BRIDGE` (anderer Pfad zu `bridge.mjs`), `ELIZA_CHAT_NODE`
(anderes Node-Programm), `ELIZA_CHAT_HOME_CHANNEL` (Ziel für Cron-Aufträge; ohne Angabe
gilt das Thema «Stream» im Direktchat mit dir) und `ELIZA_CHAT_HOME_CHANNEL_THREAD_ID`
(Thema dazu, z. B. `stream`; siehe «Themen»).

Zum Schluss das Gateway neu starten (`hermes gateway restart`, ohne Dienst `hermes gateway run`)
und dem Bot in ELIZA Chat schreiben. Läuft ein Multiplexer, gilt der Abschnitt «Mehrere Profile
mit einem Gateway».

Die Bridge speichert Gerätedaten unter `$HERMES_HOME/eliza-chat/`. Der Kopplungscode wird nur
bei der ersten Kopplung verwendet; danach darfst du ihn aus der `.env` entfernen.

## Vorschlag für die nächste Nachricht

Mit `ELIZA_CHAT_SUGGESTIONS=1` in der `.env` deines Profils kannst du Vorschläge einschalten.
Starte danach das Gateway neu. Standardmässig ist die Funktion aus. Zum Ausschalten setze
den Wert auf `0` und starte das Gateway neu.

Nach einer Textantwort kann Hermes im leeren Eingabefeld eine passende Folgefrage oder Bitte
anzeigen. Übernimm sie mit Tab, per Klick oder auf dem Handy über das Häkchen. Du kannst den
Text vor dem Senden ändern. Schreibst du selbst, verschwindet der Vorschlag. Im Chatverlauf
erscheint er erst, wenn du ihn versendest.

Für den Vorschlag fragt Hermes im Hintergrund ein Hilfsmodell ab. Das kann zusätzliche Kosten
verursachen. Der konfigurierte Anbieter erhält bis zu 1200 Zeichen deiner letzten Textanfrage
und bis zu 2400 Zeichen vom Ende der Antwort. Die Übertragung des Vorschlags im Chat ist
Ende-zu-Ende-verschlüsselt. Bei Befehlen, fehlender Modellantwort oder Zeitüberschreitung
bleibt das Eingabefeld wie gewohnt.

Ohne eigene Modellwahl gilt die Hermes-Konfiguration für Hilfsmodelle. Für ein kleines Modell
kannst du in `$HERMES_HOME/config.yaml` unter `auxiliary` einen eigenen Eintrag ergänzen.
Ersetze beide Platzhalter durch einen in deinem Profil eingerichteten Anbieter und dessen Modell.

```yaml
auxiliary:
  eliza_chat_suggestion:
    provider: "<Anbieter>"
    model: "<Modell>"
```

## Von Hermes selbst einrichten lassen

Hermes kann sich ELIZA Chat selbst einrichten, z. B. auf Zuruf über Telegram. Das Plugin bringt
dafür den Skill «ELIZA Chat einrichten» mit (`skills/einrichten/SKILL.md`).

1. In ELIZA Chat unter Einstellungen → Bots einen Bot erstellen und **«Anleitung kopieren»**
   (Text statt Screenshot: im Code verwechselt ein Bild leicht O und 0).
2. Hermes schreiben, z. B.:

   > Richte ELIZA Chat ein. Folge dabei der Anleitung unter
   > https://github.com/eliza-swiss/hermes-plugins/blob/main/eliza-chat/skills/einrichten/SKILL.md.
   > Hier meine Anleitung aus ELIZA Chat: …

Hermes installiert das Plugin, ergänzt die `.env` (den Speicherschlüssel erzeugt er selbst, ohne
ihn anzuzeigen), startet sein Gateway neu und prüft im Log, ob die Kopplung geklappt hat. Beim
Neustart bricht die laufende Unterhaltung kurz ab; danach meldet er sich im ELIZA Chat. Ist das
Plugin installiert, steht der Skill als `eliza-chat:einrichten` auch für Updates und
Neukopplungen bereit.

Der Kopplungscode ist 15 Minuten gültig und nur einmal verwendbar; schick ihn nur deinem eigenen
Hermes, nicht in einen Gruppenchat.

## Umstieg vom Paket (bis 0.5.1)

Wer das Plugin bisher aus dem Paket `eliza-chat-hermes-plugin-<version>.tar.gz` entpackt hat,
wechselt einmal auf die Installation aus GitHub. Kopplung, `.env` und Themen bleiben; die
Gerätedaten liegen ausserhalb des Plugin-Verzeichnisses.

```bash
hermes gateway stop          # im Multiplexer nicht, siehe «Plugin aktualisieren»
hermes plugins install eliza-swiss/hermes-plugins/eliza-chat --force --enable
hermes gateway start
```

Danach gehen Updates mit `hermes plugins update eliza-chat`.

## Mehrere Profile mit einem Gateway (Multiplexer, Hermes ab v0.23)

Ab Hermes v0.23 bedient meist **ein** Gateway-Prozess alle Profile eines Rechners (der Dienst des
Default-Profils, z. B. launchd `ai.hermes.gateway`). Erkennen:

```bash
hermes gateway list              # alle Profile mit derselben PID
hermes -p <profil> gateway status
# «Gateway is running via the default-profile multiplexer. Manage it from the default profile»
```

**Einrichtung pro Profil.** Das Plugin gehört in jedes Profil, das einen eigenen Bot hat, nicht ins
Default-Profil (ausser es hat selbst einen Bot): `hermes -p <profil> plugins install
eliza-swiss/hermes-plugins/eliza-chat --enable` installiert und aktiviert es in **diesem** Profil,
die `ELIZA_CHAT_*` gehören in **dessen** `.env` (`<profil-home>` ist `~/.hermes/profiles/<profil>`). Jedes Profil bekommt so
seine eigene Bridge, eigene Gerätedaten unter `<profil-home>/eliza-chat/` und seinen eigenen
Heimkanal. Ein Profil ohne eigene `ELIZA_CHAT_*` startet keine Bridge, auch wenn das Plugin dort
aktiviert ist; Werte des Default-Profils gelten nie für ein anderes Profil. Auch
`GATEWAY_ALLOWED_USERS`, `ELIZA_CHAT_NODE` usw. gelten pro Profil.

**Erste Einrichtung meist ohne Neustart.** Der Multiplexer liest die `config.yaml` der Profile
laufend neu: Auf Hermes v0.23 war ein neu aktiviertes Plugin eine Minute nach
dem Eintragen verbunden, ohne Neustart (Log des Profils: `verbunden als @… (Besitzer @…)`). Erst
wenn dort nach zwei Minuten nichts von `eliza-chat` steht, braucht es den Profil-Neustart.

**Neustart.** Es gibt zwei Wege; beide führt jemand mit Zugang zum Rechner aus (Benutzer, unter
dem der Dienst läuft):

| Anlass | Befehl | Wirkung |
|---|---|---|
| Erste Einrichtung im Profil, Neukopplung, geänderte `.env` | `hermes -p <profil> gateway restart` | Nur dieses Profil wird neu verbunden; die anderen laufen weiter |
| Plugin-Update (neuer Code im Plugin-Verzeichnis) | `HERMES_HOME=<default-home> hermes gateway restart` (ohne `-p`) | Das gemeinsame Gateway startet neu und unterbricht **alle** Profile kurz |

Den ganzen Neustart als Benutzer des Dienstes ausführen, in einer Shell mit dem `HERMES_HOME` des
Default-Profils (z. B. `HERMES_HOME=/Users/<dienst-benutzer>/.hermes hermes gateway restart`).
Ist `HERMES_HOME` auf ein Profil gesetzt (oder über einen Profil-Wrapper wie `<profil> gateway
restart`), wirkt der Befehl nur auf dieses Profil. Laufen gerade Unterhaltungen, fragt
`hermes gateway restart` nach (y/N) und verweigert ohne Terminal; `-y` unterbricht sie bewusst.

**Update und ganzer Neustart gehören zusammen.** Der Gateway-Prozess lädt den Python-Code eines
Plugins pro Profil nur einmal. `-p <profil> gateway restart` verbindet neu, behält aber den alten
Adapter-Code; erst der ganze Neustart lädt den neuen. Die Bridge (`bridge.mjs`) dagegen startet bei
jeder Wiederverbindung frisch von der Platte. Wer das Plugin im laufenden Multiplexer aktualisiert
(`hermes -p <profil> plugins update eliza-chat`), betreibt also bis zum ganzen Neustart alten
Adapter-Code mit neuer Bridge. Deshalb im Multiplexer das Update erst unmittelbar vor dem ganzen
Neustart ausführen, beides durch dieselbe Person zum abgesprochenen Zeitpunkt.

**Logs im Multiplexer.** Die Zeilen des Plugins (`verbunden als …`, Kopplungsfehler, Bridge) und
die Nachrichten des Profils stehen im Log des Profils:
`<profil-home>/logs/gateway.log` (zusätzlich `agent.log`). Verbindungsstatus und
Wiederholversuche des Gateways stehen im Log des Default-Profils `~/.hermes/logs/gateway.log`
mit dem Profilnamen, z. B. `✓ eliza-chat connected (profile: <profil>)`.

## Windows

Hermes läuft direkt unter Windows oder in WSL2. In WSL2 gilt die Anleitung für Linux. Direkt unter
Windows ist der einfachste Weg ebenfalls «Von Hermes selbst einrichten lassen». Von Hand, in
PowerShell für das Default-Profil (andere Profile liegen unter
`%LOCALAPPDATA%\hermes\profiles\<name>`):

```powershell
$H = "$env:LOCALAPPDATA\hermes"
hermes plugins install eliza-swiss/hermes-plugins/eliza-chat --enable
# Speicherschlüssel erzeugen
$b = [byte[]]::new(32); [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b); [Convert]::ToBase64String($b)
notepad "$H\.env"          # die vier Zeilen ELIZA_CHAT_… wie oben eintragen
hermes gateway restart
Select-String "eliza-chat" "$H\logs\gateway.log" | Select-Object -Last 5
```

Die `.env` im Editor ändern, nicht mit `>>`: Windows PowerShell 5 schreibt damit UTF-16, das liest
Hermes nicht. Die Gerätedaten schützt unter Windows der Benutzerordner (`%LOCALAPPDATA%`), die
Dateirechte 600 und 700 gibt es dort nicht.

## Plugin aktualisieren

Die Bridge lädt Teile von sich erst bei Bedarf nach. Ersetzt ein Update ihre Dateien, während sie
läuft, passen alter und neuer Stand nicht zusammen. Update und Neustart gehören deshalb zusammen.

**Ohne Multiplexer:**

```bash
hermes gateway stop
hermes plugins update eliza-chat
hermes gateway start
```

`.env`, `config.yaml` und `$HERMES_HOME/eliza-chat/` (Gerätedaten) bleiben, eine neue Kopplung ist
nicht nötig. Eine Antwort, die beim Stoppen noch lief, nimmt Hermes selbst wieder auf.

**Im Multiplexer** nicht das Gateway stoppen (das stoppt alle Profile), sondern zum abgesprochenen
Zeitpunkt in einem Zug: `hermes -p <profil> plugins update eliza-chat` für alle betroffenen Profile
und sofort danach den ganzen Neustart (siehe «Mehrere Profile mit einem Gateway»).

## Neu koppeln

Ein noch gültiges Gerät wird nie durch einen neuen Code ersetzt. Zum Neukoppeln (z. B. nach
«widerrufen», verlorenem Speicherschlüssel oder Umzug auf einen anderen Rechner):

1. In ELIZA Chat beim Bot «Neu koppeln» wählen. Der Bot bleibt verbunden, bis der neue Code
   eingelöst ist.
2. Gateway stoppen. **Im Multiplexer nicht**: Schritte 3 und 4 bei laufendem Gateway ausführen
   und danach nur dieses Profil neu starten (`hermes -p <profil> gateway restart`); die anderen
   Profile laufen weiter.
3. Verzeichnis `$HERMES_HOME/eliza-chat/` löschen (oder umbenennen).
4. Den neuen Code als `ELIZA_CHAT_PAIRING_CODE` eintragen und das Gateway starten.

Beim Einlösen wird das alte Bot-Gerät widerrufen. Der Direktchat mit dem Verlauf bleibt erhalten,
und Hermes schreibt dort weiter.

## Verhalten

- Nur Nachrichten des Besitzers erreichen Hermes (Text, Bilder, Dateien, Sprachnachrichten und
  Videos, siehe «Medien und Rückfragen»); alle anderen werden verworfen. Ändert der Besitzer
  seinen Handle, folgt der Bot ohne Neustart.
- Ohne `GATEWAY_ALLOWED_USERS` lässt das Gateway nur den Besitzer des Bots durch (das Plugin
  meldet ihn dem Gateway als einzigen erlaubten Absender).
- `GATEWAY_ALLOWED_USERS` (in der `.env` des Profils): Ist die Variable gesetzt, lässt das Gateway nur die eingetragenen
  Handles durch, auch für ELIZA Chat. Trage dann deinen Chat-Handle (ohne `@`) ein, oder setze
  die Variable nicht; das Plugin lässt ohnehin nur dich durch. Fehlt dein Handle, schreibt das
  Plugin beim Verbinden eine Warnung ins Log. Nach einer Änderung deines Handles musst du den
  Eintrag nachführen.
- Antworten erscheinen formatiert (ab Plugin 0.5.0): Fett, Kursiv, Links, Listen, Titel, Zitate,
  Code und Tabellen. HTML bleibt Text, eingebettete Bilder werden zu Links und nie geladen.
  Jede Nachricht trägt zusätzlich einen Klartext: Ältere Apps, Chatliste, Suche, Push und
  Kopieren zeigen ihn (Links als «Text (URL)», Tabellen als eine Zeile je Reihe).
- Lange Antworten werden bei 4000 Zeichen in mehrere Nachrichten geteilt. Wird dabei eine Tabelle
  zerschnitten, erscheint ihr zweiter Teil ohne Titelzeile als Text.
- Statuszeilen (z. B. «terminal: …») funktionieren wie bei Telegram, Freigaben und Rückfragen
  kommen als Knöpfe (siehe «Medien und Rückfragen»). Auf dem Handy kommt für Statuszeile und
  Antwort je eine Push-Benachrichtigung, sofern die App nicht offen ist.
- Fällt das Netz aus oder startet der Chat-Server neu (Deploy), bleibt Hermes am Laufen und die
  Bridge verbindet sich selbst wieder. Nachrichten aus der Zwischenzeit werden nachgeliefert,
  ebenso nach einem Neustart des Gateways.
- Schaltet die Organisation Bots aus (Systemverwaltung → ELIZA Chat), wird der Bot sofort
  getrennt; in den Chat-Einstellungen steht dann ein Hinweis. Nach dem Einschalten verbindet er
  sich innerhalb von 5 Minuten ohne neue Kopplung.
- Endgültige Fehler (widerrufen, nicht gekoppelt, falsche Einrichtung) erscheinen in
  `hermes gateway status` mit einer Anleitung. Ist ELIZA Chat die einzige Plattform des Profils,
  beendet sich das Gateway dann sauber (Exit-Code 0).
- Meldet sich die Besitzerin oder der Besitzer auf einem neuen Gerät neu an, sieht es dort nur
  Nachrichten ab der Anmeldung (Ende-zu-Ende-Verschlüsselung). Den Verlauf überträgt das Koppeln
  über «Neues Gerät koppeln» oder ein Backup.
- Cron-Aufträge stellt nur das laufende Gateway zu. Ziel ohne `ELIZA_CHAT_HOME_CHANNEL` ist das
  Thema «Stream» im Direktchat mit dem Besitzer: Das Plugin speichert es beim Verbinden wie
  `/sethome` in der `config.yaml` des Profils (`platforms.eliza-chat.home_channel` mit
  `thread_id: stream`) und führt es nach einer Neukopplung nach (siehe «Themen»).
- Nach einem geplanten Gateway-Neustart (`hermes gateway restart`) schreibt Hermes eine
  «online»-Meldung in den Heimkanal jedes Profils, also in jeden Bot-Direktchat (ab 0.3.0 ins
  Thema «Stream»), mit
  Push-Benachrichtigung aufs Handy (wie bei Telegram mit Heimkanal). Im Multiplexer betrifft ein
  ganzer Neustart alle Bots auf einmal; vorher den Besitzerinnen und Besitzern ankündigen. Pro
  Profil abschalten in dessen `config.yaml`:

  ```yaml
  platforms:
    eliza-chat:
      gateway_restart_notification: false
  ```
- Die Bridge bekommt nur PATH, HOME, USER, TMPDIR, TZ, Locale, Proxy-Variablen,
  unter Windows SYSTEMROOT, WINDIR, USERPROFILE, TEMP und TMP,
  `SSL_CERT_FILE`/`SSL_CERT_DIR`, `NODE_EXTRA_CA_CERTS` (sonst aus `SSL_CERT_FILE`),
  `NODE_USE_SYSTEM_CA`, aus `NODE_OPTIONS` nur die CA-Schalter (`--use-system-ca`,
  `--use-openssl-ca`, `--use-bundled-ca`; ein `--inspect` oder `--require` bleibt draussen)
  sowie `ELIZA_CHAT_URL`, `ELIZA_CHAT_TENANT` und
  `ELIZA_CHAT_STORAGE_KEY`, keine Schlüssel anderer Plattformen oder Profile. Eine Firmen- oder
  WARP-CA kommt also über `SSL_CERT_FILE`, `NODE_EXTRA_CA_CERTS`, `NODE_USE_SYSTEM_CA=1` oder
  `NODE_OPTIONS=--use-system-ca` an.

## Themen

Der Chat mit dem eigenen Bot gliedert sich in Themen (ELIZA Chat ab Stufe 2, Plugin ab 0.3.0).
Die Themen kennt nur der verschlüsselte Inhalt der Nachrichten; der Chat-Server sieht sie nicht.

| ELIZA Chat | Hermes |
|---|---|
| Thema (ID im Feld `topic`) | `thread_id` der Quelle: **eigene Sitzung** je Thema (eigener Verlauf, eigenes `/new`) |
| Titel des Themas | `chat_topic`, nur bei einem gesetzten Titel und für «Stream» |
| «Allgemein» (Nachricht ohne `topic`) | Sitzung des Direktchats ohne `thread_id`, also die Unterhaltung von vor 0.3.0 |
| Thema `stream` («Stream») | Heimkanal: Cron-Ergebnisse und «online»-Meldungen |

- Hermes antwortet im Thema der Nachricht; das Plugin schickt die `thread_id` der Sitzung als
  `topic` mit jedem Teil einer langen Antwort. Die Tippen-Anzeige gilt für den ganzen Chat (sie
  läuft unverschlüsselt über den Server), und eine bearbeitete Nachricht (Statuszeile) bleibt in
  ihrem Thema.
- Titel setzt nur das Team in ELIZA Chat; Hermes und die Bridge legen keine Titel fest. Ein Thema
  ohne Titel heisst in den Apps wie die ersten Wörter seiner ersten Nachricht.
- **«Stream»** ist das reservierte Thema `stream`. Die Apps nennen es selbst «Stream»; es entsteht
  mit der ersten Zustellung und bleibt über «Neu koppeln» dasselbe Thema. Das Plugin setzt den
  automatischen Heimkanal (Name «ELIZA Chat (Direktchat)») auf `thread_id: stream`, auch einen
  Heimkanal aus 0.2.0 ohne Thema. Ein selbst gewählter Heimkanal bleibt, wie er ist: `/sethome`
  merkt sich das Thema, in dem du es schreibst; `ELIZA_CHAT_HOME_CHANNEL` allein zielt auf
  «Allgemein».
- `ELIZA_CHAT_HOME_CHANNEL_THREAD_ID` (in der `.env` des Profils) gibt einem selbst gewählten
  Heimkanal ein Thema, z. B. `ELIZA_CHAT_HOME_CHANNEL_THREAD_ID=stream`. Ältere Hermes-Versionen
  ohne gespeicherten Heimkanal bekommen beide Variablen vom Plugin im Prozess.
- Ziele für Cron (`deliver`): `eliza-chat` (Heimkanal), `eliza-chat:<conv>` («Allgemein» im
  Chat `<conv>`) oder `eliza-chat:<conv>:<topic>` (Thema `<topic>`, z. B.
  `eliza-chat:<conv>:stream`). Die Form mit Thema erkennt auch Hermes' `send_message`.
  Themen-IDs bestehen aus 1 bis 40 Zeichen `0-9A-Za-z_-`. `eliza-chat:<conv>:general` ist
  dasselbe wie `eliza-chat:<conv>` («Allgemein»); `eliza-chat:<conv>:all` und ungültige Themen
  lehnt das Plugin als Ziel ab («Alle Nachrichten» ist nur eine Ansicht der Apps).

## Hermes-Menü

Sende `/menu` im gewünschten Thema. Du siehst den aktuellen Hermes-Status mit Modell und
Kontextverbrauch, soweit bekannt, und kannst direkt eine Funktion wählen. Für das Menü braucht
dein Konto Zugriff auf `/status`. Hermes prüft die Befehle auch beim Antippen. Nach zehn Minuten
läuft die Auswahl ab.

| Menüpunkt | Wirkung |
|---|---|
| Modell wählen | Öffnet `/model --session` für dieses Thema |
| Denkintensität | Öffnet die Auswahl von `/reasoning` mit den Einstellungen von Hermes |
| Geschwindigkeit | Zeigt die Optionen von `/fast` bei unterstützten Modellen. Beschleunigte Verarbeitung kann mehr kosten |
| Sprachausgabe | Zeigt den Sprachmodus. Die Auswahl gilt für den ganzen Chat |
| Verbrauch und Status | Führt zu Verbrauch, Limits, Kontextfenster und Nutzungsstatistik |
| Skills | Startet mit einem Tipp einen für diesen Chat verfügbaren Skill. Mit `/menu skills <Suchwort>` kannst du die Liste filtern |
| Sitzungen | Zeigt frühere Sitzungen aus `/sessions full`, die du mit `/resume` fortsetzen kannst |
| Weitere Einstellungen | Persönlichkeit, Umgang mit Nachrichten während einer laufenden Aufgabe und Hilfe. Persönlichkeit und Verhalten gelten für das Profil |

Die Textbefehle bleiben erhalten. `/voice` schaltet den Modus direkt um. Mit `/voice status`
siehst du die Auswahl. `/skills` bleibt für die Freigabe von Skill-Änderungen reserviert.
Bei erreichten Nous-Limits kann Hermes Ersatzmodelle anbieten. Mit der Auswahl wechselst du
das Modell für die Sitzung und lässt Hermes die abgewiesene Anfrage erneut versuchen.
Rückfragen eines laufenden Hermes-Updates kannst du mit Ja oder Nein beantworten.

## Auf eine Nachricht antworten

Wenn du in ELIZA Chat auf eine Nachricht antwortest, bekommt Hermes den zitierten Text aus dem
lokalen Verlauf des Bots mit. Bei Dateien zählt die Bildunterschrift. Die Nachricht muss noch
im selben Thema verfügbar sein. Gelöschte und abgelaufene Nachrichten, Einmalansichten und
Systemmeldungen werden nicht zitiert. Fehlt das Zitat, erhält Hermes deine Antwort trotzdem.

## Modell und Unteragenten beim Antworten

Neben den drei Punkten siehst du das Modell, das Hermes für deine Anfrage aufruft.
Meldet Hermes eine Denkstufe, steht sie neben dem Modellnamen, etwa `GPT-5.4 · high`.
Die Stufe gibt an, welche Denkintensität Hermes beim Anbieter anfordert. Sie wird bei jedem
Aufruf aktualisiert. Fehlt eine verlässliche Angabe, siehst du nur das Modell.
Was ein externer Anbieter intern auswählt, kann Hermes dabei nicht immer erkennen.

Sind Unteragenten beteiligt, tippe auf die Anzahl. Du siehst für jeden Unteragenten eine
kurze Aufgabe, das gemeldete Modell mit seiner eigenen Denkstufe und den Stand. Hermes meldet den Abschluss paralleler
Aufgaben teilweise erst gemeinsam. Die Anzeige gehört zum jeweiligen Thema und verschwindet,
wenn Hermes die Bearbeitung beendet. Laufen nach der Antwort noch Unteragenten im Hintergrund,
bleibt die Anzeige bis zu deren Abschluss sichtbar. Fehlt eine Abschlussmeldung, endet sie
nach zehn Minuten ohne weitere Aktivität. Sie zeigt höchstens 64 Unteragenten pro Anfrage.

Das Plugin sendet die Angaben als verschlüsselte Kontrollnachrichten an deinen Direktchat.
Für die Aufgabe nutzt es die erste Zeile des von Hermes gefilterten Arbeitsauftrags
(bis zu 100 Zeichen). Fehlt der Filter, verwendet es nur die Rolle. Es gibt keinen eigenen
Eintrag im Verlauf. Bei einem Verbindungsabbruch verschwindet die Anzeige spätestens
50 Sekunden nach dem letzten Stand. Ohne passende Hermes-Ereignisse oder mit älteren
Chat-Apps bleiben die drei Punkte.

## Modell auswählen

Sende `/model` im gewünschten Thema. Wähle zuerst den Anbieter und dann das Modell. Bei nur
einem Anbieter mit verfügbaren Modellen siehst du direkt die Modelle. Ein Häkchen markiert die
aktuelle Auswahl. Durch längere Listen kannst du blättern. Gibt Hermes eine Warnung aus,
etwa zu den Kosten, musst du den Wechsel nochmals bestätigen.

Mit `/model --session` gilt die Auswahl nur für die aktuelle Sitzung dieses Themas. Bei
`/model` entscheidet die Hermes-Konfiguration, ob die Auswahl auch zum Standard wird.
Die Antwort von Hermes zeigt dir, wo der Wechsel gilt. Mit `/model <Modellname> --session`
kannst du das Modell weiterhin direkt angeben.

Die Auswahl ist zehn Minuten gültig. Mit `/model` öffnest du eine neue Auswahl im selben Thema.

## Medien und Rückfragen

Ab ELIZA Chat Stufe 3 und Plugin 0.4.0. Dateien, Bildunterschriften, Knöpfe und Antworten
darauf reisen Ende-zu-Ende-verschlüsselt wie jede Nachricht; der Chat-Server sieht sie nicht.

**Was bei Hermes ankommt.** Bilder, Dokumente, Sprachnachrichten und Videos des Besitzers gibt das
Plugin an Hermes weiter, die Bildunterschrift als Text. Sprachnachrichten kommen als Sprache an
(Hermes' Spracherkennung, falls eingerichtet), andere Dateien liest Hermes selbst.

- Eingehend höchstens 50 MiB je Datei: Grössere lädt die Bridge gar nicht, der Bot antwortet im
  Thema mit «Die Datei «…» ist grösser als 50 MB. Schick sie mir bitte kleiner.». Hermes kann
  mit `gateway.max_inbound_media_bytes` eine kleinere Grenze setzen («… ist zu gross für
  Hermes.»). Eine Datei, die sich nicht laden oder lesen lässt, meldet der Bot ebenfalls.
- Umfragen, Kontakte und Live-Standorte erreichen Hermes nicht; der Bot bittet dann um Text.
- Ausgehend schickt Hermes Bilder, Dokumente, Sprachnachrichten und Videos bis 100 MiB, im
  Thema der Unterhaltung. Das Plugin sagt dem Modell im Systemprompt, dass eine Datei mit
  `MEDIA:/pfad` geht; schreibt es stattdessen einen Link auf eine vorhandene lokale Datei
  (`[name](sandbox:/pfad)`), wird daraus ebenfalls ein Anhang. Der Systemprompt gilt je Sitzung:
  Nach einem Update kennen bestehende Themen den Hinweis erst nach `/new`.

**Knöpfe.** Drei Arten von Rückfragen erscheinen als Karte mit Knöpfen im Thema statt als Text
mit `/approve`:

| Rückfrage | Knöpfe |
|---|---|
| Freigabe eines Befehls | Wie Hermes sie anbietet (einmal, für die Sitzung, immer, ablehnen); «Ablehnen» rot |
| Rückfrage mit Auswahl | Eine Auswahl je Knopf und «Andere Antwort …» (danach die Antwort als Nachricht schreiben) |
| Bestätigung eines Befehls (z. B. `/reload-mcp`) | «Einmal», «Immer», «Abbrechen» |

- Es zählt nur die erste Antwort je Karte, und nur die des Besitzers. Danach schliesst das Plugin
  die Karte und schreibt das Ergebnis darunter (`✓ <Knopf>` oder `⏱ Abgelaufen`).
- Läuft eine Freigabe oder Rückfrage in Hermes ab, schliesst das Plugin die Karte ebenfalls.
- Nach einem Neustart des Gateways kennt das Plugin offene Karten nicht mehr: Ein Knopf darauf
  schliesst die Karte mit «Diese Rückfrage ist nicht mehr gültig.».
- Rückfragen ohne Auswahl, mit Mehrfachauswahl oder mit mehr als sieben Auswahlen bleiben Text:
  Die Antwort ist die nächste Nachricht.
- Ältere Apps ohne Knöpfe zeigen nur den Text der Karte.

**Cron-Ergebnisse ohne Rahmen.** Hermes setzt um jedes Cron-Ergebnis einen englischen Rahmen
(«Cronjob Response: …»). Ohne ihn landet im Thema «Stream» nur das Ergebnis selbst, in der
`config.yaml` des Profils:

```yaml
cron:
  wrap_response: false
```

**Update von 0.3.0 auf 0.4.0:** Plugin aktualisieren wie unter «Plugin aktualisieren» und das Gateway
neu starten (im Multiplexer der ganze Neustart). Erst nach dem Neustart wählt Hermes die Knöpfe;
bis dahin bleiben Freigaben Text mit `/approve`. Kopplung, `.env` und Themen bleiben.

**Update von 0.4.0 auf 0.5.0 (formatierte Antworten):** Plugin aktualisieren wie unter «Plugin
aktualisieren» und das Gateway neu starten (im Multiplexer der ganze Neustart). Kopplung, `.env`
und Themen bleiben. Dass Tabellen und Listen erlaubt sind, steht im Systemprompt; Themen, deren
Sitzung den Neustart übersteht, kennen das erst nach `/new`.

**Update von 0.5.0 auf 0.5.1 (Windows):** Nur unter Windows nötig. Auf macOS und Linux ändert sich
einzig, dass ohne Node im PATH das von Hermes mitgebrachte läuft.

**Update auf 0.6.0 (Installation aus GitHub):** Am Plugin selbst ändert sich nichts. Neu kommt es
mit `hermes plugins install` aus GitHub statt als Paket; der Umstieg steht unter «Umstieg vom Paket
(bis 0.5.1)». Ab 0.6.0 verlangt das Plugin Hermes v0.23 oder neuer.

**Update auf 0.6.1 (Vorschau in ELIZA Mobile):** Plugin aktualisieren wie unter «Plugin
aktualisieren». Danach zeigt ELIZA Mobile ab Version 2026.12.9 bei Nachrichten des Bots Absender
und Text statt «Neue Nachricht». Kopplung, `.env` und Themen bleiben.

**Update auf 0.7.0 (eigener Kontoschlüssel des Bots):** Zuerst das Plugin aktualisieren wie unter
«Plugin aktualisieren», danach den Bot einmal neu koppeln wie unter «Neu koppeln». Erst dann hat
der Bot einen eigenen Kontoschlüssel, der sein Gerät bestätigt. Ohne Neukopplung, oder wenn noch
eine ältere Version den Code einlöst, meldet ELIZA Chat im Chat mit dem Bot «Der Bot … ist nicht
bestätigt», mindestens auf jedem Gerät, das neu dazukommt. Die Neukopplung braucht einen
Chat-Server mit Kontoschlüsseln (chat.myeliza.ch ab dem Erscheinen von 0.7.0). Ein älterer Server
koppelt den Bot, übernimmt den Schlüssel aber nicht; dann nach dem Update des Servers nochmals neu
koppeln. `.env` samt Speicherschlüssel, Themen und der Direktchat mit dem Verlauf bleiben, neu ist
nur der Kopplungscode.

**Update auf 0.8.0 (Modellauswahl)**

Aktualisiere das Plugin wie unter «Plugin aktualisieren» und starte das Gateway neu. Danach
kannst du mit `/model` das Modell über Knöpfe auswählen. Die bestehende Kopplung bleibt erhalten.

**Update auf 0.9.0 (Hermes-Menü und Zitate)**

Aktualisiere das Plugin wie unter «Plugin aktualisieren» und starte das Gateway neu.
Sende im Chat `/menu`. Für das Update von 0.8.0 kannst du die bestehende Kopplung behalten.

**Update auf 0.10.0 (Neustart von ELIZA Chat am 15.12.2026)**

ELIZA Chat wurde neu aufgesetzt und benötigt mindestens Version 0.10.0. Ältere Plugins bleiben offline
(im Log «client_outdated»). Den alten Bot und sein Gerät gibt es nicht mehr. Deshalb einmal neu
einrichten:

1. In ELIZA Chat unter Einstellungen → Bots den Bot neu erstellen und «Anleitung kopieren».
2. Plugin aktualisieren wie unter «Plugin aktualisieren», das Gateway dabei gestoppt lassen
   (im Multiplexer: Schritte 3 und 4 bei laufendem Gateway, danach der ganze Neustart).
3. Verzeichnis `$HERMES_HOME/eliza-chat/` löschen.
4. Den neuen Code als `ELIZA_CHAT_PAIRING_CODE` eintragen und das Gateway starten.

`ELIZA_CHAT_STORAGE_KEY` und die übrige `.env` bleiben. Der Direktchat ist neu, Verlauf und Themen
von vorher gibt es nicht mehr. Den automatischen Heimkanal führt das Plugin selbst nach; Cron-Ziele
mit einer Chat-ID (`eliza-chat:<conv>`) zeigen noch auf den alten Chat und sind anzupassen.

**Update auf 0.11.0 (Vorschläge im Eingabefeld)**

Ab 0.10.0 bleibt die Kopplung erhalten. Aktualisiere das Plugin wie unter «Plugin aktualisieren».
Schalte bei Bedarf vor dem Neustart die Funktion unter «Vorschlag für die nächste Nachricht»
ein. Ältere Chat-Clients ignorieren Vorschläge.

**Update auf 0.12.0 (Modell und Unteragenten)**

Aktualisiere Plugin und Chat-App für die neue Anzeige. Die Kopplung bleibt erhalten.
Die bestehende Modellauswahl und die Einstellungen für Unteragenten gelten weiterhin.

**Update auf 0.13.0 (Denkintensität)**

Aktualisiere Plugin und Chat-App, damit du die angeforderte Denkstufe beim Antworten auch
für Unteragenten siehst. Die Kopplung bleibt erhalten.

**Update auf 0.13.1 (Denkstufe bei langen Anfragen)**

Das Plugin liest die Denkstufe, bevor Hermes die Angaben für die Anzeige kürzt.
Es ändert den Modellaufruf nicht und wertet keine Textvorschau aus. Die Chat-App
mit der Anzeige aus 0.13.0 kann die Stufe bereits darstellen.
