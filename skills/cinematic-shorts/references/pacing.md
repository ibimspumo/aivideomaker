# Pacing für visuelle 3D-Komödien

## Komik aus Ursache und Reaktion

Die [Referenzen](study.md) umfassen kurze Wortakzente, Gegenstände mit Eigenleben, Familiengespräche und fantastische Vergleiche. Entscheide, wer das Geschehen zuerst versteht. Bei einer Überraschung erkennt das Publikum den Fehler mit der Figur. Bei einer Verwechslung sieht das Publikum die Ursache früher und wartet auf die Reaktion. Weise jeder Szene einen neuen Informationsgewinn zu.

In der [Demo](../../../formats/cinematic-shorts/demo/edit.json) liegen fünf Einstellungen in 6,4 Sekunden. Die Totale dauert 1,30 s, das Ei und der Blick jeweils 0,80 s. Danach bleiben 1,75 s für das Schlüpfen und 1,75 s für die Antwort. Der Ton bei 1,44 s verrät das Problem. Die Schale öffnet sich erst bei 3,00 s. Dieser Abstand gibt dem Blick eine Funktion. Prüfe die Reihenfolge auch ohne Untertitel.

## Eine längere Folge planen

Eigener 45-Sekunden-Entwurf für die Backstube. „Ich sollte genau ein Ei aufschlagen. Jetzt bestellt es Frühstück.“

| Zeit | Bild und Wendung | Spiel und Schnitt |
|---|---|---|
| 0–3 s | Bäckerin, Ei, Rührschüssel. Ein Piepsen. | Die Hand hält kurz vor dem Rand. Schneide erst auf das Ei, wenn der Blick dorthin geht. |
| 3–8 s | Sie legt das Ohr an die Schale. Das Piepsen verstummt. | Wechsel von Detail zu Gesicht. Halte die Stille kurz aus. |
| 8–14 s | Erster Versuch mit einem Löffel. Das Ei klopft von innen im selben Rhythmus zurück. | Zeige beide Kontakte und gib der Antwort dieselbe Tonhöhe. Der Löffel braucht ein eigenes Modell. |
| 14–21 s | Zwei Klopfer. Zwei Antworten. Beim dritten Versuch kommt die Antwort zuerst. | Gleiche Achse, kürzere Anläufe. Lass das überraschte Gesicht länger stehen als den dritten Schlag. |
| 21–28 s | Die Schale kippt und eine winzige Mütze erscheint. | Licht aus der Schale nur im Moment der Öffnung. Augen oberhalb des Randes lesbar halten. |
| 28–35 s | Das Küken sagt „Mama“. Die Bäckerin antwortet „Ich bin Bäckerin“. | Nur ein Mund bewegt sich pro Einsatz. Öffne den Schnabel sichtbar vor der betonten Silbe. |
| 35–42 s | Das Küken hält einen Bestellzettel hoch. „Dann zwei Brötchen, bitte.“ | Für den Zettel eine freie Bildhälfte reservieren. Keine doppelte Erklärung per Text. |
| 42–45 s | Hinter der Bäckerin piepst ein ganzer Karton. | Ein überforderter Blick reicht. Das letzte Piepsen kann in den ersten Ton übergehen. |

## Drei Varianten mit derselben Schnittlogik

- **Zwei kleine Komplizen**. Die beiden [Babytoni-Beispiele](https://www.tiktok.com/@babytoni01/video/7720604961586810145) und [der Sandkasten](https://www.tiktok.com/@babytoni01/video/7721721963286252833) zeigen Figuren und Plan im gleichen Bild. Setze eine Figur an die Requisite, die andere beobachtet den einzigen Eingang. Wechsle die Rollen, sobald jemand eintritt. Gib beiden eigene Silhouetten.
- **Rat und Gegenbeweis**. In der [Dialogreferenz](https://www.tiktok.com/@fahrschul.guide/video/7719990114914520353) folgen Nahaufnahmen und Ortswechsel. Spiele die Behauptung im Innenraum. Zeige draußen genau eine Handlung, an der sie überprüfbar wird. Vor der Antwort das Ergebnis groß zeigen.
- **Was wäre wenn?** Übernimm aus dem [Vergleich](https://www.tiktok.com/@marvel.whatifs/video/7721864039374064910) die klare Frage und eine messbare Wirkung. Entwerfe eigene Figuren und ein eigenes Testobjekt. Wiederhole die gleiche Kamerafahrt und ändere pro Versuch genau eine Variable. Halte das Endergebnis als Größenvergleich im Bild.

## Umsetzung und Kontrolle

Lege in der [Projektkopie](production.md) zuerst `shots` und `hatch` fest. Eigene Requisiten und zusätzliche Bewegungen erfordern Änderungen in der geprüften lokalen `scene.py`. Gleiche `acting.syllables` mit den betonten Silben ab, setze die `blink`-Werte außerhalb der ersten großen Reaktion und kontrolliere das Gesicht bei halber Geschwindigkeit. Bei einem eigenen `audio`-Mix gehören auch die gewünschten Effekte in die Datei. Die synthetische Spur wird ersetzt.

Prüfe mit `uv run --locked tools/pacing.py projects/backstube` die letzten zwei Sekunden separat. Steht die Antwort schon beim Auslöser als Text im Bild, verschiebe die Einblendung zur Reaktion. Prüfe die Mütze am oberen Rand, die Lesbarkeit der Pupillen und ob der Ton den sichtbaren Kontakt trifft. Siehe [Abnahme](../../production/SKILL.md).
