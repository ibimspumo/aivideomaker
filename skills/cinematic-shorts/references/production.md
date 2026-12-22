# Projekt und Regie

Das Format nutzt den gemeinsamen Szenengraphen und den nativen C++-Projektor mit OpenGL. Siehe [Engine](../../rendering/references/engine.md) und [CLI](../../../formats/cinematic-shorts/cli.py). Ohne Projektargument verwenden `still` und `render` die Demo. `new` kopiert zwei Dateien in ein neues Verzeichnis und schützt vorhandene Projekte vor dem Überschreiben.

## Den Schnitt anpassen

Alle Zeitangaben in [edit.json](../../../formats/cinematic-shorts/demo/edit.json) sind Sekunden. Ein Zeitpunkt an der Schnittgrenze gehört zur neuen Einstellung.

| Feld | Änderung und Prüfung |
| --- | --- |
| `shots` | Lückenlose Liste ab Sekunde 0. Jedes `until` liegt später als das vorige. Der letzte Wert gibt die Filmlänge an. |
| `from`, `to` | Jeweils Kamera XYZ, Ziel XYZ, vertikaler Bildwinkel in Grad, optional Rollwinkel. Für eine statische Kamera zweimal dieselben Werte setzen. `focus` pro Einstellung überschreibt die automatische Schärfedistanz zum Ziel in Welteinheiten. |
| `lighting` | `sun` zeigt zur Sonne. `key` und `rim` enthalten XYZ, Hexfarbe, Reichweite und Stärke. `exposure` ändert die Belichtung in Blendenstufen. |
| `palette` | Haar, Haut, Schürze und Küken als sechsstellige Hexwerte. Stoff, Keramik, Haut und Metall behalten jeweils ihre eigenen Materialeigenschaften. |
| `acting` | `blink` und `syllables` setzen Spitzenzeiten für Lidschluss und Mundöffnung. `peek` enthält Beginn und Ende des Seitwärtslehnens. `surprise` enthält Beginn, Maximum, Ende der Haltephase und Rückkehr. Zeiten pro Kurve aufsteigend halten. |
| `hatch` | Bestimmt Schalenöffnung, Auffliegen, Lichtimpuls und Flügelschlag. Wenn der Zeitpunkt wandert, Schnitt, Mimik, Text und Geräusche passend verschieben. |
| `captions` | Pro Zeile Anfang, Ende, Text und relative Höhe ab Oberkante. Ein Stern vor einem Wort färbt es gelb. Kurze Zeilen bleiben bei kleiner Vorschau lesbar. Leere Liste für ein textfreies Bild. |
| `effects` | Pro erzeugtem Ton Anfang, Dauer, Start- und Endfrequenz in Hz sowie lineare Amplitude. Die Hüllkurve blendet den Ton schnell ein und lässt ihn ausklingen. |
| `audio` | Optionaler Dateiname relativ zum Projekt, etwa `mix.wav`. Die fertige lokale Mischung ersetzt alle synthetischen Töne. Sie beginnt bei Filmsekunde null. Bei Ausschnitten springt FFmpeg mit. |

## Eigene Szene

[scene.py](../../../formats/cinematic-shorts/demo/scene.py) enthält alle Modelle. `scene(t, edit)` baut eine neue `World`. Y zeigt nach oben, +Z zur Vorderseite der Figur. Die Kamera folgt erst im Anschluss. Das erlaubt Einzelbilder zu beliebigen Zeitpunkten.

- In `sculpt()` entstehen die Wangenkontur und Schürze aus Rotationsprofilen, Brauen und Locken aus gebogenen Röhren. Beide Eihälften verwenden dieselbe gezackte Naht. Definiere neue Netze einmalig und vergib eindeutige Namen.
- `bakery()` speichert statische Kulissen. Ersetze den Raum hier. Behalte animierte Gegenstände außerhalb des Caches. Für mehrere Orte je eine vorbereitete Kulisse nach Zeit auswählen.
- `baker()` koppelt Körper, Hände und Kopf an die Reaktionskurven. `eyes()` trennt Lidöffnung, Blick und Glanzpunkte. `hatchling()` koppelt Flügel, Schnabel, Schale und Partikel an die Zeit seit dem Schlupf. Für eine andere Geschichte sind diese Funktionen der Einstieg in die Figurenregie.
- Eigene Geometrie, neue Bewegungen und zusätzliche Schauplätze erfordern Änderungen im Python-Projekt. Die Vorlage bietet eine ausgearbeitete Küche und zwei Figuren. Sie erzeugt weder Sprache noch automatische Lippensynchronisation.

## Probe und Ausgabe

```sh
uv run --locked video.py cinematic-shorts render projects/backstube --start 2.9 --duration 1.75 --width 360 --fps 24 --silent -o projects/backstube/schlupf.mp4
```

Verwende eine gerade Breite, idealerweise ein Vielfaches von 18 für exakt 9:16. Standard sind 540 Pixel und `high`. Die Demo nutzt 30 Bilder/s. Ausschnitte runden die Bildanzahl auf ganze Frames auf. `--start` und `--at` sind gleichwertig. `--silent` entfernt die Audiospur. Für eine neue Ausgabe einen neuen Dateinamen wählen.

Kontrolliere bei 0,23 s die Blickrichtung zum Ei, bei 1,6 s den Stand auf dem Teller, bei 2,3 s den Gegenschuss, bei 3,26 s die Trennung von Schale und Gesicht, bei 3,98 s die Schnabelbewegung und bei 5,45 s die Sicht auf beide Münder. Vergleiche den tatsächlichen MP4-Export mit dem Einzelbild. Prüfe anschließend Laufzeit, Bildrate und Tonspur mit ffprobe.
