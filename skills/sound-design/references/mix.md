# Ton für eine Folge

Plane die Stimme vor der Animation. Lege danach pro Pointe einen präzisen Sound auf den Blick, Aufprall oder Schnitt. Suche im [Meme-Katalog](../../../research/sounds.jsonl) nach Einsatzmoment oder Stichwort. Die ID bleibt über Folgen hinweg gleich. Für eigene Geräusche oder ein [ElevenLabs-Voiceover](../../text-to-speech/SKILL.md) kannst du fertige Audiodateien im Projekt ablegen. Der Mixer selbst tätigt keine kostenpflichtigen Aufrufe.

## Ein erster Test

Lege ein Projekt mit `uv run --locked town.py new projects/folge` an. Ersetze bei diesem Test dessen `edit.json` durch folgenden Schnitt.

```json
{
  "shots": [["opening", 8, 53], ["opening", 80, 120]],
  "sound": {
    "effects": [[45, "vine-boom", -10]]
  }
}
```

```sh
uv run --locked town.py render projects/folge --fetch -o projects/folge/v1.mp4
```

Der Button setzt am zweiten Bildausschnitt ein, also bei 1,5 Sekunden. Mit `--fetch` lädt der Mixer nur fehlende, im Schnitt verwendete IDs von den verlinkten Myinstants-Detailseiten. Er prüft die MP3 mit FFmpeg und speichert sie lokal unter `projects/sounds/<id>.mp3`. Weitere Folgen greifen auf denselben Cache zu. Ohne `--fetch` bleibt der Mix offline. Bei einer entfernten Quelle eine andere ID oder eine eigene Datei wählen. Nutze Sounds, die für deinen Einsatz freigegeben sind. Der öffentliche Katalog enthält nur Verweise und Regiehinweise.

## Sprecher, Musik und eigene Effekte

Ersetze den Inhalt von `sound` zum Beispiel durch dieses Objekt, wenn die drei lokalen Dateien vorliegen.

```json
{
  "voice": "voice.wav",
  "voice_db": 0,
  "music": "music.wav",
  "music_db": -16,
  "ducking": true,
  "effects": [
    [12.5, "fx/schritt.wav", -6],
    [45, "vine-boom", -10, 15]
  ]
}
```

- Jeder Effekt hat die Form `[Zeitmarke, ID oder Dateipfad, Pegel in dB]`. Optional folgt die Anzahl Millisekunden, die am Anfang des Sounds übersprungen werden. So landet der hörbare Schlag trotz Stille am Dateianfang direkt auf der Bildmarke. Prüfe den Versatz am konkreten Clip.
- Zeiten zählen ab null im fertigen Schnitt. 30 Marken ergeben eine Sekunde, auch bei 60 fps. Eine halbe Marke entspricht dort einem Bild. Pegel ändern die vorhandene Lautstärke der Quelle. Alle Dateipfade für Tonquellen liegen relativ zum Projekt.
- Stimme und Musik starten bei null. Kürzere Spuren enden in Stille. Der Mixer kürzt längere Quellen auf die Schnittdauer. Bei Sprache senkt er die Musik um bis zu 11 dB und die Effekte um bis zu 5,2 dB ab. `"ducking": false` schaltet das aus. Der WAV-Mix hat 48 kHz, Stereo, 16 Bit und höchstens −1,5 dBFS Sample-Peak.
- `town.py render` mischt beim Export den aktuellen `sound`-Block temporär. Ein explizites `"audio": "mix.wav"` auf oberster Ebene hat Vorrang. Entferne das Feld, wenn du wieder nach Schnittmarken mischen möchtest. Für eine stumme Bildprüfung gibt es `--silent`.

## Ton ändern und gerenderte Bilder behalten

```sh
uv run --locked sound.py projects/folge
uv run --locked sound.py projects/folge -o mix-v2.wav --remix projects/folge/v1.mp4 --video-output projects/folge/v2.mp4
```

Der erste Befehl erzeugt `projects/folge/mix.wav`. Nach einer Änderung der Soundmarken erzeugt der zweite eine weitere WAV und eine MP4 mit neuem AAC-Ton. Für neue Button-IDs bei Bedarf `--fetch` ergänzen. Die Video-Daten werden unverändert kopiert. Verwende als Vorlage den vollständigen Film mit identischem Bildschnitt ab Sekunde null. Bei geändertem Bildschnitt oder Teilausschnitten erneut mit `town.py render` exportieren. Alte Dateien bleiben erhalten. Relative WAV-Ausgabepfade beziehen sich auf das Projekt, die MP4-Pfade auf das aktuelle Arbeitsverzeichnis.
