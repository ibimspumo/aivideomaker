# AI Video Maker

Produziere animierte Hochkantvideos mit einem Coding-Agenten und eigenen 3D-Figuren. Der Agent baut die Folge aus vorhandenen Modellen, Bewegungen und Soundmarken. Ein C++-Renderer berechnet das Bild lokal auf der GPU.

## Ein Satz für deinen Agenten

```text
Klone https://github.com/ibimspumo/aivideomaker, lies AGENTS.md und richte mit mir mein erstes Video ein.
```

Der Agent fragt nach Idee, Sprache und Stimme und prüft ein erstes Bild. Hast du die Repo bereits, genügt „Lies AGENTS.md und richte mit mir mein erstes Video ein.“

## In this town

![Eine Figur läuft los, bremst vor Kevin, springt und reagiert](docs/performance.jpg)

Die erste [spielbare Vorlage](formats/roblox-in-this-town/performance.json) dauert 4,8 Sekunden. Ersetze in der Schnittliste `"hero"` durch `"gran"` und die Oma übernimmt denselben Auftritt. Das gemeinsame Rig steuert 23 menschliche Rollen. Kevin hat ein eigenes Katzenmodell. Lauf, Sprint, Bremsung, Sprung, Gesten, Kopfhaltung, Blinzeln und Mundbewegungen lassen sich aufeinander abstimmen.

- [Figuren und Bewegungen](formats/roblox-in-this-town/PERFORMANCE.md) mit einem vollständigen JSON-Beispiel
- [Werkzeugkarte](formats/roblox-in-this-town/TOOLS.md) mit fertigen Szenen aus drei Produktionen
- [Sounddesign](docs/SOUND.md) mit 100 Myinstants-Links, passender Regieanweisung, lokaler Wiederverwendung und optionalen ElevenLabs-Takes
- [Produktionsablauf](skills/roblox-in-this-town/SKILL.md) vom ersten Satz bis zur geprüften MP4

## Lokal starten

Unter Windows x64 brauchst du [uv](https://docs.astral.sh/uv/), Visual Studio Build Tools mit „Desktopentwicklung mit C++“ und Windows SDK sowie OpenGL 4.3. Für Ton und Video kommen FFmpeg mit libx264 und ffprobe hinzu. Der erste Bildaufruf baut die Engine. Die Vorschau braucht weder API-Schlüssel noch Sounddownloads.

```sh
uv sync --locked
uv run --locked research.py init
uv run --locked town.py new projects/folge-01
uv run --locked town.py sheet projects/folge-01 --look draft --width 270
uv run --locked town.py render projects/folge-01 --fetch --width 1080 --fps 60
```

Die Ausgabe liegt unter `projects/folge-01/preview.mp4`. `--fetch` lädt nur die im Schnitt eingesetzten, noch fehlenden Meme-Sounds lokal herunter. Nutze nur für deinen Einsatz freigegebene Aufnahmen. Für eine stumme Ausgabe ersetze `--fetch` durch `--silent`. Mit `-o projects/folge-01/v2.mp4` behältst du die erste Version. Eine reine Tonänderung braucht [keinen neuen Bildexport](docs/SOUND.md#ton-ändern-und-gerenderte-bilder-behalten).

## Licht und Oberflächen

![Jeweils links Draft und rechts High. Morgenlicht im Obstgarten und Laternen in der Regengasse.](docs/lighting.jpg)

Jedes Paar zeigt dieselbe Pose und Kamera. Links siehst du den Entwurf mit `--look draft`, rechts die fertige Lichtsetzung mit `high` und den jeweiligen Szeneneinstellungen. Sonne und Laternen werfen Schatten. Nur die Pfützen spiegeln die Straße. Die [Engine-Anleitung](engine/README.md) erklärt Materialien, Partikel, Licht und die drei ausführbaren Beispiele. Für ältere Projekte ist `--look legacy` verfügbar.

## Referenzen und Sounds recherchieren

```sh
uv run --locked research.py find Goldfisch
uv run --locked research.py --concept rendering find lighting
uv run --locked research.py sounds bremsen
```

Die [SQLite-Datenbank](research/README.md) enthält sieben Story-Referenzen, zwei Tutorials mit Zeitmarken und einen getrennten [Soundkatalog](research/sounds.jsonl). Jeder Videoeintrag verlinkt das Original. Der [Recherche-Skill](skills/video-research/SKILL.md) beschreibt YouTube, TikTok, lokale Transkripte und wiederholbare Studien. Downloads, Kommentare und Volltexte bleiben im eigenen Projekt.

## Das Framework erweitern

Jedes Format hat seine Modelle und einen Beispielschnitt unter `formats/` sowie einen Einstieg unter `skills/`. Die Engine, Tonmischung und Recherche sind gemeinsam nutzbar. [Entwicklung](docs/DEVELOPMENT.md) · [Herkunft der Bestandteile](docs/SOURCES.md) · [MIT-Lizenz](LICENSE)

Die MIT-Lizenz gilt für den eigenen Code und die eigenen Modelle. Fremde Aufnahmen, verlinkte Sounds und externe Dienste sind davon ausgenommen. Schriften und übernommene Bestandteile behalten ihre Lizenzen. Das Projekt ist unabhängig von Roblox.
