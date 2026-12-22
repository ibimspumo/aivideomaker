# Pacing für eine vollständige Aufstiegsgeschichte

Die [acht Sekunden lange Vorlage](../../../formats/roblox-progression/edit.json) übt den Wechsel zwischen vier Einstellungen. Für eine ganze Folge plane zuerst die Wendung. Wer erkennt den Gegenstand und was riskiert die Figur durch den nächsten Gewinn? Der Ablauf unten ist ein eigener Schnittentwurf. Die längeren Verläufe der [Quellen](../../../formats/roblox-progression/research/stories.jsonl) sind getrennt dokumentiert.

## Vor dem Schreiben

Führe eine Tabelle mit Zeitpunkt, sichtbarem Wert, Auslöser, Preis und Wissen des Gegners. Beispiel für eine 48-Sekunden-Folge mit einem geliehenen Herz. Der Stein des Wächters zeigt 99. Die Hauptfigur beginnt mit 0. Jedes aufgesaugte Licht vervielfacht den Wert. Jedes Mal erlischt auch ein Fenster der Stadt. Erst der Riese erklärt, wem das Licht gehört. Der Zuschauer soll die Verbindung etwas vor der Figur erkennen können.

## Schnittentwurf

| Zeit | Bild und Textprobe | Rhythmus und Ton |
|---|---|---|
| 0–2 s | Wache hebt den goldenen Kristall. „Seiner hat 99.“ | Erster Frame mit Wert und Gesicht. Kurzer heller Akzent auf 99. |
| 2–5 s | Gleiche Bildgröße, grauer Stein. „Meiner frisst Licht.“ | Nulllinie kurz wirken lassen. Ein leiser Fehlton, Augen zur Laterne. |
| 5–11 s | Über die Schulter zur Laterne. Funke erreicht die Hand. Erst jetzt springt die Zahl auf 1. | Den ersten Vorgang in drei lesbaren Bildern spielen. Kurze Sprachpause über dem Treffer. |
| 11–18 s | Zweiter Versuch am Tor. Wert 8. Im Hintergrund wird ein Fenster schwarz. | Gleiche Klangfarbe, höherer Ton. Eine Totale zeigt die Nebenwirkung. |
| 18–24 s | Dritter Versuch. Wert 64. Nun verschwindet das Licht aus der ganzen Straße. | Anlauf kürzen. Im Dunkeln Musik abschneiden. |
| 24–31 s | „Noch einmal, dann schlage ich ihn.“ Hand zögert vor dem letzten Haus. | Gesicht, Hand, Fenster. Warte vor dem Griff einen halben Atemzug. |
| 31–39 s | Zwei Augen öffnen sich. Die Fassung am Brustkorb des Riesen hat die Kontur des Steins. | Gegenschuss aus tieferer Position. Das tiefe Geräusch kommt mit den Augen. |
| 39–46 s | „Das ist mein Herz.“ Die Figur steckt den Stein zurück. Die Fenster gehen wieder an. | Auf die Hand schneiden, dann dieselbe Totale wie zuvor. Zeige den Wert wieder bei 0. |
| 46–48 s | Die Wache versteckt ihren eigenen Kristall. | Blick zurück zum Startbild. Bei Serie darf erst hier eine neue Frage entstehen. |

## Im Projekt umsetzen

1. Schreibe pro Zeile eine oder mehrere Einstellungen in `edit.json`. `["absorb",0,84]` spielt 2,8 s Quellzeit. Den ersten Lichtkontakt siehst du bei lokaler Marke 20. In der Demo beginnt der Shot bei 92, der Ton gehört also zu 112. Bei einem neuen Schnitt addiere zum Beginn des Shots die lokale Marke minus den gewählten Quelleinstieg. Prüfe Effekte mit Vorlauf nach Gehör.
2. Teile für die lange Fassung `exhibit` in einzelne Reaktionen und Gewinnstufen auf. Übergib Startwert, Positionswechsel und ausgeblendete Lampen explizit. Registriere neue Funktionen in `SCENES`. Ein mehrfach verwendetes `absorb` beginnt erneut mit 0. Gib der neuen Variante den richtigen Zustand. Erweitere Kamera und Posen über die tatsächliche Dauer. Ein längeres Shot-Ende allein ergibt einen Stillstand.
3. Verwende [bestehende Lauf-, Brems- und Blickaktionen](../../../formats/roblox-in-this-town/PERFORMANCE.md) für Ortswechsel. Kopple das Objekt an die Hand. Bewahre die Farbe des Gegenstandes bei der Enthüllung. Trenne Badge, Gesicht und Wortspur auch im engsten Zoom.
4. Nimm die Erzählung mit Betonung der **Folgen** auf. Werte, die schon lesbar sind, dürfen unausgesprochen bleiben. Gib dem Riesen ein eigenes Sprechfenster. Lege die fertig geschnittene Spur unter `sound.voice` ab. Verwende [Mischung und Vorlauf](../../sound-design/references/mix.md).
5. Kontrolliere mit `uv run --locked tools/pacing.py projects/relic` die Stufen, Textzeiten und Akzente. Rendere mit `--scenes` für die eigenen Shots. Prüfe im fertigen Film Kontakt, Folgebild und Zahl jeweils einzeln. Ein stummer Betrachter muss erklären können, warum das letzte Haus wichtig ist. Siehe [Abnahme](../../production/SKILL.md).
