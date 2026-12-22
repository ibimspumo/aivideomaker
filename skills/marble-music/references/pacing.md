# Pacing, Partitur und Abgabe

## Welches Versprechen trägt den Clip?

Eine Solo-Fassung braucht eine erkennbare Phrase, ein Quiz eine echte Ratezeit, eine Rangliste unterschiedliche Melodien. Beginne mit einem markanten Intervall. Spiele es einmal ohne Bild ab. Kann man die Melodie erst nach einem langen Intro erkennen, verschiebe den Start an den musikalischen Einsatz und setze alle Marken relativ dazu neu.

## Beispiel für eine vollständige Rangliste mit fünf Motiven

Bei 120 BPM und 4/4 ergeben acht Halb-Takt-Akkorde pro Abschnitt acht Sekunden. Die fünf Abschnitte dauern zusammen 40 Sekunden. Ein lokaler Beat ist eine Viertelnote. Erstes Ziel pro Abschnitt bei Beat 0,5 und letztes bei Beat 14,5. Zwischen beiden Abschnitten liegt dann eine Sekunde für den Richtungswechsel. Dies ist ein Schnittvorschlag aus den [untersuchten Mustern](direction.md).

| Zeit | Komposition | Was sich im Bild ändert |
|---|---|---|
| 0–8 s | Platz 5, prägnantes Vier-Noten-Motiv, Antwort in tieferer Lage | Bereits im ersten Bild fliegt die Kugel. Erste Platte bei 0,25 s. Der letzte Akzent bei 7,25 s führt in die Kurve. |
| 8–16 s | Platz 4, breitere Töne auf Röhren | Erstes neues Ziel bei 8,25 s. Der zweite Kreis wird farbig. Ruhige Seitfahrt über der ersten Phrase. |
| 16–24 s | Platz 3, kurze synkopierte Trommelantwort | Zwei schnelle Treffer, ein längerer Bogen. Der Platzwechsel hält die Orientierung. |
| 24–32 s | Platz 2, stärkerer Kontrast zwischen hohen und tiefen Tönen | Längere Klangplatten für tiefere Noten, gleiche Kugel und optische Achse. |
| 32–40 s | Platz 1, stärkste erkennbare Phrase mit aufgelöstem Schluss | Letzter Kreis und kurze Nachsprünge. Kurzer Ausklang auf dem letzten Ziel. |

Zum Verlängern neue Phrasen komponieren. Tempoänderungen beeinflussen alle Zeitsprünge. Bei externer Aufnahme den Abstand der Einsätze messen. Für eine Aufnahme mit schwankendem Tempo verwende Dezimalwerte für die Beats. Rechne `Beat = (Zeit in Sekunden − Abschnittsstart) × BPM / 60`. Gib beim Export `--music` an. So bleiben auch synkopierte Noten an ihren tatsächlichen Stellen.

## Vom ersten Akkord bis zum Treffer

Ein kompakter Test für eine eigene `score.json` mit zwei Sekunden Laufzeit

```json
{
  "title": "Vier Töne",
  "mode": "solo",
  "arrangement": "chamber",
  "bpm": 120,
  "beats_per_bar": 4,
  "sections": [{
    "name": "Klangprobe",
    "instrument": "keys",
    "chords": [[48,55,60,64],[43,55,59,62]],
    "hits": [[0.5,72],[1,76],[1.5,79],[2.5,74]]
  }]
}
```

Der erste Ton beginnt bei 0,25 s, Bildindex 15 bei 60 fps und Sample 12000 bei 48 kHz. Die Kugelmitte steht um den Radius über dem Ziel. Ein Frame zuvor ist das Ziel dunkel. Am Treffer beginnt die Beleuchtung. Kurz danach federt der Klangkörper zurück. Stimmen die Zeiten, aber eine Silbe oder ein Schlag sitzt daneben, prüfe den Vorlauf der lokalen Tondatei. Prüfe nach dem letzten Absatz die Laufzeit der Aufnahme.

## Typische Korrekturen

- Die Kugel eilt bei einer Folge dicht gesetzter Noten aus dem Bild. Reduziere Verzierungen auf die führenden Töne, behalte die übrigen Stimmen im Mix. Bei langen Pausen gehört die Wendung zwischen die Abschnitte.
- Schluss oder Jahreszahl wird zu klein. Kürze Abschnittsnamen und prüfe die längste Zeile am Handy. Bei `timeline` sind die Jahre vorgegeben, pro Abschnitt wird ein Name sichtbar. Für einen verspäteten Quiz-Reveal ändere die Anzeigezeit in `overlay`. Die vorgegebene Zeile erscheint sonst schon am Abschnittsanfang.
- Die Bahn wirkt wie eine durchgehende Lampe. Reduziere `--set bloom_strength=0.25`, halte die Materialkanten sichtbar und kontrolliere das Bild direkt vor dem Treffer. Wenn kommende Ziele unscharf sind, teste `--set aperture=0.04`.
- Führe `uv run --locked tools/pacing.py projects/bahn --check output/bahn.mp4` aus. Prüfe alle markierten Abstände einmal in Zeitlupe und einmal im Originaltempo. [Abnahme und Versionierung](../../production/SKILL.md).
