---
name: roblox-progression
description: Erstelle vertikale Fantasy- und Levelgeschichten im Blockstil. Eine messbare Fähigkeit, eine schwache Ausgangsfigur und ein Gegenstand mit versteckter Wirkung treiben die Handlung an.
---

# Macht und Verwandlung

Nutze die [Schnittregie](references/pacing.md) und die [gemeinsame Produktionsabnahme](../production/SKILL.md).

Lies das lokale Briefing. Kläre offene Punkte gemeinsam mit dem Fragentool. Welche Kraft, welche Figur, freie Geschichte oder Auftrag, welche Sprache für Stimme und Schrift, eigenständiger Schluss oder Serie? Kläre bei Werbung Material, Ziel und CTA. Nimm die [achtsekündige Demo](../../formats/roblox-progression/edit.json) als Technikprobe. Stimme, Länge und eigene Geschichte folgen dem Briefing.

## Regie

1. Schreibe die Wachstumsregel als Ursache und Folge auf. Wähle eine Einheit, eine Obergrenze oder einen Preis und einen sichtbaren Gegenstand. Prüfe jede Veränderung gegen diese Regel.
2. Eröffne mit der Wirkung einer hohen Stufe im Bild. Zeige die niedrige Stufe der Hauptfigur aus demselben Winkel. Halte Messwert oben und Wortspur unten getrennt. Auch ohne Stimme sollten Zuschauer Erfolg und Fehlschlag unterscheiden können.
3. Inszeniere den ersten Gewinn ausführlich. Zeige Kontakt, Veränderung am Gegenstand, Zahl und Reaktion in dieser Reihenfolge. Eine kurze Pause vor der ersten Änderung hilft beim Erkennen. Verknappe die Wiederholungen und ändere pro Schritt etwa Größe, Farbe oder Material. Erhöhe die Schwierigkeit sichtbar.
4. Eine neue Figur kann die Bedeutung des Objekts ändern. Zeige das gemeinsame Erkennungszeichen bereits vor der Wendung. Für einen Einteiler kann die anfängliche Schwäche genau das richtige Werkzeug sein. Bei einer Serie zuerst die Wachstumsfrage beantworten, dann ein neues Rätsel öffnen.
5. Leite den Ton aus dem Bild ab. Ein kurzes Stoppsignal für die Niete, dasselbe steigende Motiv für jeden Gewinn, ein tiefer Akzent beim Perspektivwechsel. Prüfe [Effekte](../sound-design/SKILL.md) und bei gewünschter Erzählung [Stimme](../text-to-speech/SKILL.md). Die Demo enthält Effekte und Text, keine Sprachspur.

## Bauen und prüfen

```sh
uv run --locked research.py --concept roblox-progression find hook
uv run --locked video.py roblox-progression catalog
uv run --locked video.py roblox-progression new projects/relic
uv run --locked video.py roblox-progression sheet projects/relic --look draft --width 270 -o projects/relic/test.jpg
uv run --locked video.py roblox-progression render projects/relic --fetch --width 1080 --fps 60 -o projects/relic/v1.mp4
```

Bearbeite die lokale `edit.json`. Alle Angaben verwenden 30 Marken je Sekunde, das Ende ist exklusiv. [Szenen](../../formats/roblox-progression/scenes.py) liefern `benchmark` und `zero` mit je 46 Marken, `absorb` mit 84 und `awakening` mit 64. Prüfe in der Demo die Kontakte bei 112, 132, 152 und die Augen bei 190 mit `still --start`. Grundregel, Werte, Modell und Posen stehen in `exhibit`, Geometrie in `jewel`, Kulisse in `ruins`. Aktualisiere Text, Effekte und Figur gemeinsam. Für Änderungen an der vertrauten lokalen Kopie von `scenes.py` zusätzlich `--scenes` übergeben. Sonst lädt das Format seine eingebauten Szenen. `--silent` ermöglicht die reine Bildprobe. Vergleiche [Licht und Material](../rendering/SKILL.md) an denselben Marken.

## Belege und Experimente

Die [vier Referenzen](../../formats/roblox-progression/research/stories.jsonl) enthalten Zeitmarken aus Bildstichproben und automatischen Transkripten vom 22.12.2026. Überprüfe Details am Original. Aufrufe über Plattformen und Kanäle hinweg erklären keine Ursache.

- [doxjafr](https://www.tiktok.com/@doxjafr/video/7721142656251727137) führt ab 0 s die Skala ein. Ab 35,2 s verändern sich Objekt und Messwert. Ab 67,7 s erkennt der Gegner das Objekt.
- [Peter](https://www.youtube.com/watch?v=xMR-fcRMH7o) nutzt bei 5,5 s eine sichtbare Belohnung und nach 99,1 s die knappe Zeit für eine soziale Entscheidung.
- [In This World](https://www.youtube.com/watch?v=pkEjNxp1k4Y) setzt bei 6,3 s einen extremen Kontrast und kehrt um 42 s die Bedeutung von null um.
- [Floptoon](https://www.youtube.com/watch?v=yxGtZe2GwHU) zeigt bei 66,9 s eine körperliche Veränderung ohne Zähler und schließt ab 135,6 s den Kreis.

Teste bei identischem Ton und identischer Laufzeit einmal die hohe Stufe zuerst und einmal die niedrige. Lasse vor dem ersten Gewinn die Wachstumsregel vermuten und nachher erklären. Protokolliere Verwechslungen und, falls verfügbar, den Zuschauerverlauf bis zur ersten Veränderung.

## Stimme und Pausen

In der [Waffenreferenz](https://www.tiktok.com/@doxjafr/video/7721142656251727137) liegen etwa 3,21 englische Wörter je Sekunde und 0,29 s Medianpause vor. Die helle, schnelle Stimme isoliert den Multiplikator in den ersten acht Sekunden. Um 68 s folgt auf die volle Kraftanstrengung eine auffällig knappe Antwort. Nutze `progression`, halte den entscheidenden Wert frei und setze für den Gegner bei Bedarf `challenger` ein. Die vier englischen Beispiele ergeben als Median 3,39 Wörter je Sekunde.

Prüfe `uv run --locked research.py --concept roblox-progression voices` und die [Stimmenauswahl, Messgrenzen und Montage](../text-to-speech/references/casting.md). Alle Tempoangaben schließen die gesamte Laufzeit ein.
