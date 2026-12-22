---
name: dread-archives
description: Entwickle und rendere eigenständige illustrierte 2D-Schauergeschichten im Hochformat mit einer Warnung, einer kurzen Legende und einem sichtbaren Schlussbeweis.
---

# Dread Archives

Nutze die [Schnittregie](references/pacing.md) und die [gemeinsame Produktionsabnahme](../production/SKILL.md).

Lies das lokale Profil und das Projektbriefing. Kläre bei einem neuen Auftrag Ort, Prämisse, Sprache, Länge, Stimme, verfügbare eigene Bilder und Abgabe gebündelt. Halte die Entscheidungen im Projekt fest. Die Demo **Die letzte Fähre** ist frei erfunden. Kennzeichne eigene Legenden als Fiktion. Prüfe bei realer Überlieferung das kulturelle Umfeld gesondert. Erfinde Figuren, Motive, Dialoge und Zeichenstil für jede Folge selbst.

## Dramaturgie am Material

[60 Beobachtungen zu 14 Posts](../../formats/dread-archives/research/references.jsonl) von einem Kanal, erhoben am 22.12.2026. Die Filme dauern 108 bis 176 Sekunden. Die Zeitmarken bezeichnen gesichtete Einzelbilder im Zwei-Sekunden-Raster beim Leitfilm und im Zehn-Sekunden-Raster beim Vergleich, ergänzt um lokale automatische Spracherkennung. Sie sind Orientierungspunkte. Die Stichprobe erlaubt keine Aussage zur Zuschauerbindung. Lokal etwa mit `python research.py --concept dread-archives find callback` suchen.

1. **Zeige die Gefahr vor ihrem Namen.** Bei [El Silbón](https://www.tiktok.com/@dreadarchives1/video/7721406290940972301) wechselt die sichtbare Entfernung zwischen 2 und 10 s. Erst bei 14 s kommt das Dossier. Formuliere eine Warnung, die ein Kind nach einmaligem Hören anwenden könnte. Gib ihr ein Geräusch, eine Farbe oder eine zählbare Größe.
2. **Lass einen Zeugen etwas übersehen.** Die Reise wird bei 18 s konkret. Bei 26 s passiert die Kamera Gegenstände des Hauses. Um 32 s kippt das Bild in die alte Erzählung. Bei 48 s erscheinen die Gegenstände als Symbole. Gib der Rückblende genau eine Aufgabe. Sie muss begründen, warum eine spätere Handlung funktioniert.
3. **Prüfe die Regel.** Um 74 s verstummt die Umgebung. Um 88 s deutet der Erzähler die Gefahr falsch. Bei 100 s sieht er durch einen Spalt, bei 116 s geht seine Rechnung nicht mehr auf. Schneide vom Gesicht auf einen konkreten Beweis. Lass das Publikum den Fehler einen Moment vor der Figur entdecken.
4. **Bezahle den frühen Hinweis.** Die Abwehr bei 130 und 136 s benutzt Vertrautes. Bei 152 s bringt der Hund etwas mit, das die vermeintliche Lösung entwertet. Um 162 und 166 s kehrt das erste Signal zurück. Der letzte Satz darf jetzt kürzer sein als der erste.
5. **Variiere die Schlussfolgerung.** [Rougarou](https://www.tiktok.com/@dreadarchives1/video/7721037451325623582) verknüpft den Verkäufer bei 30 s über das Zählen an der Tür bei 90 s mit dem erneuten Zählen bei 140 s. [Chato](https://www.tiktok.com/@dreadarchives1/video/7718757640104463630) kommt nach der Zeichnung bei 90 s mit einem Geräusch bei 110 s aus. Als Gegenbeispiel erklärt [El Duende](https://www.tiktok.com/@dreadarchives1/video/7713273206123056398) bei 120–130 s die vermeintliche Bedrohung als Hilfe. Eine Pointe darf auch die Rolle der Figur ändern.

**Transfer auf 39 Sekunden.** Die Glocke warnt ab 0 s, das Dossier folgt bei 5 s. Von 8 bis 19,5 s erklärt die Flut das Signal der Wartenden. Danach erlebt die Figur die Warnung selbst. Die Laterne erlischt bei 26,84 s. Ab 31,5 s fährt die Kamera zur Spiegelung. Die letzte Einstellung ab 34,5 s vereint beide Laternen und das zurückkehrende Boot. Halte die gespiegelte Flamme frei von Pfosten und Text.

**Probe für den Schnitt.** Variante A zeigt die Spiegelung vor dem Satz, Variante B erst mit dem Wort „Spiegelbild“. Lass je eine unabhängige Gruppe nach einmaligem Ansehen erklären, weshalb das Boot umkehrt. Vergleiche den Anteil korrekter Antworten. Halte Dauer, Lautstärke, Text und Abspann konstant.

## Produktionsablauf

Aus dem Repo mit eingerichtetem Python und FFmpeg ausführen. Für die unveränderte Demo bei `still` und `render` den Projektordner weglassen.

```sh
python video.py dread-archives new projects/faehre
python video.py dread-archives still projects/faehre -t 34 --width 540 -o projects/faehre/spiegel.png
python video.py dread-archives render projects/faehre --width 270 --fps 12 -o projects/faehre/probe.mp4
python video.py dread-archives render projects/faehre --width 720 --fps 24 -o projects/faehre/v1.mp4
```

`new` kopiert [die Vorlage](../../formats/dread-archives/demo.json) als `story.json` und schützt vorhandene Dateien dieses Namens. Für jede Ausgabe einen neuen Namen verwenden. `-t` zählt Sekunden ab Filmstart. Gerade Breiten ab 90 sind möglich, bei Vielfachen von 18 stimmt 9:16 exakt. Für die Endfassung 720 oder 1080 wählen.

- `shots` in Abspielreihenfolge anlegen. Jede Einstellung braucht `seconds` und eine `scene` oder eigene `layers`. Alle Einsätze in einer Einstellung zählen **lokal ab null**. `lines` enthält aufsteigende Paare aus Sekunde und Text. Ein leeres Textfeld blendet aus. Kurze Zeilen, ein Schlüsselwort zwischen Sternchen, höchstens zwei Zeilen mit `\n`.
- Die Bühne misst 540 × 960. `from` und `to` geben jeweils Kameramitte x, y und Zoom an. Grundwert `[270,480,1]`. Für die Parallaxe bewegen sich entfernte Ebenen schwächer. `layers` zeichnet von hinten nach vorn über die Szene. Nutze lokal erstellte PNGs mit transparenten Rändern. `rect` ist x, y, Breite, Höhe. Reserviere Überstand für Kamerafahrten.
- `lake` zeigt mit `walk: [StartX, EndX]` die Figur auf dem Steg. Gleiche Werte halten sie an. `look: 1` senkt den Blick. `out` ist die Sekunde des Erlöschens. Ohne `reflection` folgt die Spiegelung der Flamme, mit `true` bleibt sie hell. `boat` enthält StartX, EndX, Größe und Wasserlinie. `bell` spielt unter Wasser. Bei `legend` steuert `flood` den Wasseranstieg. `dossier` liest `heading`, `name` und `place`.
- `cues` enthält Sekunde, Klang und lineare Lautstärke. Wähle aus `bell`, `step`, `wake`, `gust` und `sting`. Eigenen fertigen Sprechertrack als `"voice": "stimme.wav"` neben `shots` eintragen. Der Mixer senkt dafür die übrige Spur ab. Audio und Bildpfade sind relativ zum Projekt. Der Export arbeitet offline.
- Ein völlig eigenes Motiv lässt sich mit lokalen Ebenen gestalten. Für neue Gelenke und Posen [Figuren](../../formats/dread-archives/figures.py) erweitern und eine Funktion mit Bühne, Einstellung, lokaler Zeit und Fortschritt in [SCENES](../../formats/dread-archives/scenes.py) registrieren. Die [Bühne](../../engine/story2d/__init__.py) verwaltet Kamera, Text, Korn und Vignette.

```json
{"shots":[{"seconds":4,"from":[270,480,1],"to":[250,430,1.25],
 "layers":[{"image":"wald.png","depth":0.25,"rect":[-50,-50,640,1060]},
           {"image":"fenster.png","depth":1}],
 "lines":[[0,"Das *Fenster* war offen."],[3,""]],"cues":[[2,"gust",0.6]]}]}
```

Prüfe jede Wendung ohne Ton, dann die synchronen Geräusche und gegebenenfalls die Sprachverständlichkeit. Kontrolliere beim Wechsel von Papier zu Nacht die Blickrichtung und nach dem Export je eine Marke vor und nach der Pointe. Halte Quellclips, Kommentare, Audio und Transkripte lokal. Keine kostenpflichtigen Aufrufe oder Veröffentlichungen ohne Auftrag.

## Stimme und Pausen

Die 14 englischen Filme eines Kanals haben im Median 2,49 erkannte Wörter je Sekunde. Die [Leitreferenz](https://www.tiktok.com/@dreadarchives1/video/7721406290940972301) hat 2,31 und 0,54 s Medianpause. Erst ein Pfeifen, dann ab ungefähr 2,85 s eine tiefe ruhige Stimme. Um 88 s vermittelt ein kurzer Satz Erleichterung. Beginne mit `archive`. Lasse das Warnsignal die erste Aussage ersetzen und halte an der falschen Entwarnung kurz inne. Verwende beim Wechsel in die Erinnerung denselben Erzähler, wenn die Perspektive gleich bleibt.

Prüfe `uv run --locked research.py --concept dread-archives voices` und die [Stimmenauswahl, Messgrenzen und Montage](../text-to-speech/references/casting.md). Alle Tempoangaben schließen die gesamte Laufzeit ein.
