# In this town · Werkzeugkarte

Alle Befehle im Repo-Stamm. `uv run --locked` kann in einer eingerichteten Umgebung durch deren Python ersetzt werden, unter Windows etwa `.venv/Scripts/python.exe`. Der erste Bildaufruf baut den C++17-Renderer und braucht OpenGL 4.3. Für Ton und Videos wird FFmpeg benötigt.

Beginne mit `uv run --locked town.py catalog`. Die [Vorlage](performance.json) kombiniert [Aktionen, Mimik und Kamera](PERFORMANCE.md) mit [Soundmarken](../../skills/sound-design/references/mix.md). Bearbeite die lokale `edit.json`. Für die frühere Demo wähle bei `new` zusätzlich `--template classic`.

```sh
uv run --locked town.py new projects/story
uv run --locked town.py sheet projects/story --width 270 --look draft
uv run --locked town.py render projects/story --fetch --start 0 --end 90 -o projects/story/hook.mp4
uv run --locked town.py render projects/story --fetch --width 1080 --fps 60 -o projects/story/v1.mp4
```

Ohne Projekt nutzen `sheet` und `render` die [Demo](demo.json). `sheet` zeigt acht gleichmäßig verteilte Bilder des gewählten Zeitraums. `--clean` entfernt die Wortspur. Requisiten und eingeblendete Messinstrumente bleiben. `--ss` erhöht die interne Auflösung, `--blur` wertet zusätzliche Posen bei schnellen Bewegungen aus. Bei knappem Grafikspeicher mit Breite 270 und Standardwerten anfangen. Vor dem Rendern einen neuen Zieldateinamen wählen.

## Licht und Material

Standard ist C++ mit `high`. Für eine Probe genügt `--look draft`. Bei fehlendem Compiler ist `--look legacy` ein ausdrücklicher Ausweichweg. Für einen erneuten Build `uv run --locked python engine/build.py` verwenden. [Einrichtung, Lichtquellen und Materialwerte](../../skills/rendering/references/engine.md) · [Partikel](../../skills/rendering/references/particles.md)

Vergleiche bei unveränderter Kamera einen einzelnen Zeitpunkt über `still --start`. Bei `high` werfen bis zu vier Punktlichter standardmäßig Schatten. Stelle die wichtigsten Lampen in der Szene zuerst auf. Die Bodenfläche bleibt matt, solange du ihr ein raues Material wie `asphalt` gibst. Gib Pfützen ihre eigene Geometrie mit `puddle`. Lasse bei einer Tagesszene das HDR-Panorama zunächst weg.

```sh
uv run --locked town.py still formats/roblox-in-this-town/showcase --scenes --start 102 --look draft -o output/entwurf.png
uv run --locked town.py still formats/roblox-in-this-town/showcase --scenes --start 102 --look high --settings formats/roblox-in-this-town/showcase/rain.json -o output/licht.png
```

## Schnittliste

Die Datei `edit.json` im Projekt nutzt 30 Regiemarken pro Sekunde, auch bei 60 fps. Anfang inklusive, Ende exklusiv. Ein Shot `["race", 610, 700]` dauert drei Sekunden. Die Kamera und Bewegung kommen aus den Quellmarken des Presets. Untertitel, Mix und CLI-Bereich beziehen sich dagegen auf den fertigen Schnitt ab null.

| Name | Marken | Auswahl |
| --- | --- | --- |
| opening | 0–187 | Bürgermeister, Überholmanöver ab 53, Held ab 143, drei Sprints ab 166 |
| play | 187–345 | Arbeitsplatz, Monitor ab 197, Slide, Wandlauf ab 262, Haken ab 289 |
| challenge | 345–610 | Wette, Preis, Oma, Kevin mit Flagge, Startposition |
| race | 610–829 | Sprint, Sprung, Ziel bei 700, Stoppuhr, Medaille ab 774 |
| replay | 829–1350 | Kamera, Rücklauf, Greifhaken, Salto ab 965, Landung bei 1104, zweiter Passagier |
| reaction | 574–597 | Trockener Blick am Schreibtisch |
| jump | 404–563 | Sprungtest mit Rathaus, losen Schuhen und Düsen |

- `"captions": [[0, 15, "In this town,"], [15, 32, "WHY?", "#ffda36"]]` setzt kurze, sortierte, überlappungsfreie Einblendungen. Bei Bedarf Wörter zusammenfassen. Die gespeicherten Mundbewegungen gehören zum ursprünglichen Take. Bei neuem Dialog die Mundposen in eigenen Szenen an die neuen Wortzeiten binden.
- `"audio": "mix.wav"` bindet den fertigen Mix ab Sekunde null ein. Ohne dieses Feld mischt der Renderer den `sound`-Block. `--fetch` erlaubt den Abruf fehlender Buttons. Mit `--silent` bleibt der Export stumm. Bereite Sprache, Musik und Effekte getrennt vor. Der Export kürzt längeren Ton und füllt kürzeren mit Stille.
- `"logo": "logo.png"` nutzt ein transparentes, hochauflösendes Bild im Verhältnis etwa 5,2 zu 1. Ohne Logo bleibt diese Ebene transparent.
- Für `play` ab 197 benötigt der benutzte Abschnitt eigene Clips im Projekt. Bei vollständigem Durchlauf mit 60 fps mindestens 86 Frames in `Slide.mp4`, 115 in `Wall.mp4`, 136 in `Hook.mp4`. 16:9-Aufnahmen mit Aktion in der Bildmitte verwenden. Der Monitorton gehört in den Mix.

## Eigene Szenen

`new` legt eine Kopie von [scenes.py](scenes.py) an. Für einen ersten Test ersetze den gesamten Inhalt von `edit.json` durch `{"shots":[["look",0,60]],"captions":[[18,46,"WAS?!"]]}`. Dann `uv run --locked town.py sheet projects/story --scenes --width 270 -o projects/story/oma.jpg`. Auch beim Rendern `--scenes` angeben. Das führt den Python-Code des Projekts aus, deshalb nur mit vertrautem Code verwenden.

Eine neue Funktion nimmt die Quellmarke einschließlich halber Schritte entgegen und gibt eine vollständige `World` zurück. In `SCENES` registrieren. Die Pose muss bei einem Sprung zu einer beliebigen Marke reproduzierbar bleiben. Y zeigt nach oben, +Z ist die Blickrichtung in Ruhe, Winkel in Grad.

| Bedarf | Einstieg in den Code |
| --- | --- |
| Rollen und Gestik | [cast.py](engine/cast.py) mit `actor` für `hero`, `gran`, `mayor` oder 0–19. `cat` für Kevin. [art.py](engine/art.py) zeichnet Gesichter |
| Bewegung und Kamera | [street.py](engine/street.py) mit `runner`, `spectators`, `rail`, `kick`, `gust`. [race.py](engine/race.py) für Seil, Konfetti und Rennen |
| Kulissen und Props | [plaza.py](engine/plaza.py), [room.py](engine/room.py), [props.py](engine/props.py), [snail.py](engine/snail.py) |
| Bildaufbau | [scene.py](../../engine/scene.py) für `World` und `Node`, [projector.py](../../engine/projector.py) für die GPU und [camera.py](../../engine/camera.py) für `project(world)` zur Messung der Bildpositionen |
| Schnitt | [timeline.py](engine/timeline.py) und [captions.py](engine/captions.py) |

Kopiere für neue Folgen nur die Projektdateien. Ein Schnitt oder eine Änderung des Tons braucht weder einen neuen Cast noch neue Shader.
