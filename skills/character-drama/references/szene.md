# Regie und Projektdatei

`new` kopiert die [vollständige Vorlage](../../../formats/character-drama/demo.json) als `edit.json` in den Zielordner. Ändere die UTF-8-Datei mit einem Texteditor. Bei `still` und `render` funktioniert auch ein direkter JSON-Pfad. Vorhandene Projekte und Ausgaben bleiben erhalten. Wähle je Version einen neuen Ausgabepfad.

## Zeit und Raum

Alle Zeitangaben sind Sekunden. Jede Einstellung beginnt am Ende ihrer Vorgängerin. Auf der exakten Schnittmarke sieht man bereits die nächste Einstellung. Die letzte Marke legt die Filmlänge fest. `--time` liegt im halboffenen Bereich von 0 bis zur letzten Marke. Bei 30 fps liegen zwischen 0 und 8 Sekunden 240 Bilder.

Die Bühne verwendet Meter und Grad, Y zeigt nach oben, die Figuren schauen in ihrer Grundpose nach +Z. Vor der Kamera liegt der Aufzug. Seine Schiebetür liegt bei Z −1,4, die Anzeige bei Y 2,93. Dahinter beginnt der kühle Gang. Plane bei einer Figur hinter der Tür mindestens 0,85 m Platz zwischen Kopfzentrum und Tür. Die Kamera kann die offene Vorderseite frei passieren.

| Gruppe | Regie |
| --- | --- |
| `set` | `wall`, `trim`, `light`, `backlight` sind sechsstellige RGB-Hexwerte ohne Raute. `indicator` ist der kurze Titel der Tafel, `number` der Hauptwert als Zeichenkette. Für zweistellige Werte ausgelegt. |
| `set.doors` | Paare aus absoluter Zeit und Öffnung von 0 bis 1. Die erste Marke beginnt bei 0. Für einen Halt denselben Wert an zwei verschiedenen Zeiten setzen. |
| `cast` | Der Schlüssel benennt die Rolle. `style` wählt `crew` mit Seitenscheitel und Narbe oder `bob` mit kinnlangem Haar. `copy` bewahrt diese Merkmale. `skin`, `hair`, `eyes`, `coat`, `accent` bestimmen die Farben. `position` und `yaw` setzen Standort und Grundrichtung. Mit `copy` eine Originalrolle benennen und nur Abweichungen überschreiben. |
| `pose` | Jede Zeile enthält [Zeit, Drehung, Nicken, Seitneigung, Blick, Alarm, Arm]. Die ersten drei Winkel sind relativ zur Grundhaltung. Blick −1 bis +1, Alarm und Arm 0 bis 1. Die erste Marke beginnt bei 0. Zwischenwerte werden weich interpoliert. Der letzte Zustand bleibt stehen. |
| `shots` | `until` endet absolut. `from` und optional `to` enthalten [Kamera X, Y, Z, Ziel X, Y, Z, vertikaler Bildwinkel, optional Rollwinkel]. Das Ziel legt auch die Schärfeebene fest. Für eine Nahaufnahme auf die Augen zielen. |
| `speaker` | Aktiviert rhythmische Mundbewegung der genannten Rolle für diese Einstellung. Für Pausen eine eigene Einstellung ohne Sprecher verwenden. Die Bewegung läuft unabhängig von gesprochenen Phonemen. |
| `point` | Blendet einen separaten 3D-Unterarm mit den Farben der Rolle im Raum vor der Anzeige ein. Für die kurze Detailkamera der Vorlage vorgesehen. In der Totalen weglassen. |
| `caption` und `lines` | Kurze, einzeilige Texte. Sternchen vor einem Wort färbt es gelb. `lines` ersetzt den aktuellen Text nach Sekunden **seit Beginn der Einstellung**. Leerer Text beendet die Einblendung. |
| `cues` | Paare aus absoluter Zeit und Klang. `bell` für die Anzeige, `slide` für die Tür, `pulse` für die Reaktion. Alle Effekte und das Motorgeräusch entstehen lokal aus Schwingungen und gefiltertem Rauschen. |

## Beispiel für eine alternative Einstellung

Tausche die dritte Einstellung in der Vorlage gegen dieses Objekt aus. Kamera, Zeitfenster und Anschlussschnitt bleiben erhalten. Zwei kurze Einsätze trennen die Anrede vom Hinweis.

```json
{
  "until": 4.55,
  "from": [-0.13, 2.13, 1.54, 0.444, 2.018, 0.06, 38],
  "to": [-0.07, 2.15, 1.31, 0.437, 2.045, 0.06, 37],
  "speaker": "Juna",
  "lines": [[0, "LIO …"], [0.55, "DIE *TÜR!"], [1.50, ""]]
}
```

## Ausgabe und Kontrolle

`--look high` ist Standard mit nativen Schatten und Tiefenschärfe. Die kleine Blende und reduzierte Lichtstreuung erhalten die Details der Augen. Für exaktes 9:16 eine Breite wie 360, 540, 720 oder 1080 wählen. Sonst wird die Höhe auf einen geraden Wert gerundet. `--clean` entfernt Dialogtext, die Tafel bleibt Teil der Szene. `--silent` entfernt die gesamte Tonspur. Mit `--voice projects/aufzug/dialog.wav` eine lokale, auf die volle Schnittfolge abgestimmte Aufnahme ab Sekunde 0 beimischen. Längere Aufnahmen enden mit dem Film. `--fps` bestimmt die Ausgabe mit 30 als Standard.

```sh
uv run --locked video.py character-drama still --time 5.85 --clean --width 540 -o projects/aufzug/tueren.png
uv run --locked video.py character-drama render projects/aufzug --fps 30 --voice projects/aufzug/dialog.wav -o projects/aufzug/sprache.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of compact projects/aufzug/sprache.mp4
```

Das Feld `set.tone` mit `noir` wählt die industrielle Kabine und die Konturen des GPU-Shaders. Für die optionale bunte Variante siehe [playful.json](../../../formats/character-drama/playful.json) mit `cap` und `buns`. Die Kamera der Vorlage ist auf die jeweilige Augenhöhe abgestimmt.

Für eigene Kulissen [drama_scene.py](../../../formats/character-drama/drama_scene.py) und für die Geometrie und Gelenke [serious.py](../../../formats/character-drama/serious.py) verwenden. Die Vorlage enthält Standposen mit bewegtem Oberkörper. Füße bleiben an ihrem Standort. Größere Ortswechsel brauchen eine eigene Bewegung. Die [Engine-Referenz](../../rendering/references/engine.md) beschreibt OpenGL, den Build und die Lichtparameter.
