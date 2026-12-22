---
name: marble-music
description: Erstelle vertikale 3D-Musikbahnen mit springender Kugel, leuchtenden Röhren, Klangplatten und Trommeln. Nutze eine gemeinsame Partitur für Melodie, Treffer, Kamerafahrt, Countdown und Jahreslisten.
---

# Marble Music

Nutze die [Schnittregie](references/pacing.md) und die [gemeinsame Produktionsabnahme](../production/SKILL.md).

Kläre nur fehlende Entscheidungen über das Fragentool. Für einen Titel genügen Melodie oder lokale Datei, gewünschter Ausschnitt und Beschriftung. Für einen Vergleich zusätzlich Reihenfolge, Dauer und Frage. Nimm für eine freie Probe die drei eigenen Motive aus der [Demo](../../formats/marble-music/demo.json). Keine fremden Aufnahmen ins Repo legen.

## Von den Noten zum Bild

1. Prüfe `uv run --locked research.py --concept marble-music find instrument`. Wähle aus den [Beobachtungen](references/direction.md) einen Aufbau. Die Kugel muss vor dem ersten Schlag sichtbar sein. Beschränke die Überschrift auf ein kurzes Versprechen.
2. Erzeuge `uv run --locked video.py marble-music new projects/bahn`. Bearbeite dort `score.json`. Setze `mode` auf `solo` für einen Titel mit Interpretenzeile aus dem Abschnittsnamen, `clean` ohne Text, `countdown` für eine Rangliste oder `timeline` zusammen mit `years` für bis zu acht Jahre in Abschnittsreihenfolge.
3. Notiere die führende Melodie nach Gehör oder anhand einer vorhandenen Partitur. Jeder Eintrag `[Beat, MIDI-Ton]` in `hits` erzeugt genau eine Landung. Beat null ist der Abschnittsbeginn, MIDI 60 ist das mittlere C. Bei Akkorden nur die Melodiestimme auf die Bahn legen. Für die Begleitung steht jede Zeile `[Bass, Ton, Ton, Ton]` in `chords` für einen halben Takt. Abschnittslänge in Sekunden ist Zeilenzahl × `beats_per_bar` × 30 / `bpm`. Die Einsätze steigen streng an und liegen vor dem Ende. Plane meist 0,20 bis 0,50 s zwischen Schlägen und mindestens 0,65 s über die Abschnittsgrenze. Kurze Abstände wirken hektisch, lange Pausen erzeugen große Sprünge.
4. Wähle pro Abschnitt `marimba` für Platten, `keys` für Röhren oder `synth` für runde Pads. Die globale `arrangement`-Option `pop` nutzt Bass, Akkorde und Drums. `chamber` spielt eine weichere Fassung mit gebrochenen Akkorden. Ein freigegebener lokaler Mix kann beim Rendern mit `--music projects/bahn/mix.wav` beide ersetzen. Die Datei beginnt bei Sekunde null, wird auf die Partiturlänge zugeschnitten oder mit Stille ergänzt. Gleiche die Notenzeiten selbst ab. Es gibt keine automatische Transkription einer Aufnahme.
5. Prüfe mit `uv run --locked video.py marble-music still projects/bahn --at 0.25 --width 540 -o output/kontakt.png` den ersten Kontakt in Sekunden. Wähle bei anderen Partituren den passenden Zeitpunkt. Prüfe bei jedem Übergang Einfahrt, Scheitel und Landung. Erzeuge einen Durchlauf mit `--look draft`, dann `uv run --locked video.py marble-music render projects/bahn --width 1080 --fps 60 -o output/bahn.mp4`. Wähle jeweils einen freien Namen.
6. Kontrolliere Bild und Ton gemeinsam am ersten und letzten Schlag sowie nach jedem Schienenwechsel. Die Bewegung folgt berechneten Flugbahnen mit festen Zielen. Die Bahn entsteht aus der Notenfolge. Es gibt keine freie Starrkörpersimulation. Für feinere Synchronität bei 60 fps den Einsatz auf die nächste 1/60 s legen oder das Tempo anpassen. Prüfe ohne Dankestafel und ohne zusätzlichen Sound, ob das Ende als Wiederholung funktioniert.

## Änderungen

Tempo, Motive, Titel und Abschnittsfolge gehören ins Projekt. Für Änderungen an allen Bahnen siehe [Flugkurven](../../formats/marble-music/track.py), [Instrumente](../../formats/marble-music/visuals.py) und [Klangerzeugung](../../formats/marble-music/score.py). Der [3D-Renderer](../rendering/SKILL.md) erhält die Szene direkt. Das Studio nutzt ein prozedurales Lichtpanorama, Glanzlichter und lokale Impulse am Treffer.

## Stimme und Pausen

Bei den 13 Bahnen liegt der Median des erkannten Sprachanteils bei null. In den drei angehörten Ausschnitten von 2 bis 7 Sekunden tragen [helle schnelle Töne](https://www.tiktok.com/@shark.3d7/video/7718870111796350239), [abgesetzte Bläserklänge](https://www.tiktok.com/@marvinblend/video/7708656028136639752) oder [weiche Tasten](https://www.tiktok.com/@marblemusic4d/video/7720017409083575591) das Motiv. Standard ist die eigene Musik ohne Sprecher. Bei einem gewünschten Quiz nur die Frage vor der ersten Ratephrase sprechen und das Zeitfenster im Mix einplanen.

Prüfe `uv run --locked research.py --concept marble-music voices` und die [Stimmenauswahl, Messgrenzen und Montage](../text-to-speech/references/casting.md). Alle Tempoangaben schließen die gesamte Laufzeit ein.
