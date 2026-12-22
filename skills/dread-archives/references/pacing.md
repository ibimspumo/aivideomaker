# Pacing einer illustrierten Schauergeschichte

## Beim Ende anfangen

Schreibe zuerst den letzten sichtbaren Beweis. Beispiel aus der [39-Sekunden-Geschichte](../../../formats/dread-archives/demo.json). Die reale Flamme ist aus, ihre Spiegelung brennt weiter. Das versteht man nur, wenn beide Flammen vorher einmal gemeinsam im Bild geleuchtet haben. Arbeite rückwärts. Welcher harmlose Moment zeigt beide? Welche Warnung erklärt die Gefahr? Welche frühere Erfahrung macht die falsche Sicherheit plausibel?

Beschreibe zu jeder Einstellung drei Dinge. Was weiß der Zeuge, was sieht der Zuschauer zusätzlich, und welches Geräusch klingt beim zweiten Auftreten anders? Streiche Erklärungen, die nur das Bild vorlesen. Die Ortsangabe darf spät kommen, solange die erste Warnung ohne Vorwissen verständlich ist.

## Der Schnitt der Demo

| Zeit | Aufgabe | Bild und Ton |
|---|---|---|
| 0–5 s | Regel in zwei Satzhälften | Unterwasserglocke, dann Laterne. Die erste Einstellung hält 2,5 s. |
| 5–8 s | Gefahr benennen | Dossier als kurze Zäsur. Name und Ort bleiben stabil. |
| 8–19,5 s | Bedeutung des Lichts erklären | Papierfarbene Rückblende, steigendes Wasser und Rückkehr zur Glocke. Im längsten Bild verändert sich der Wasserstand. |
| 19,5–25,5 s | Einen Zeugen in die Regel stellen | Sechs Schritte und ein zweiter Glockenton. Der letzte Schritt darf ausklingen. |
| 25,5–28,5 s | Regel erfüllen | Windstoß bei 26,55 s. Die Flamme erlischt 0,29 s danach. Die Bestätigung folgt erst danach. |
| 28,5–31,5 s | Falsche Entwarnung | Die Fähre treibt vorbei. Die letzte Textzeile verschwindet vor dem Kameraschwenk. |
| 31,5–34,5 s | Den Widerspruch zeigen | Langsame Fahrt zur Wasserlinie. Die Spiegelung ist zu sehen, bevor die Stimme den Fehler erklärt. |
| 34,5–39 s | Konsequenz | Boot und dritter Glockenton. Nach dem letzten Text bleiben 0,85 s frei. |

## Eine längere Geschichte entwickeln

Die [untersuchten Posts](../../../formats/dread-archives/research/references.jsonl) dauern deutlich länger. Für einen eigenen 120-Sekunden-Entwurf plane 0–10 s für die Warnung und einen irritierenden Beleg, 10–20 s für Titel und Ort, 20–42 s für eine Zeugenaussage und markante Requisiten, 42–65 s für die Herkunft der Regel, 65–85 s für den ersten Test, 85–102 s für eine falsche Schlussfolgerung, 102–115 s für den Gegenbeweis und 115–120 s für einen letzten Blick auf das Anfangsmotiv. Dies ist ein Arbeitsplan. Prüfe, wie lange der Sprecher tatsächlich braucht.

Neue Beispielidee „Der letzte Anschluss“. Am verlassenen Bahnhof warnt die Durchsage vor einem Zug auf Gleis null. Der Zeuge zählt nur zwei Gleise. Eine alte Karte zeigt den zugeschütteten Bahnsteig. Die Stimme warnt erneut, doch die Schienen bleiben leer. Die Kamera sinkt zum Glasdach. In dessen Spiegelung fahren die Wagen direkt über den Wartenden ein. Baue dafür eigene Ebenen von Himmel, Dachträgern, Bahnsteig, Figur und spiegelndem Glas. Halte die Aufschrift für Gleis null schon auf der Karte sichtbar.

## Sprechspur und Animation

1. Sprich die Warnung ruhig in einem Atemzug. In der Rückblende darf der Erzähler zusammenfassen. Im letzten Drittel erzähle konkrete Sinneseindrücke aus Sicht des Zeugen. Entferne den letzten Satz probeweise und prüfe, ob das Bild allein den Schluss trägt.
2. Teile den Take an Sinnpausen in Einstellungen. Setze lokale `lines` und `cues` ab jeder Einstellung neu. Nutze eine leere Zeile, wo das Bild allein stehen soll. Lege die durchgehende lokale Stimme in `voice` ab. Halte vor dem letzten Warnsignal ein freies Fenster. Bei einer echten Überlieferung prüfe Namen und Ort und trenne hinzugedichtete Ereignisse von belegter Geschichte.
3. Bewege je Einstellung vorzugsweise nur eine Hauptsache. Wenn sich die Kamera auf ein Indiz zubewegt, verlangsame die Umgebung. Ein wiederholter Hintergrund muss beim zweiten Auftreten genau ein entscheidendes Detail ändern. Kontrolliere, dass an den Rändern bewegter Bildebenen keine Lücken entstehen.
4. Prüfe mit `uv run --locked tools/pacing.py projects/faehre` die Gesamtdauer und die absoluten Zeitpunkte. Sichte die Warnung einmal mit geschlossenen Augen und den Gegenbeweis einmal ohne Ton. Das Geräusch muss beim Wiederhören zuzuordnen sein. Siehe [Abnahme](../../production/SKILL.md).
