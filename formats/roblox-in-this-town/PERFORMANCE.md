# Figuren inszenieren

Für eine neue Folge legt `uv run --locked town.py new projects/folge` eine lokale Kopie der [spielbaren Vorlage](performance.json) an. Bearbeite deren `edit.json`. Es ist kein zusätzliches Python nötig. `uv run --locked town.py catalog` zeigt alle verfügbaren Rollen, Gesichtsausdrücke, Aktionen, Sets, Einstellungen und Renderstufen.

## Ein kurzer Auftritt

```json
{
  "performances": {
    "ankunft": {
      "set": "street",
      "actors": [{
        "model": "gran", "at": [0, 0.02, -5],
        "actions": [["walk", 30, 3], ["brake", 14, 2], ["wave", 36]],
        "face": [[0, "smile"], [32, "gasp"], [47, "grin"]],
        "look": [[0, 0, 0, 0], [30, 0, -30, 4], [46, 0, 0, 0]],
        "blink": [[44, 46]], "speak": [[52, 65], [68, 77]]
      }],
      "camera": [[0, 0, 3, 7, 0, 2.8, -5, 42], [79, 0, 3, 11, 0, 2.8, 0, 42]]
    }
  },
  "shots": [["ankunft", 0, 80]],
  "sound": {"effects": [[31, "record-scratch", -10, 40]]}
}
```

Ändere nur `model` von `gran` zu `mayor` oder zu einer Zahl von 0 bis 19. Dieselben Posen, Kameramarken und Gesichtsspuren spielen mit der neuen Figur. Mehrere Einträge in `actors` ergeben eine gemeinsame Szene. Für eine Wiederholung hänge etwa `["ankunft", 30, 48]` an `shots` an. Das greift auf genau dieselben Quellposen zu. Untertitel und Geräusche zählen im fertigen Schnitt weiter.

## Was wird wiederverwendet?

| Baustein | Steuerung |
| --- | --- |
| [Körper](engine/cast.py) | Das eigene sechsteilige Blockmodell teilt Gelenke für Hals, Schultern und Hüften. Rumpf, Kopf, Kleidung und Haare werden aus der gewählten Rolle aufgebaut. `hero`, `gran`, `mayor` und die 20 Bewohner teilen den Bewegungsablauf. |
| Ort | `set` ist `street`, `plaza`, `room`, `night` oder `stage`. `at` gibt X, Y, Z am Boden an. Y zeigt nach oben. `yaw` dreht die Figur und ihre Laufrichtung von +Z aus in Grad. `scale` skaliert den Körper. |
| [Aktionen](engine/performance.py) | `[Name, Dauer]` mit `idle`, `nod`, `point`, `wave`, `shrug`, `recoil` oder `cheer`. Die Aktionen folgen direkt aufeinander. Danach findet die Figur in die Ruhepose zurück. |
| Fortbewegung | `["walk", 30, 3]`, `["run", 30, 12]`, `["brake", 12, 2]`. Dritter Wert ist die Strecke, optional mit Standardtempo. Die Phase folgt dem zurückgelegten Weg. Bremsen endet mit Geschwindigkeit null. Setze eine Bremsung vor den Stillstand. |
| Sprung | `["jump", 30, 2, 1.5]` für Dauer, Vorwärtsstrecke und Sprunghöhe. Absprung bei 15 Prozent, Landung bei 83 Prozent. Die Höhe skaliert mit der Figur. Für Sprung auf der Stelle Strecke 0 setzen. |
| Blick | `look` enthält `[Marke, Nicken, Drehung, Neigung]` in lokalen Grad. Die Kopfhaltung wird zwischen den Marken weich interpoliert und zur Bewegung addiert. Positive erste Winkel schauen nach unten, positive zweite nach +X. |
| [Mimik](engine/art.py) | `face` wechselt ab einer Marke. `blink` und `speak` verwenden Intervalle mit exklusivem Ende. Ohne definierte Blinzelspur blinzeln Menschen automatisch. `speak` wechselt stilisierte Mundformen im vorgegebenen Sprachfenster. Die Spur erkennt keine Phoneme. |
| Kevin | `model: "kevin"` nutzt das Katzenmodell. Kombiniere `look`, `blink`, `face` mit `happy`, `stun`, `locked`, `wink` oder `closed` und `paw` mit Intervallen zum Winken. Das Tier hat einen eigenen Bewegungsumfang. |
| Kamera | `[Marke, AugeX, AugeY, AugeZ, ZielX, ZielY, ZielZ, Sichtfeld]`. Eine Marke hält die Einstellung fest, mehrere Marken erzeugen eine Kamerafahrt. |
| Ton | [Mischung](../../skills/sound-design/references/mix.md) mit Stimme, Geräuschen, Musik und wiederverwendbaren Sound-IDs. |

Für Sonderfälle kann `scenes.py` direkt `perform(world.root, config, f)` aus `performance` aufrufen. Bei Menschen gibt die Funktion die Anker `root`, `torso`, `head`, `hand` und `legs` zurück. Befestige Schirme, Hüte oder Mikrofone daran. Das [Schirmbeispiel](showcase/scenes.py) zeigt die Handposition. Nach einem größeren Kostümwechsel Kollisionen am Boden und mit Requisiten prüfen. Das Rig verwendet starre Segmente und hat keine automatische Hinderniserkennung.
