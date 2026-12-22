# AI Video Maker einrichten

Dieses Dokument führt den Agenten durch die Ersteinrichtung und Reparatur. Bearbeite die Schritte selbst. Der Nutzer braucht keine Befehle, keine Kenntnis technischer Begriffe und keinen Code-Editor. Die Einrichtung endet mit einem Testbild und dem Status der gewählten Funktionen. Lege keine Folge an und frage weder nach Story noch nach Werbung, Sprechtext oder CTA.

## 1. Arbeitsort feststellen

- Prüfe das aktuelle Verzeichnis. Enthält es bereits dieses Projekt mit `AGENTS.md`, `pyproject.toml`, `town.py` und `engine/`, arbeite dort weiter. Prüfe auch einen vorhandenen Unterordner `aivideomaker/`. Vermeide verschachtelte Kopien und behalte lokale Änderungen. Lies [AGENTS.md](AGENTS.md) und das lokale Profil, soweit vorhanden.
- Fehlt das Projekt, prüfe zuerst Git. Klone `https://github.com/ibimspumo/aivideomaker.git` im leeren Zielordner nach `.`. Verwende bei einem belegten Arbeitsordner einen freien Unterordner `aivideomaker`. Wenn mehrere Kopien vorliegen oder das Ziel belegt und unklar ist, lass den Nutzer im Fragentool den Ort auswählen. Nichts löschen oder zurücksetzen. Wechsle in den Repo-Stamm.
- Sag kurz, in welchem Ordner du arbeitest und wofür die Werkzeuge gebraucht werden. Zum Beispiel „Ich richte AI Video Maker hier ein und prüfe mit einem Testbild, ob dein Rechner die Grafik berechnen kann. Eine eigene Folge starten wir später.“

## 2. Nur fehlende Werkzeuge einrichten

Für eine ausdrücklich reine 2D-Einrichtung genügen Git, uv, Python und FFmpeg mit ffprobe. Überspringe dann die C++-Installation.

Prüfe mit den Mitteln des Betriebssystems, was schon verfügbar ist. Installiere fehlende Voraussetzungen im erlaubten Umfang und überspringe vorhandene. Kündige größere Systeminstallationen mit Zweck und Umfang an. Sind Systemfreigaben nötig, erkläre, welches Fenster der Nutzer bestätigen soll. Lass ihn keine Terminalbefehle abtippen.

**Windows x64** ist der geprüfte Weg. Verwende PowerShell und `Get-Command`. Starte von diesen Befehlen nur die jeweils notwendigen. Wenn Git zum Klonen fehlt, erledige das zuerst.

```powershell
winget install --id Git.Git --exact
winget install --id astral-sh.uv --exact
winget install --id Gyan.FFmpeg --exact
winget install --id Microsoft.VisualStudio.2022.BuildTools --exact --override "--wait --passive --norestart --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
```

- Git holt das Projekt. [uv](https://docs.astral.sh/uv/getting-started/installation/) richtet die passende Python-Version und lokale Pakete ein. FFmpeg und ffprobe liefern Bild- und Tonexport. Vorhandene Installationen anderer Anbieter sind bei bestandenem Test ausreichend.
- Die [C++-Build-Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) werden für die 3D-Bildberechnung benötigt. Verwende vor der Installation die Prüfung unten. Ist Visual Studio schon vorhanden, ergänze im Installer nur die fehlenden Komponenten für „Desktopentwicklung mit C++“ inklusive MSVC x64 und Windows SDK. Ohne WinGet nutze die offiziellen Installationswege für [Git](https://git-scm.com/download/win), uv, [FFmpeg](https://ffmpeg.org/download.html) und die Build Tools. Aktualisiere nach einer Installation die Suchpfade des laufenden Prozesses oder öffne eine neue Shell und prüfe erneut.
- Unter Linux prüfe Git, uv, FFmpeg mit libx264, ffprobe, cc, c++ mit C++17 und einen lokalen OpenGL-4.3-Kontext. Nutze den vorhandenen Paketmanager. Der Linux-Build ist experimentell. Unter macOS wird die 3D-Pipeline derzeit nicht unterstützt. Fehlenden Grafikzugriff klar melden. Einrichtung von Datenbank und optionaler Stimme unabhängig fortführen.

Arbeite immer im Repo-Stamm. Auf einer frischen Kopie `uv sync --locked` ausführen. Bei Wiederholung installierte Extras mit `uv sync --locked --inexact` bewahren. Anschließend `uv run --locked tools/prepare.py --check` ausführen. Prüfe für reines 2D nur Git, uv, FFmpeg, libx264 und ffprobe. Ignoriere dann fehlendes C++ und OpenGL sowie den dadurch ausgelösten Code 2. Behebe fehlende benötigte Werkzeuge soweit möglich. Bei `opengl43` ohne GPU prüfe Grafiktreiber und Zugriff auf eine lokale Grafiksitzung. Ein fehlendes SDK zeigt sich eventuell erst beim Build. Keine optionalen Recherchepakete, Stimmenmodelle oder Sounddateien auf Vorrat laden.

## 3. Lokale Funktionen prüfen

Prüfe nach der Paketinstallation mit `uv run --locked video.py list`, ob die Formate und ihre Skills gefunden werden. Für reines 2D führe `uv run --locked research.py init` und `uv run --locked video.py dread-archives still --width 270 -o output/setup-2d.png` aus. Wähle bei Wiederholung eine freie Nummer. Prüfe das Bild und fahre bei Schritt 4 fort.

Für die vollständige Einrichtung führe `uv run --locked tools/prepare.py` aus. Die [Prüfung](tools/prepare.py) erstellt `projects/` für private Dateien und `output/` für Ergebnisse. Sie führt `uv run --locked research.py init` aus und erzeugt bei funktionierendem Compiler und OpenGL mit `uv run --locked town.py sheet --width 270 -o output/setup.jpg` eine Vorschau der eingebauten Demo. Die Engine baut sich beim ersten Aufruf selbst. Bei Wiederholung entstehen nummerierte Dateien.

Öffne das ausgegebene Bild selbst. Prüfe alle acht Felder auf lesbare Figuren, Farben und vollständige Ausgabe. Verlinke es im Abschluss. Bei Fehlern repariere die Ursache, wiederhole den betroffenen Schritt und erhalte alte Dateien. Fehlt Grafikunterstützung, nenne genau diese Einschränkung und markiere den Grafiktest als offen. Kein Storyentwurf als Ersatz.

## 4. Stimme über das eingebaute Fragentool

Prüfe mit `uv run --locked tools/eleven.py status` lokal, ob bereits ein Zugang vorhanden ist. Die Ausgabe enthält nur einen Status. Berücksichtige die bisherige Auswahl aus `projects/profile.md`. Bei bewusst übersprungener Verbindung ohne neuen Wunsch keine Nachfrage und keine externe Anfrage.

- Bei `configured` und gewähltem ElevenLabs-Zugang prüfe wie in [Konto und Zugang](skills/text-to-speech/references/installation.md) beschrieben. Bei bestätigter Verbindung alle Konto- und Schlüsselfragen überspringen.
- Bei fehlender Vorgabe verwende **das eingebaute Fragentool**. Stelle eine verständliche Auswahlfrage. Bei `configured` biete „Vorhandene Verbindung prüfen“ zuerst an. Sonst frage „Möchtest du später Stimmen und Geräusche mit ElevenLabs erstellen? Du kannst kostenlos anfangen. Je nach Nutzung kann später ein Abo nötig sein.“ Biete „Ja, ich habe schon ein Konto“, „Ja, hilf mir beim Anmelden“ und „Später, erst einmal ohne ElevenLabs“ an.
- Bei Zustimmung folge [Konto und Zugang](skills/text-to-speech/references/installation.md) ab dem passenden Schritt. Öffne Seiten und Editor für den Nutzer selbst. Bei „Später“ überspringe den gesamten Vorgang. Frage nur im Ausnahmefall kurz im Chat, wenn kein Fragentool verfügbar ist. Nutze das Fragentool ausschließlich für Entscheidungen und Bestätigungen. Schlüssel, Kennwörter und Zahlungsdaten gehören nie in den Chat.

## 5. Abschließen

Ergänze die gewählte Sprachoption und den Prüfstatus knapp in `projects/profile.md`. Erhalte alle sonstigen Einträge. Speichere keine Zugangsdaten oder Kontodetails. Berichte in der Sprache des Nutzers über Arbeitsort, getestete Vorschau, Tonwerkzeuge und den optionalen Zugang. Unterscheide „verbunden“, „übersprungen“ und „Prüfung offen“. Sage, ob etwas noch fehlt. **Hier endet das Setup.**
