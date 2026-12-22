# Konto und Zugang für ElevenLabs

Nutze diese Anleitung für die optionale Verbindung in [SETUP.md](../../../SETUP.md). Führe die Befehle selbst im Projektordner aus. Erkläre immer nur den gerade nötigen Schritt. Setze nach einer Bestätigung mit dem nächsten Schritt fort. Bleibe bei Problemen an der betroffenen Stelle. „Später“ ist immer möglich.

## Vorhandenen Zugang übernehmen

`uv run --locked tools/eleven.py status` erkennt einen Eintrag in der lokalen `.env` oder einen bereits eingerichteten Zugang über `ELEVENLABS_API_KEY`. Bei `configured` und gewünschter Verbindung direkt zu „Verbindung prüfen“. Ein vorhandener Browser-Login allein stellt keine Verbindung mit dem lokalen Projekt her.

## Konto und Kosten erklären

Sage in einfachen Worten „ElevenLabs kann Text vorlesen und Geräusche machen. Beim Erzeugen wird Guthaben verbraucht. Zum Ausprobieren gibt es ein kostenloses Kontingent. Wenn es aufgebraucht ist oder du eine kostenpflichtige Stimme möchtest, kann ein bezahlter Tarif nötig sein. Wir kaufen jetzt nichts.“

Bei einem neuen Konto öffne mit `uv run --locked tools/eleven.py open signup` die [Registrierung](https://elevenlabs.io/app/sign-up) im Standardbrowser. Erkläre „Melde dich zum Beispiel mit Google oder deiner E-Mail an. Bestätige deine E-Mail, falls du dazu aufgefordert wirst.“ Frage danach im Fragentool „Bist du angemeldet?“ mit „Ja“, „Ich brauche Hilfe“ und „Später“. Bei bestehendem Konto öffne direkt die Schlüsselverwaltung. Bei einer Anmeldeaufforderung dort bleibt der Nutzer im eigenen Browser.

Wenn Kosten zur Entscheidung stehen, öffne `uv run --locked tools/eleven.py open pricing` und lies die [aktuellen Tarife](https://elevenlabs.io/pricing/api). Vergleiche den regulären Betrag, Abrechnungszeitraum und Leistungsumfang. Weise darauf hin, dass Bibliotheksstimmen im kostenlosen API-Tarif eingeschränkt sind. Für gewerbliche Nutzung die [Tarifbedingungen](https://elevenlabs.io/pricing) prüfen. Der Nutzer wählt und bestätigt einen Kauf selbst. Eine lokale Installation und der Grafiktest brauchen kein Abo.

## Den persönlichen Zugang erstellen

1. Erkläre „Damit dein Rechner bei ElevenLabs sprechen darf, braucht er einen persönlichen Zugangscode. Auf der Seite heißt er API Key. Er ist so privat wie ein Passwort. Bitte füge ihn nie in den Chat ein.“
2. Öffne mit `uv run --locked tools/eleven.py open keys` direkt die [Schlüsselverwaltung](https://elevenlabs.io/app/developers/api-keys). Falls der Browser nicht aufgeht, gib den anklickbaren Link aus. Falls die Oberfläche umleitet, nach dem Anmelden über **Developers** oder **MCP and API** zu **API Keys** gehen. Ein schon vorhandener, sicher gespeicherter Schlüssel mit passenden Rechten kann weiterverwendet werden.
3. Zeige dem Nutzer diese kurzen Schritte. „Klicke auf **Create Key** oder **Create API Key**. Nenne den Schlüssel **AI Video Maker**. Lass **Restrict Key** eingeschaltet. Ändere nur diese Zeilen.“

| Einstellung in ElevenLabs | Auswahl | Zweck |
| --- | --- | --- |
| Text to Speech | Access | Text sprechen |
| Voices | Read | Verbindung prüfen und Stimmen auswählen |
| Sound Effects | Access | Eigene Geräusche erzeugen. Bei reiner Sprachnutzung weglassen. |

Alle übrigen Berechtigungen bleiben auf **No Access**. Keine Schreibrechte für Stimmen, keine Kontoverwaltung und kein Zugriff auf den Verlauf. Ein freiwilliges Credit-Limit begrenzt den Verbrauch dieses Schlüssels.

## Im privaten Eingabefeld oder Editor speichern

Ist eine ausdrücklich private Eingabe für Zugangsdaten verfügbar und gewünscht, verwende sie. In T3 Code ist das `request_secret` mit `delivery: file`. Gib die [Schlüsselverwaltung](https://elevenlabs.io/app/developers/api-keys) als Link an. Verarbeite den Wert nur aus der übergebenen Datei in einem lokalen Befehl, ohne Ausgabe, Argumentwert oder Protokollierung. Prüfe, dass `.env` im Repo-Stamm ignoriert und keine Verknüpfung ist. Erhalte andere Einträge und aktualisiere nur `ELEVENLABS_API_KEY`. Gehe dann direkt zur Verbindungsprüfung. Ein normales Fragentool darf nur die Wahl des Verfahrens abfragen.

## Im Editor speichern

Öffne **vor dem letzten Klick auf Create Key** mit `uv run --locked tools/eleven.py edit` die lokale, von Git ignorierte `.env` direkt im Editor. Unter Windows öffnet sich Notepad, auf anderen unterstützten Desktops ein einfacher Texteditor. Fehlt ein Editor, öffne die bereits angelegte Datei in einem lokal verfügbaren einfachen Texteditor. Der Nutzer braucht keinen Dateinamen einzugeben. Die Datei enthält den Zugang im Klartext und bleibt auf dem Rechner. Zeige ihren Inhalt nie im Chat und verwende dafür keine Bildschirmaufnahme.

Sage „Klicke jetzt auf **Create Key** und dann auf **Copy**. Den vollständigen Code siehst du nur einmal. Im geöffneten Editor markiere nur das Wort **HIER_EINFUEGEN** und füge den Code mit **Strg+V** ein. Lass das Gleichheitszeichen stehen. Speichere mit **Strg+S** und schließe das Fenster.“ Auf dem Mac stattdessen **⌘V** und **⌘S**. Bei einer schon vorhandenen Zeile ersetze nur den Wert rechts von `ELEVENLABS_API_KEY=`. Keine anderen Zeilen verändern.

Frage im eingebauten Fragentool „Hast du die Datei gespeichert?“ mit „Gespeichert“, „Ich sehe kein Fenster“, „Ich brauche Hilfe“ und „Später“. Keine Eingabe des Codes in einem Fragefeld. Bei Problemen frage nur nach dem sichtbaren Schritt. Bei Verlust des einmal angezeigten Codes einen neuen Schlüssel anlegen. Bei versehentlicher Offenlegung den Nutzer auf das Sperren und Ersetzen des betroffenen Schlüssels hinweisen. [Anleitung von ElevenLabs](https://elevenlabs.io/docs/help-center/technical/how-do-i-authorize-myself-using-an-api-key)

## Verbindung prüfen

Führe nach Bestätigung `uv run --locked tools/eleven.py check` aus. Dieser Test liest nur eine Seite der [Stimmenliste](https://elevenlabs.io/docs/api-reference/voices/search) und gibt keine Kontoinhalte aus. Er erzeugt keine Audiodatei.

- `voices_read_ok` bedeutet, dass die Stimmenabfrage gelungen ist. Das bestätigt keine Generierungsrechte oder verfügbaren Credits.
- Bei `missing` oder `check_paste` den Editor erneut öffnen, die eine Zeile erklären und das Speichern bestätigen lassen. Bei `duplicate_entry` soll der Nutzer die doppelte Schlüsselzeile im Editor bereinigen. Bei `save_as_utf8` die Datei als UTF-8 speichern.
- Bei `permission_missing` über **… → Edit** das Leserecht für **Voices** prüfen. Bei `key_rejected` oder `access_denied` die Aktivierung und den kopierten Wert prüfen. Kein pauschales Freigeben aller Rechte.
- Bei `connection_failed`, `try_later` oder `api_error` die Datei unverändert lassen. Später erneut versuchen. Bei `unsafe_env_path` keine verknüpfte Datei verändern. Bei `open_manually` den zurückgegebenen Link anklickbar anbieten.

Sage zum Abschluss entweder „Die Verbindung funktioniert. Wir haben noch keine Aufnahme erzeugt.“ oder beschreibe knapp den offenen Schritt. Danach zurück zum Abschluss von [SETUP.md](../../../SETUP.md).
