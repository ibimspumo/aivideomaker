# Pacing für Dialog und Perspektivwechsel

Die [Bildstudie](studie.md) zeigt unterschiedliche Erzählformen. Wähle **eine** davon, bevor du Text schreibst. Die Zeitfenster unten sind eigene Vorschläge. Verwende sie als ersten Schnitt und verschiebe die Anschlüsse anschließend zur eingesprochenen Fassung.

## Dramaturgie auswählen

- **Subjektive Fahrt** wie in der [Bahnreferenz](https://www.tiktok.com/@qur_an477/video/7721494362252709159). Zeige die eigene Hand und ein Gegenüber bei 0–2 s, ein Hindernis bei 2–5 s, eine knappe Anweisung bei 5–8 s und die Wirkung bei 8–12 s. Wechsle einmal in eine Außenansicht, wenn die räumliche Gefahr unklar ist. Bei der Rückkehr liegt die Hand an derselben Stelle. Für eine bewegte Strecke braucht es eine neue Umgebung und passende Fortbewegung.
- **Regeln im engen Raum** nach der [Busreferenz](https://www.tiktok.com/@obst.telenovela/video/7712062632777305383). Gib dem Fluchtpunkt eine Funktion. Der Gang ist zu Beginn frei. Eine Person blockiert ihn, während der Erzähler auf das Telefon schaut. Pro Regel erst den betroffenen Weg zeigen, dann das Verbot und danach die Folge. Den nächsten Hinweis erst bei einer Konsequenz einblenden.
- **Missverständnis** nach der [Fahrtreferenz](https://www.tiktok.com/@generalmaulwurf/video/7721498345570684199). Der erste Satz kann zwei Dinge bedeuten. Lasse die Figur auf die harmlosere Bedeutung reagieren. Schneide auf die Außenansicht, die dem Publikum den tatsächlichen Sachverhalt zeigt. Gib dem Gegenüber ein stummes Reaktionsfenster, bevor die falsche Erklärung folgt.
- **Zwei Raumhälften** nach der [Bettreferenz](https://www.tiktok.com/@eine.etage.tiefer4/video/7717712068106898710). Teile das Bild in oben und unten oder nah und fern. Zeige den Gegenstand an der gemeinsamen Grenze. Erst nach einer Ursache oben bewegt sich etwas unten. Eine kurze Totale muss die räumliche Zuordnung wiederherstellen, sobald ein Detail beide Hälften verdeckt.

## Beispiel für eine 42-Sekunden-Folge im vorhandenen Aufzug

| Zeit | Einstellung und Spiel | Ton |
|---|---|---|
| 0–3 s | Beide Figuren im Bild. Sichtbare Anzeige 03. „Hast du jemanden mitgebracht?“ | Ein leises Signal kurz vor dem Blick nach oben. |
| 3–7 s | Perspektive von Lio. Der Finger zählt zwei Symbole. Die Zahl bleibt stehen. | „Wir sind zu zweit.“ Auf dem Detail nur die Stimme aus dem Off. |
| 7–12 s | Juna zählt mit den Augen. Sie winkt ab. „Die zählt bestimmt dein Gepäck.“ | Kurze Lücke nach der Ausrede. |
| 12–18 s | Kamera sinkt auf den leeren Boden und zurück zu Lio. | „Welches Gepäck?“ Motor läuft hörbar weiter. |
| 18–24 s | Wieder die erste Totale. Beide starren jetzt auf den schmalen Türspalt. | Zweites Signal. Diesmal keine Erklärung. |
| 24–31 s | Erst Augen, dann Kopf, zuletzt Schulter. Die Türen öffnen sich nur ein Stück. | Zwischen zwei Türgeräuschen eine Pause lassen. |
| 31–37 s | Seitenscheitel und Narbe tauchen im Spalt auf. Schneide auf die gleiche Narbe im Vordergrund. | Für den Erkennungsmoment keine Schrift, nur Atem oder Motor. |
| 37–42 s | Gast im Gang. „Warum trägst du meine Sachen?“ Lio verbirgt die Narbe. | Auf dem ratlosen Gesicht enden. Bei Loop danach wieder die Frage des Einstiegs. |

## Im Projekt nachbauen

Die [acht Sekunden lange Demo](../../../formats/character-drama/demo.json) legt den Detailblick bei 1,50 s, Junas Antwort bei 2,85 s, den Türbeginn bei 4,55 s und den letzten Gegenschuss bei 6,40 s an. Beginne mit diesem Ablauf. Erweitere zuerst die Sprechfenster, dann die zugehörigen absoluten Schlüsselzeiten in `cast.*.pose`, `set.doors` und `cues`. Verwende zusätzliche Einstellungen ohne `speaker` für das Zählen und die Pausen. Details mit `point` sind für die Tafel gebaut. Für die Schlussgeste eine neue Arm- oder Handpose ergänzen. Prüfe [Feldbedeutungen](szene.md).

Lies beide Rollen mit unterschiedlichen Sprechmelodien ein. Mische die Takes vorab auf eine durchgehende Datei mit Stille an Blickwechseln. Gib sie bei `render` mit `--voice` an. Prüfe mit `uv run --locked tools/pacing.py projects/aufzug`, ob jeder Einsatz sichtbar Platz hat. Kontrolliere nach jedem Achsenwechsel, ob die Blickrichtung zur anderen Figur passt. Vergleiche die Türspalte vor und nach dem Schnitt. Siehe [Abnahme](../../production/SKILL.md).
