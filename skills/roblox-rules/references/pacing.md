# Pacing für Regeln, Jagd und Entscheidung

Die [Vorlage](../../../formats/roblox-rules/edit.json) zeigt in neun Sekunden eine Verfolgung, eine Regel und ein zweites Signal. Schreibe die ganze Folge aus der Sicht einer betroffenen Figur. Lege vor der ersten Dialogzeile fest, wer die Regel auslöst, woran die Umgebung den Zustand erkennt und wann er endet. Die [Quellen](../../../formats/roblox-rules/research/stories.jsonl) zeigen, wie andere Geschichten Beispiele, Zeitdruck und Alternativen verteilen.

## Beispiel einer 54-Sekunden-Folge

„Solange er Rot sieht, kann er sich nicht bewegen. Ich schon.“ Diese Variante ändert die Regel der Demo. Ändere Tafel, Bewegungslogik und Text zusammen. Die rote Rückleuchte ist schon am Fahrrad im ersten Bild. Erst viel später wird ihre Funktion klar.

| Zeit | Ursache und Bild | Schnitt und Ton |
|---|---|---|
| 0–2 s | Eine große Hand schwebt direkt hinter der Schulter. Rot. Sie hält an. | Eröffne mitten im Schritt. Schneide den Schrittton am Lichtwechsel ab. |
| 2–6 s | Schulterblick auf das Brett. Nur der erste Regelsatz wird lesbar. | Blickbewegung führen lassen. Gib dem ersten Satz ein ruhiges Lesefenster. |
| 6–12 s | Ein Ball rollt weiter, der Wächter steht. Ein Kind geht an ihm vorbei. | Gleiche Totale, um die Ausnahme ohne Zusatztext zu beweisen. |
| 12–18 s | Grün. Die Hand schlägt in einen leeren Karton. | Ein harmloses Ersatzobjekt zeigt die Konsequenz. Gleicher Schrittton wie am Anfang. |
| 18–25 s | Ein Zaun zwingt die Hauptfigur zurück. Die Ampel ist von hier aus verdeckt. | In der Aufsicht beide Wege zeigen. Der Zuschauer soll den Fehler selbst sehen können. |
| 25–32 s | Drei Schritte Abstand. Zwei. Ein Schuh bleibt am Fahrrad hängen. | Abstände durch eine feste Markierung am Boden zeigen. Kurze Einsätze zwischen den Schritten. |
| 32–39 s | Die Figur greift nach dem Rücklicht. Der Zuschauer kennt das Objekt. | Für den Griff wird die Kamera langsamer. Den Klick ohne Musik spielen. |
| 39–46 s | Rot direkt vor dem Gesicht. Der Wächter erstarrt. Die Batterie blinkt. | Halte den Zustand kurz im selben Bild, dann Detail auf die Warnung. |
| 46–54 s | Die Figur wirft die Lampe in den roten Briefkasten. Der Wächter dreht sich dorthin. | Für einen Einteiler das Entkommen zeigen. Für eine Wahlfolge vor dem Wurf stoppen und beide realen Möglichkeiten nennen. |

## Aus den Bausteinen schneiden

- Die [Szenenbibliothek](../../../formats/roblox-rules/scenes.py) enthält `square`, `keeper`, `law` und `chase`. Verwende für die neue Regel getrennte Uhren für Held und Wächter. Berechne die Anzahl freier Schritte aus der Zeit seit Grün. Beim Wechsel zu Rot bleiben Position und Armphase des Wächters konstant. Nur die Kamera darf weiterfahren. Berechne die Pose für jede Quellmarke direkt, damit Einzelbilder und Rückblicke stimmen.
- In der Demo wechselt das Licht bei 22/30 s. Das Brett beginnt bei Marke 44. Die Annäherung startet bei 90, der Griff bei 156 und das zweite Signal bei 182. Das Fragebild beginnt bei 210. Bei verschobenen Einstellungen passe die absoluten `captions` und `sound.effects` neu an. Ändere eigene Szenen unter `projects/signal/scenes.py` und rendere mit `--scenes`.
- Nutze für die erste Erklärung einen Satz, für den Countdown einzelne Wörter, bei der Auflösung wieder einen vollständigen Gedanken. Sprich aus der Perspektive der Figur. Verrate die Funktion der Lampe erst, wenn die Hand danach greift. Die Stimme bleibt beim ersten Klick stumm. Speichere den montierten Take unter `sound.voice` nach [Mischanleitung](../../sound-design/references/mix.md).
- Bei mehr als einer Minute erweitere die Mitte mit einem anderen Beispiel und einem falschen Schluss, der einen echten Nachteil verursacht. Halte die Eröffnung kurz. Verwende dieselbe Blickrichtung zur Gefahr, damit ein Wechsel der Seite eine Bedeutung hat.

## Prüfung

Führe `uv run --locked tools/pacing.py projects/signal` aus. Vergleiche bei jedem Signal die Bilder unmittelbar vorher und nachher. Der Abstand zum Wächter darf bei Rot nur durch die Bewegung der freigestellten Figur wachsen. Prüfe auch in Graustufen, ob Stillstand, Symbol und Rhythmus die Farbe erklären. Siehe [Abnahme](../../production/SKILL.md).
