---
name: roblox-rules
description: Erstelle erzählte 3D-Gruselgeschichten im Blockstil mit einer verbindlichen Regel, einem Verfolger, einem sichtbaren Hinweis und einer schwierigen Entscheidung.
---

# Regeln und Entscheidungen

Nutze die [Schnittregie](references/pacing.md) und die [gemeinsame Produktionsabnahme](../production/SKILL.md).

Lies das lokale Briefing. Frage fehlende Entscheidungen gesammelt über das Fragentool ab. Welche Regel, welches Risiko, welche Zielgruppe und Gruselstärke, welche Sprache für Stimme und Text, abgeschlossenes Rätsel oder Wahl am Ende? Bei Werbung Ziel, Material und CTA ergänzen. Die [neunsekündige Demo](../../formats/roblox-rules/edit.json) zeigt die Mechanik. Plane längere Erzählungen nach dem Briefing.

## Regie

1. Definiere vor dem Schreiben den Auslöser, wen er betrifft, die Konsequenz und die Ausnahme. Lege fest, wann sie gelten. Eine Figur darf die Regel falsch verstehen. Zeige die tatsächliche Regel durchgängig korrekt.
2. Stelle Verfolger und Figur im selben Hochformat vor. Nutze Größenkontrast, unterschiedliche Silhouetten und eine ruhige Kamera beim ersten Signal. Führe die Bedingungen einzeln auf einer Tafel oder Uhr ein. Position, Symbol und Bewegung müssen den Zustand auch bei schwacher Farbwahrnehmung vermitteln.
3. Mache die Regel an einem kleinen Vorfall nachvollziehbar. Wechsle bei längeren Folgen zwischen Gegenwart, komprimierten Beispielen und persönlichem Rückschlag. Markiere Rückblicke mit Licht und wiederkehrenden Requisiten. Ein identischer Bildausschnitt vor und nach einem Ereignis kann den Verlust verdeutlichen.
4. Verstecke früh ein brauchbares Detail. Wiederhole es einmal als Nahaufnahme. Zeige später, wie daraus ein Ausweg entsteht. Baue einen Preis oder eine Frist ein. Bei offenem Ende müssen beide Optionen einen konkreten Vorteil und ein erkennbares Risiko haben. Bei abgeschlossenem Ende lasse den ersten Vorfall in neuem Licht erscheinen.
5. Nutze [Erzählung](../text-to-speech/SKILL.md) aus Sicht der betroffenen Figur, kurze Worteinblendungen und [Tonakzente](../sound-design/SKILL.md). Stoppe die Schritte am Signal, lasse eine kurze Lücke, führe das Signal vor der Gegenmaßnahme wieder ein. Die Demo nutzt nur Text und Effekte. Prüfe die Verständlichkeit stumm und die Verteilung von Stimme und Effekten getrennt.

## Umsetzung

```sh
uv run --locked research.py --concept roblox-rules find proof
uv run --locked video.py roblox-rules catalog
uv run --locked video.py roblox-rules new projects/signal
uv run --locked video.py roblox-rules sheet projects/signal --look draft --width 270 -o projects/signal/test.jpg
uv run --locked video.py roblox-rules render projects/signal --fetch --width 1080 --fps 60 -o projects/signal/v1.mp4
```

Die lokale `edit.json` verwendet 30 Marken pro Sekunde, Ende exklusiv. [Szenen](../../formats/roblox-rules/scenes.py) liefern `pursuit` für die Verfolgung, `law` für den Wortlaut, `countdown` für die Annäherung, `flare` für das zweite Signal und `choice` für die Entscheidung. Prüfe mit `still --start` die Demo bei 21/22, 89/90 und 181/182. Tafel und Bildtext bei Sprachwechsel zusammen ändern. Die Umgebung steckt in `square`, der Wächter in `keeper`, die Zeitsteuerung in `chase`. Verwende für selbst bearbeitete, vertraute lokale `scenes.py` zusätzlich `--scenes`. Ohne diese Option kommen die Szenen aus dem Formatordner. Die Bildprobe gelingt mit `--silent`, der Vergleich mit [high](../rendering/SKILL.md) an denselben Marken.

## Belege und Experimente

[Vier Referenzen](../../formats/roblox-rules/research/stories.jsonl) mit Bildstichproben und automatischen Transkripten vom 22.12.2026. Die Zeiten sind Näherungen. Aufrufe belegen keine Wirkung eines bestimmten Schnitts.

- [fast.wie.bei.uns](https://www.tiktok.com/@fast.wie.bei.uns/video/7714721177331125543) zeigt ab 8,2 s die Tafel, ab 23,5 s Beispiele und um 36,2 s das Auge. Ab 88,3 s entsteht eine Strategie. Die Glocke bei 110,5 s verkürzt die Frist. Erst nach 125,6 s kommt eine Alternative hinzu.
- [In This World](https://www.youtube.com/watch?v=fwVwl72nr5o) lässt ab 12,1 s kleine Dinge die Regel auslösen. Ab 50,1 s trifft sie den Gegner.
- [Gedächtnisverlust](https://www.youtube.com/watch?v=aYpyehHXw4s) koppelt die Bedingung ab 8,8 s an einen Prozentwert. Ein Hinweis nach 55,9 s verschiebt die Verantwortung.
- [Peter](https://www.youtube.com/watch?v=4fXJb9VWk38) bietet einen Gegenentwurf. Die Rückblende ab 2,7 s wird ab 86,6 s durch eine Erklärung aufgelöst.

Teste zuerst Tafel gegen unmittelbare Demonstration. Halte Wortlaut, Figuren und Dauer gleich. Prüfe nach dem zweiten Beispiel, wer vom Verbot betroffen ist und ob sich die letzte Entscheidung logisch ergibt. Bei verfügbaren Daten vergleiche Zuschauerverlauf und begründete Antworten getrennt.

## Stimme und Pausen

Die [deutsche Referenz](https://www.tiktok.com/@fast.wie.bei.uns/video/7714721177331125543) verbindet ruhige Betonung mit dichtem Text. Gemessen wurden 3,54 Wörter je Sekunde und 0,26 s Medianpause. Nach der langen ersten Bedingung kommen kurze Nachsätze. Um 108 s bleibt das Musikbett unter dem Wechsel zur eigenen Handlung bestehen. Teste `rules` mit einem langen Regelsatz und zwei getrennten Antworten. Halte den ersten deutlichen Schritt und den Lichtklick frei. Nur eine der vier Quellen ist deutsch.

Prüfe `uv run --locked research.py --concept roblox-rules voices` und die [Stimmenauswahl, Messgrenzen und Montage](../text-to-speech/references/casting.md). Alle Tempoangaben schließen die gesamte Laufzeit ein.
