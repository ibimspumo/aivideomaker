---
name: production
description: Plane und prüfe vertikale Videos von der ersten Einstellung bis zum fertigen Export. Nutze die Zeitmarken des gewählten Formats für Bild, Stimme, Musik, Untertitel und Abnahme.
---

# Produktion und Abnahme

## Auftrag und Schnitt

1. Lies das lokale Profil und das vorhandene Projekt. `uv run --locked video.py list` zeigt Formate und Skills. Lade den passenden Skill und seine Schnittregie. Frage nur fehlende Entscheidungen gebündelt über das Fragentool ab. Halte Stil, Zielgruppe, Abgabe, Länge, Sprache, Ton und bei Werbung Produkt, Material und Handlungsaufforderung in `projects/<name>/` fest. Bei einem reinen Entwurfsauftrag endet die Arbeit beim vereinbarten Entwurf.
2. Prüfe [lokale Quellen mit Zeitmarken](../video-research/SKILL.md). Formuliere den Einstieg und seine Auflösung je in einem Satz. Was sieht oder hört man zuerst? Welches spätere Ereignis gibt genau diesem Detail einen Sinn? Entwickle eigene Figuren, Dialoge und Melodien. Trenne Beobachtungen aus Referenzen von eigenen Annahmen über die Wirkung.
3. Nutze ein bestehendes Projekt weiter oder lege mit `uv run --locked video.py <format> new projects/<name>` eine lokale Vorlage an. Plane für jede Einstellung eine sichtbare Veränderung und die Zeit, die zum Verstehen bleibt. Streiche doppelte Erklärungen. Spiele den Einstieg ohne Vorgeschichte ab. Wenn die erste Frage erst nach einer Einleitung entsteht, probiere einen Schnitt direkt zum Auslöser.
4. Lege eine Sprechprobe oder die Melodie auf die Zeitachse. Passe Einstellungen an tatsächliche Atempausen, Blicke, Akzente und Kontakte an. Setze Untertitel so spät, dass sie die Enthüllung nicht vorwegnehmen. Verwende [Tonregie](../sound-design/SKILL.md) passend zum Format. Kostenpflichtige Generierung, Upload und Veröffentlichung erfordern einen passenden Auftrag.

## Eine Zeitachse je Projekt

| Format | Zeitbasis im Projekt |
| --- | --- |
| Drei Blockformate | `edit.json` zählt 30 Marken je Sekunde, auch bei 60 fps. Bei `[Szene, von, bis]` ist das Ende exklusiv. Ein Ereignis liegt im Film bei Schnittbeginn + Quellmarke − von. Untertitel und Effekte zählen ab Filmbeginn. |
| Character Drama | `edit.json` verwendet absolute Sekunden für `until` und `cues`. `caption` gilt ab Schnittbeginn. Jede lokale Zeile in `lines` ersetzt den Text ab ihrem Einsatz. Eine leere Zeile blendet ihn aus. |
| Cinematic Shorts | `edit.json` verwendet absolute Sekunden für `until`, `captions` und `effects`. Eine eingetragene Audiodatei übernimmt den Ton. |
| Dread Archives | `story.json` enthält die Dauer jeder Einstellung in `seconds`. `lines` und `cues` zählen Sekunden ab ihrem jeweiligen Schnitt. |
| Marble Music | `score.json` zählt Beats ab Abschnittsbeginn. Ein Beat dauert 60 / BPM Sekunden. Jede Akkordzeile dauert einen halben Takt. |

Führe vor der ersten Bildprobe und nach Schnittänderungen `uv run --locked tools/pacing.py projects/<name>` aus. Bei mehreren Schnittdateien gib die konkrete Datei an. Der [Zeitbericht](../../tools/pacing.py) liest nur die Daten und gibt absolute Sekunden aus. Prüfe `cuts`, `captions`, `sounds` und `notes` gegen das Briefing. Die mittlere Einstellungslänge `median_seconds` beschreibt diesen Schnitt. Sie ist kein Zielwert.

`review` markiert Texte unter 0,35 s oder über 20 Zeichen pro Sekunde, Kugelsprünge unter 0,18 s und Übergänge zwischen Bahnen unter 0,65 s. Prüfe diese Stellen in Originalgeschwindigkeit. Kürze schwer lesbare Zeilen oder vergrößere ihr Zeitfenster. Vergleiche bei Musik die sichtbare Landung mit dem hörbaren Einsatz. Importierte Tonspuren müssen separat abgehört werden.

## Bild, Ton und Abgabe

1. Nutze die Befehle des Formats für Einzelbilder und einen kurzen Probeschnitt. Prüfe vor, auf und nach dem wichtigsten Kontakt die Blickrichtung, Silhouette, Bodenkontakt, Verdeckung und Lage der Requisite. Vergleiche bei 3D dieselben Marken in `draft` und `high`, soweit unterstützt. Bei 2D achte besonders auf Ebenenränder während der Kamerafahrt.
2. Spiele den Schnitt stumm in Handygröße ab. Sind Ausgangslage, Veränderung und Ergebnis erkennbar? Liegen Text und wichtige Details frei von Bedienflächen am rechten und unteren Rand? Höre anschließend den Ton allein. Prüfe Sprachverständlichkeit, Pausen, Pegelsprünge, abgeschnittene Silben und das Verklingen des letzten Tons. Prüfe gemeinsam, ob der Akzent die sichtbare Bewegung trifft. Korrigiere zuerst die Ursache im Projekt.
3. Rendere die vereinbarte Fassung mit neuem Dateinamen. Behalte freigegebene Versionen. Prüfe den vollständigen Film mit `uv run --locked tools/pacing.py projects/<name> --check output/<name>-v2.mp4`. Der Vergleich mit der Gesamtdauer ist für Ausschnitte ungeeignet. Kontrolliere `export.issues`, Auflösung, Bildrate, Bildzahl und Tonspur. Eine fehlende Spur erscheint als `audio: null` und passt nur zu einer bewusst stummen Fassung.
4. Spiele die exportierte Datei einmal komplett mit Ton ab. Überprüfe den Einstieg, alle markierten Stellen, das letzte Bild und bei Schleifen den Übergang zum ersten Bild. Wiederhole die Prüfung nach jeder Korrektur. Verlinke die fertige Datei und nenne Dauer, Bildformat, Ton sowie ungeprüfte oder abweichende Punkte. Rohmaterial, Sprachdateien und Projektdaten bleiben lokal.
