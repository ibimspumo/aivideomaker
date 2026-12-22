# Rendering mit C++ und OpenGL

Die Szene liefert Modelle, Kamera und Licht. Die Engine berechnet die Bilder auf der GPU. Du kannst dieselbe Animation zuerst als Entwurf prüfen und später mit aufwendigerem Licht ausgeben. Das Format behält seine eigenen Figuren, Bewegungen und Schnittmarken.

![Links im jeweiligen Paar der Entwurf, rechts die ausgearbeitete Lichtsetzung](../../../docs/lighting.jpg)

Auf dem Weg steht die Sonne hinter dem Läufer. In der Gasse werfen warme und kühle Lampen eigene Schatten. Die Reflexionen enden an den Rändern der Pfützen. Beide Beispiele kommen ohne externes Lichtpanorama aus.

## Erster Start und manueller Build

Im Repo-Stamm mit uv, Python 3.11 oder 3.12 und OpenGL 4.3. Unter Windows x64 brauchst du die Visual Studio Build Tools mit „Desktopentwicklung mit C++“ und Windows SDK. Der Build sucht MSVC über vswhere und erzeugt den OpenGL-Loader aus glad2 2.0.8. Für Linux gibt es einen ungetesteten Buildpfad mit cc, c++ und einem funktionierenden OpenGL-Kontext. Für MP4 wird FFmpeg mit libx264 gebraucht.

```sh
uv run --locked python engine/build.py
uv run --locked town.py still --look draft --start 87 -o output/draft.png
uv run --locked town.py still --look high --start 87 -o output/high.png
```

Der erste Build benötigt Netzwerkzugriff für uv. Kompilate bleiben unter `output/native`. Nach Änderungen an C++ oder der Schnittstelle neu bauen. Shader liest die Engine bei jedem Start. Ohne `--look` nutzt der erste Bildaufruf `high` und baut die Bibliothek bei Bedarf automatisch. Alle Beispiele verwenden die bestehenden Formate und Modelle. Bei Wiederholung einen neuen Dateinamen mit `-o` wählen. `--scenes` führt Python-Code des Projekts aus, verwende es nur für vertrauenswürdige Projekte.

## Drei vollständige Beispiele

```sh
uv run --locked town.py render formats/roblox-in-this-town/sunlight --scenes --look high --settings formats/roblox-in-this-town/sunlight/sunrise.json --width 1080 -o output/weg.mp4
uv run --locked town.py render formats/roblox-in-this-town/showcase --scenes --look high --settings formats/roblox-in-this-town/showcase/rain.json --width 1080 -o output/regen.mp4
uv run --locked python engine/softboxes.py output/atelier.hdr
uv run --locked town.py render formats/roblox-in-this-town/materials --scenes --look high --environment output/atelier.hdr --set lamp_scattering=0 --set scattering=0 --set exposure=-0.38 --width 1080 -o output/atelier.mp4
```

- [Obstgarten](../../../formats/roblox-in-this-town/sunlight/scenes.py) zeigt vier Sekunden Gegenlicht durch Baumkronen. Für den Bildvergleich `still --start 83` verwenden.
- [Regengasse](../../../formats/roblox-in-this-town/showcase/scenes.py) zeigt sechs Sekunden unter einem Schirm. Bei Marke 102 sind Schatten von Schirm und Laternen gut sichtbar. [Partikel](particles.md) lassen sich mit einem festen Seed reproduzieren, auch beim Rückwärtsspringen und für Zwischenbilder.
- [Atelier](../../../formats/roblox-in-this-town/materials/scenes.py) zeigt vier Sekunden Materialvergleich. Oben stehen von links nach rechts Stahl, Messing, Keramik, Seide und Gummi. Vorne siehst du die Kamera mit klarer Linse und ein Wasserbecken. Der [Generator](../../../engine/softboxes.py) berechnet das Lichtpanorama der Softboxen lokal.

## Welche Stufe passt?

| `--look` | Einsatz |
| --- | --- |
| `legacy` | Explizite Kompatibilitätsausgabe für frühere Projekte, kein C++-Build |
| `draft` | Schneller nativer Entwurf, ohne Schatten, Oberflächendetails, AO oder Bloom |
| `studio` | Materialtest mit Sonne, Schatten, Kontaktverdunkelung im Bildraum und Bloom |
| `golden` | Warmes Außenlicht, Dunst, Lichtstrahlen und Tiefenschärfe |
| `cinema` | Tiefenschärfe, Spiegelpass für markierte Flächen und stärkere Lampen |
| `high` | Standard, zusätzlich Schatten für die ersten vier Punktlichter, Lichtstreuung, Bodenkontakt, filmische Tonkurve und weniger Umgebungslicht |

Die Reihenfolge lautet Preset, flache JSON-Datei unter `--settings`, wiederholbare `--set name=wert` und zuletzt `--ss`. Werte sind JSON-Zahlen oder `true` und `false`. [Vollständige Vorgaben und Grenzen](../../../engine/looks.py)

```sh
uv run --locked town.py still --look high --set sun_azimuth=-65 --set sun_elevation=21 --set scattering=0.25 --set dof=false -o output/abend.png
uv run --locked town.py still --look high --set lamp_shadows=0 --set reflections=false --set shadow_size=1024 --ss 1 -o output/leicht.png
```

### Sonne und Lampen inszenieren

```python
from stage import World
from plaza import streetlamp

w = World()
w.hue = "dawn"
w.sun = (0.25, 0.4, -0.88)
w.shadow = (0, 2, -4, 38)
streetlamp(w.root.at(-3, 0, 1), color="ffb063", power=1.8, radius=14)
w.root.light(4, 3, 1, "7ecfff", 8, 0.7)
```

Y zeigt nach oben. `w.sun` ist die Richtung **zur** Sonne. Über `sun_azimuth` und `sun_elevation` kannst du sie in Grad überschreiben. Azimut 0 weist nach +Z, 90 nach +X. Höhe 0,1 bis 89,9. Sonnenscheibe, gerichtetes Licht, Schattensicht und Lichtstrahlen verwenden dieselbe Richtung. Für einen Zeitverlauf ändere `w.sun` pro Bild und lasse die beiden Überschreibungen weg. `w.shadow` setzt Zentrum und Breite des Schattenbereichs in Welteinheiten. Halte ihn so klein, dass Figur, Lichtblocker und sichtbare Schatten vollständig hineinpassen.

Die ersten zehn Punktlichter werden ausgewertet. `light` erwartet X, Y, Z, sRGB-Farbe, Reichweite und Stärke. Eine sichtbare Glühbirne erhält zusätzlich ein Licht in ihrer Mitte. Die Laterne oben erledigt beides. Emission allein erzeugt keine indirekte Beleuchtung. Für jede schattenwerfende Lampe rendert die Engine sechs Tiefenbilder. Trage die wichtigsten Lampen zuerst ein. Der Radius bleibt beim Einsetzen einer Requisite in Welteinheiten.

| Gruppe | Einstellmöglichkeiten |
| --- | --- |
| Licht | `lighting`, `sun_power`, `lamp_power`, `ambient_power`, `emissive_power` und `fill` für die schwache Gegenquelle |
| Schatten | `shadows`, `shadow_size` von 512 bis 8192 in Zweierpotenzen für die Sonne, `shadow_softness`, `lamp_shadows` von 0 bis 10, `ao`, `ground_contact` von 0 bis 1 für den Boden auf `plane_y` |
| Luft | `haze` für die Ferne, `scattering` für die Sonne, `lamp_scattering` für die Lampen mit Schatten. Die Streuung braucht Licht und Schatten. |
| Optik | `dof`, `focus_distance` (0 nimmt die Szenenvorgabe oder das Kameraziel), `aperture`, `bloom`, `bloom_strength`, `exposure` in Blendenstufen, `warmth`, `tonemap`, `filmic` |
| Oberflächen | `textures`, `reflections`, `reflection_strength`, `plane_y` sowie optional `environment_strength` und `environment_rotation` in Grad |
| Auflösung | `ss` von 1 bis 4 multipliziert beide Bildachsen. Bei knapper GPU zuerst auf 1 setzen und die Anzahl der Lampenschatten reduzieren. |

Optional akzeptiert `--environment` ein 2:1-Panorama, etwa lineares Radiance HDR oder sRGB-PNG. Es liefert die diffuse Umgebungsbeleuchtung über neun Koeffizienten und Glanz über raue, gefilterte Spiegelrichtungen. Der sichtbare Himmel bleibt separat. Für Außenaufnahmen zunächst eine klare Licht- und Schattenseite komponieren. [Lichtreferenz ab 6:50](https://www.youtube.com/watch?v=tLwUxViXynU&t=410s) und [Beobachtungen mit Zeitmarken](../../../research/rendering.jsonl).

## Materialien kombinieren

Die [Bibliothek](../../../engine/materials.json) enthält `plastic`, `plastic_gloss`, `metal`, `steel`, `brass`, `cloth`, `fabric`, `silk`, `rubber`, `ceramic`, `timber`, `road`, `asphalt`, `clear_glass`, `water` und `puddle`. Der ältere Kanal `glass` dient weiterhin als stilisierte Fensterfläche. Wähle für Lichtdurchlass `clear_glass`. Die Grundfarbe sitzt an der jeweiligen Instanz.

```python
n = w.root
n.box(0, -0.1, 0, 14, 0.2, 14, "535360", "asphalt", r=0)
n.box(0, 1, 0, 1, 2, 1, "335a91", "fabric")
n.box(0, 2.05, 0, 1, 0.1, 1, "e0b364", "brass")
n.box(2, 1, 0, 1, 2, 0.05, "dcfaff", "clear_glass")
```

Lege neue Varianten im Projekt als `materials.json` an. Alternativ oder zusätzlich überschreibt `--materials datei.json` einzelne Werte. `extends` erbt von einem bereits definierten Material. Pfade sind relativ zur jeweiligen JSON-Datei. Lasse die drei Kartenfelder weg, wenn du keine eigenen Bilder hast.

```json
{
  "denim": {
    "extends": "fabric", "roughness": 0.86, "sheen": 0.24, "tiling": 1.8,
    "albedo_map": "jeans.png", "normal_map": "jeans-n.png", "orm_map": "jeans-orm.png"
  },
  "lack": {"extends": "plastic", "clearcoat": 0.82, "roughness": 0.32},
  "teich": {"extends": "water", "waves": 0.45, "transmission": 0.72}
}
```

- Der Shader kombiniert GGX-Glanz, Smith-Sichtbarkeit und Fresnel. `roughness`, `metallic`, `clearcoat`, `sheen`, `transmission` und `planar` reichen von 0 bis 1. Weitere Parameter sind Brechungsindex `ior`, `specular`, `emission`, `water`, `waves`, `normal_strength` und `tiling`.
- Grundfarbe und Albedo sind sRGB. Die Normalenkarte nutzt +Y. Die lineare ORM-Karte enthält Rot für Umgebungsverdeckung, Grün für Rauheit und Blau für Metallanteil. Die Kanäle multiplizieren die Materialwerte. Setze für eine vollständig kartengesteuerte Metallfläche `metallic` und `roughness` auf 1. Die Engine projiziert die Karten entlang der dominanten Objektachse und lädt sie als 512 × 512 Pixel. An Rundungen können Projektionsnähte entstehen.
- `reflections=true` erlaubt den zusätzlichen Spiegelpass nur für horizontale Flächen mit `planar > 0`. Setze `plane_y` auf deren Höhe. Diese Einstellung lässt den normalen Glanz anderer Materialien unverändert. Lege für Regen einzelne Wasserflächen knapp über den matten Belag. Wellen verändern die Normale zeitabhängig.
- Der Renderer rasterisiert in linearem HDR. Er unterstützt eine horizontale Spiegelebene pro Bild. Brechung verwendet die sichtbare undurchsichtige Szene. Mehrere Glasschichten, Flüssigkeitsdynamik, vollständige indirekte Lichttransportberechnung und der Import von Blender-Shadergraphen sind nicht implementiert.

## Ein anderes Format anbinden

[renderer.h](../../../engine/native/renderer.h) beschreibt die Schnittstelle. [device.py](../../../engine/device.py) verwaltet einen dedizierten OpenGL-Kontext. Ein Adapter liefert Dreiecke mit Position, Normale und UV, Instanzen mit Transformation und Materialzeile sowie Kamera, Lichter und Zeit. Der [Town-Adapter](../../../formats/roblox-in-this-town/engine/native_projector.py) zeigt die Übergabe. Die Ausgabegröße ist im C++-Kern frei. Hochformat, Regiemarken, Sprache und FFmpeg-Export gehören zum jeweiligen Format.

Standardtests laufen mit `uv run --locked python -m unittest discover -s tests`. Setze für die zusätzlichen GPU-Tests nach dem Build in PowerShell `$env:AV_GPU_TESTS='1'`. Die Tests prüfen unter anderem Lichtblocker, Sonnenrichtung, Kontakt, Zeitverlauf im Wasser und identische trockene Böden bei ein- und ausgeschaltetem Spiegelpass.
