---
name: character-drama
description: Inszeniere eigene vertikale 3D-Kurzdramen mit zwei Figuren, einer räumlichen Unstimmigkeit, einer subjektiven Detailaufnahme und einer Enthüllung. Nutze das Format character-drama mit animierten Gesichtern, Aufzug und nativer C++-Engine.
---

# Character Drama

Nutze die [Schnittregie](references/pacing.md) und die [gemeinsame Produktionsabnahme](../production/SKILL.md).

Lies das lokale Profil und das gewählte Projekt. Kläre offene Wünsche zu Idee, Geschichte oder Werbung, Sprache für Stimme und Schrift, Länge und Abgabe gebündelt. Bei Werbung gehören Ziel, vorhandenes Material und Handlungsaufforderung ins Briefing. Halte Antworten im lokalen Projekt fest. Arbeite ohne externe Dienste, solange kein entsprechender Auftrag vorliegt.

## Visueller Standard für ernste Geschichten

Verwende die erwachsene Besetzung der [Hauptvorlage](../../formats/character-drama/demo.json). Kleine mandelförmige Augen, klarer Kiefer, schmale Konturen und matte Alltagskleidung unterstützen den nüchternen Ton. Nutze das Deckenlicht als Hauptquelle und reserviere die gesättigte Warnfarbe für das eine wichtige Signal. Zeige ein kleines Zögern zuerst an den Augen. Verzögere die Drehung von Kopf und Schultern. Setze bei der Enthüllung auf die sichtbare Abweichung im Raum und einen Moment ohne Text. Die verspielte Variante bleibt ausdrücklich gewählter Komödie vorbehalten.

## Eine Folge entwickeln

1. Suche in der [Studie mit Zeitmarken](references/studie.md) eine passende Blickfolge. Nutze aus den Quellen ausschließlich die beobachtete Regie. Erfinde Figuren, Orte, Requisiten und Konflikte selbst.
2. Formuliere den Widerspruch in einem Satz. In der Demo sehen wir zwei Menschen und eine Anzeige für drei. Der Zuschauer kann selbst nachzählen. Lege fest, wer den Fehler zuerst entdeckt.
3. Zeige den Ort kurz mit beiden Figuren. Schneide auf den Hinweis, lasse einen Finger knapp davor anhalten. Kehre auf Augenhöhe zur reagierenden Figur zurück. Spiele erst den Blick, dann die Körperdrehung und zuletzt die Veränderung im Raum.
4. Gib jeder Figur eine aus der Entfernung erkennbare Silhouette und ein kleineres Erkennungszeichen. In der Demo machen Seitenscheitel und Narbe den Doppelgänger verständlich. Lass während der Enthüllung die Untertitel weg, bis der neue Sprecher erkennbar ist.
5. Lege in der [Szenenanleitung](references/szene.md) Kamera, Schauspiel, Türen, Text und Ton an. Das aktuelle Set ist ein Aufzug mit Gang. Die Figuren und der Schnitt sind separat nutzbar. Andere Schauplätze benötigen eigene Geometrie.
6. Prüfe dieselben Zeitpunkte in `draft` und `high`. Kontrolliere Augen, Blickrichtung, Fußkontakt, Türdurchdringungen, Lesbarkeit und Vordergrund vor jedem Schnitt. Prüfe den fertigen Film inklusive Ton und Dauer.

## Schnellstart im Repo-Stamm

```sh
uv run --locked research.py --concept character-drama find clue --limit 5
uv run --locked video.py character-drama new projects/aufzug
uv run --locked video.py character-drama still projects/aufzug --time 2.15 --look draft --width 360 -o projects/aufzug/probe.png
uv run --locked video.py character-drama still projects/aufzug --time 2.15 --width 720 -o projects/aufzug/detail.png
uv run --locked video.py character-drama render projects/aufzug --width 720 -o projects/aufzug/folge.mp4
```

Ohne Projekt nutzen `still` und `render` die [eingebaute Szene](../../formats/character-drama/demo.json). Bei einer bestehenden lokalen Forschungsdatenbank einmal `uv run --locked research.py init` ausführen, um neue Quellen einzulesen. Rohmedien und Sprachaufnahmen bleiben lokal.

## Stimme und Pausen

Bei 27 deutschsprachigen Clips beträgt der Median 2,38 erkannte Wörter je Sekunde. Der [Busdialog](https://www.tiktok.com/@obst.telenovela/video/7712062632777305383) liegt bei 2,07 und 0,61 s Medianpause. Zwei sehr nahe, leise Stimmen, dann ab etwa vier Sekunden eine feste Anweisung. Die [Bettszene](https://www.tiktok.com/@eine.etage.tiefer4/video/7717712068106898710) beginnt mit einer leisen direkten Warnung und wechselt um 38 s zum Telefongespräch. Für den Aufzug starte mit `witness` für Lio und `warning` für Juna. Der Gast bekommt dieselbe Stimme wie Lio, diesmal langsam und ohne hörbare Hast. Zwischen 4,55 und 6,4 s gehört der Ton der Tür. Bei einer [Rettung](https://www.tiktok.com/@qur_an477/video/7721494362252709159) passen stattdessen `reply` und `rush` in kurzen Wechseln. Für eine [Radioansage](https://www.tiktok.com/@generalmaulwurf/video/7721498345570684199) nach zwei Gesprächsrollen nutze `authority`.

Prüfe `uv run --locked research.py --concept character-drama voices` und die [Stimmenauswahl, Messgrenzen und Montage](../text-to-speech/references/casting.md). Alle Tempoangaben schließen die gesamte Laufzeit ein.
