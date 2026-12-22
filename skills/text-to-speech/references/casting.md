# Stimmen nach Format auswählen

## Von der Referenz zur Rolle

Öffne `uv run --locked research.py --concept <format> voices`. Die Tabelle enthält Link, technische Messwerte und bei ausgewählten Referenzen Hörnotizen mit Zeitfenster. Vergleiche den Einstieg und eine Wendung. Wer spricht mit wem? Wo fällt die Stimme ab, wer unterbricht, welches Wort braucht ein eigenes Bild? Übernimm die Regie und besetze eigene Stimmen. Aus einem fremden Video lässt sich keine bestimmte ElevenLabs-ID verlässlich ablesen.

Die [Rollenprofile](../../../tools/voice_profiles.json) schlagen Startwerte für `eleven_multilingual_v2` vor. Die Auswahl beruht auf englischen Vorschauen. Prüfe deutsche Aussprache und Namen an der freigegebenen Probe. Ein Profil kombiniert einen Kandidaten, Tempo und Stabilität. Die Werte sind Vorschläge für ein Experiment. Das tatsächliche Tempo hängt von Stimme, Sprache und Text ab. Die [Stimmparameter](https://elevenlabs.io/docs/api-reference/voices/settings/get-default) und [Hinweise zu Pausen und Tempo](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices) erklären diese Einstellungen.

| Einsatz | Profil und Kandidat | Spielanweisung |
|---|---|---|
| Stadtkomödie | `town` · Liam | Hell und direkt, eine kleine Lücke für die absurde Ausnahme. |
| Levelgeschichte | `progression` · Will | Wert einzeln betonen, bei Fortschritt beschleunigen, letzte Reaktion trocken. |
| Regelgrusel | `rules` · Chris | In ganzen Gedanken erzählen. Die Regel ruhig aussprechen und zum Countdown kürzer werden. |
| Bedrohung | `warning` · Lily | Nah und kontrolliert. Leiser beim Verbot, klar auf dem letzten Wort. |
| Augenzeuge | `witness` · Eric | Wie ein persönliches Gespräch, Blickpause vor dem Zweifel. |
| Durchsage | `authority` · Daniel | Kurzer formeller Rhythmus. Satz vollständig abschließen. |
| Gegenfigur | `reply` · Sarah | Direkte Antwort, das Schlüsselwort erst nach der Blickbewegung. |
| Illustrierte Legende | `archive` · George | Tiefe ruhige Erzählung, jeweils ein Luftfenster vor Ort und Schlussbeweis. |
| Trockene Komik | `deadpan` · Chris | Kompakte Faktenblöcke, überraschenden Nachsatz beiläufig setzen. |
| Fantasievergleich | `comparison` · Brian | Tiefer Einzähler, neuer Name erst nach dem vorigen Ergebnis. |
| Gegner | `challenger` · Adam | Kurze feste Einsätze, Musik vor der ersten Antwort reduzieren. |
| Dringender Dialog | `rush` · Charlie | Kurze Atemgruppen und steigende Rückfrage. Auf den Partner reagieren. |

## Aufnahme und Wiederverwendung

1. Prüfe `uv run --locked tools/eleven.py profiles` offline. Lies bei bestehendem Zugang die verfügbaren Stimmen mit `uv run --locked tools/eleven.py voices`. Bei fehlendem oder mehrdeutigem Namen wähle eine passende Stimme und gib zusätzlich `--voice ID` mit. Die ausdrücklich gewählte ID hat Vorrang. Der lokale Schlüssel und private IDs gehören nicht in die Repo-Vorlagen.
2. Teile den Text an Rollenwechseln und an bewusst freizuhaltenden Pausen. Schreibe Zahlen so aus, wie sie gesprochen werden sollen. Lege jeden **reinen Sprechtext** in eine eigene Datei unter `projects/<name>/`. Keine Rollenbezeichner und keine Regieanweisungen im gesprochenen Text. Notiere für die Serie Sprecher-ID, Profil, Aussprache, Textversion, Einsätze und freigegebene Dateinamen im privaten Briefing.
3. Stimme Umfang und Guthabenverbrauch vor einer kostenpflichtigen Generierung ab. Nutze als erste Probe eine typische Zeile. Beispiel erst bei Freigabe und vorhandener Textdatei

```sh
uv run --locked tools/eleven.py speak projects/aufzug/lio.txt projects/aufzug/lio.mp3 --profile witness --language de --spend-credits
```

4. Höre die Betonung an und prüfe das Zeitfenster. Kürze Füllwörter vor einer erneuten Aufnahme. Ergänze Pausen beim Schnitt. Behalte gelungene Takes, auch wenn nur das Bild geändert wird. Erzeuge erst danach die übrigen freigegebenen Zeilen. Verwende bei anderen Sprachen als Deutsch oder Englisch das Modell ohne `--language` und prüfe die Aussprache.
5. Lege die Rollen mit absoluten Sekunden in `dialogue.json` im Projektordner ab. Das folgende Beispiel lässt die Türbewegung frei. Die Dateien werden lokal erwartet.

```json
{
  "seconds": 8,
  "takes": [
    {"start": 0.06, "end": 1.48, "file": "lio.mp3"},
    {"start": 1.53, "end": 2.82, "file": "frage.mp3"},
    {"start": 2.95, "end": 4.42, "file": "juna.mp3", "db": -1},
    {"start": 6.56, "end": 7.92, "file": "gast.mp3"}
  ]
}
```

6. `uv run --locked tools/dialogue.py projects/aufzug` setzt die Aufnahmen offline zu einer 48-kHz-Stereospur zusammen. Bei einer zu langen Aufnahme bricht die Montage ab. Prüfe Überlappungen, leere Zeiträume und die letzte Silbe. Mit `-o dialog-v2.wav` erhältst du eine neue Fassung.
7. In den Blockformaten `sound.voice` auf `dialogue.wav` setzen. Bei Character Drama `--voice projects/aufzug/dialogue.wav` ergänzen. In Dread Archives `voice` in `story.json` verwenden. Bei Cinematic Shorts die fertige Mischung einschließlich der gewünschten Effekte unter `audio` referenzieren. Für Marble Music nur auf ausdrücklichen Wunsch Sprache in den vollständigen `--music`-Mix aufnehmen.

## Messmethode und Grenzen

Erhebung vom 22.12.2026 mit 93 Originalspuren. [voice_study.py](../../../tools/voice_study.py) wertet bei 16 kHz die Sprachaktivität mit Silero VAD aus. Mindestdauer für Sprache und für Unterbrechungen jeweils 160 ms, ohne Randzugabe. Die 80 erzählten Referenzen wurden zusätzlich mit faster-whisper base analysiert. Bei den 13 Musikbahnen wurde nur auf mögliche Sprache geprüft. In Musik können kurze melodische Einsätze falsch anschlagen. Flüstern kann fehlen. Sprecherwechsel, Rollen und Emotionen in den Hörnotizen stammen aus Stichproben. Es gibt keine automatische Sprecheridentifikation.

`wps` bedeutet erkannte Wörter je Sekunde der **gesamten** Audiodatei, einschließlich Pausen. `speech_share` ist der geschätzte Anteil mit Sprache. `median_pause` ist der Median der erkannten Lücken ab 160 ms. Eine fehlende Pause bleibt unbekannt. Keine dieser Messungen ist ein direktes Argument für den API-Parameter `speed`.

```sh
uv run --locked --extra speech tools/voice_study.py projects/studie --out projects/studie/stimme
```

Gib den Ordner mit den Dateien selbst an. Der Standard läuft auf der CPU. Bei kompatibler CUDA-Laufzeit mit cuBLAS ist `--device cuda` möglich. Der erste Lauf kann das Modell laden. Für reine Musik `--music` ergänzen. Verwende je Untersuchung einen freien Ausgabeordner. Die lokalen Ergebnisse enthalten Wortzeiten und Text. Übertrage nur die aggregierten Felder aus `summary` und eigene Hörnotizen in das Feld `voice` des jeweiligen [Quellformats](../../video-research/references/database.md).
