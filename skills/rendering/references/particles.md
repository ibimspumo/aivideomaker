# Partikel in Weltkoordinaten

[particles.py](../../../engine/particles.py) liefert Posen zu einem beliebigen Zeitpunkt in Sekunden. Ein Emitter speichert die Startbedingungen. Das Format entscheidet, ob ein Partikel als Lichtspur, Blatt oder Wassertropfen gezeichnet wird. Das System benötigt keine externe Bibliothek.

```python
from engine.particles import Emitter

embers = Emitter(
    "spark", origin=(0, 1, 0), extent=(0.1, 0, 0.1), wind=(-0.4, 0.25), rate=70, seed=5, start=1.2, stop=1.6
)


def draw(n, frame, fps):
    for p in embers.sample(frame / fps):
        if p.tail != p.position:
            n.line(p.position, p.tail, p.size, "ffad57", "glow")
```

- `origin` ist der Mittelpunkt des Quellvolumens, `extent` sind seine halben Abmessungen. Y zeigt nach oben. Wind beschreibt die horizontale Zielgeschwindigkeit entlang X und Z. Der Luftwiderstand nähert die Geschwindigkeit diesem Wert an.
- `rate` zählt Geburten pro Sekunde. Eine feste Nummer je Geburt bestimmt mit `seed` ihre Zufallswerte. Dieselbe Zeit liefert beim Zurückspulen und bei Zwischenbildern dieselbe Pose. Ohne `start` läuft der Emitter schon vor dem ersten Bild. `stop` schließt das Geburtsintervall, vorhandene Partikel bewegen sich weiter.
- `rain` und `spark` liefern Position und Spur bis zur vorherigen Position im Abstand `shutter` in Sekunden. `leaf` und `dust` liefern zusätzlich einen Rotationswinkel je Achse in Grad. Die Größen und Beschleunigungen der Vorgaben sind auf Figuren von etwa fünf Welteinheiten Höhe abgestimmt.
- Am horizontalen Boden `ground` endet die Flugbahn. Für Regen akzeptiert `sample(seconds, water, covered)` zwei optionale Funktionen. `water(x,z)` liefert null auf trockener Fläche und im Wasser den Abstand zum nächsten Ufer. Nur dort bilden sich `splash` und `ring`. `covered(x,z)` blendet ganze Flugbahnen mit geschütztem Auftreffpunkt aus. Das ist eine horizontale Maske für ein Dach oder einen Schirm. Es gibt keine allgemeine Kollision mit beliebigen Objekten.

Die [Regenszene](../../../formats/roblox-in-this-town/showcase/scenes.py) enthält eine vollständige Anbindung. Die Pfützen verwenden dieselben Polygone für Geometrie und Randabstand. In einer Projektkopie kann der Shot in `edit.json` statt `rain` auch `dust`, `leaves`, `sparks` oder `clear` heißen. Der Aufruf erfolgt mit `--scenes`. Die Kamera und die Figuren bleiben dabei gleich. Die Regiemarken dieser Szene werden auch bei 60-fps-Ausgabe immer durch 30 geteilt.
