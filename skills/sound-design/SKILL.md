---
name: sound-design
description: Plane und mische Sprecher, vertraute Myinstants-Meme-Sounds, Geräusche und Musik für AI Video Maker. Ändere Ton ohne erneutes 3D-Rendering.
---

# Tonregie

Lies [Mischung und Export](../../docs/SOUND.md). Verwende denselben Projektordner und dieselbe `edit.json` wie das Bildteam.

1. Markiere zuerst die verständlichen Sprachfenster. Standard für neue Takes ist [ElevenLabs](../text-to-speech/SKILL.md), falls die Produktion dafür freigegeben ist. Nutze eine vorhandene Aufnahme weiter. Setze Takes, Sprache, Pegel und verwendete Stimme im lokalen Briefing fest. Für eine stumme Probe genügt `--silent`.
2. Plane als Standard für Comedy die wiedererkennbaren Myinstants-Akzente. Suche zuerst lokal, etwa mit `uv run --locked research.py sounds bremsen`, `sounds kevin` oder `sounds impact --limit 5`. Der [Katalog](../../research/sounds.jsonl) enthält pro Eintrag den Originalbutton und einen konkreten Einsatz. Wiederkehrende Figuren dürfen ihr akustisches Erkennungszeichen behalten. Nutzungsrechte an den einzelnen Aufnahmen sind gesondert zu klären. Die MIT-Lizenz des Codes gilt dafür nicht.
3. Setze die Reaktion auf denselben hörbaren Einsatz. Für einen Sprint passt `huss-huss-huss` mit drei freien Akzenten. Bei `huh` öffnet Kevin die Augen. Auf `metal-pipe` kommt der Aufprall, bei `bruh` bleibt ein trockener Blick stehen. Schaffe Platz für die Pointe, indem du Musik und Sprecher dort kurz pausieren lässt. Spiele die ausgewählten Buttons vor der Abgabe ab. Kürze Vorlauf mit dem vierten Cue-Wert in Millisekunden. Werte aus anderen Audiodateien nicht blind übernehmen.
4. Eigene Foley-Geräusche und Atmosphäre können nach Freigabe mit ElevenLabs Sound Effects entstehen. Prüfe zuerst, ob der passende Take bereits lokal vorhanden ist. Bei eingerichteter ElevenLabs-CLI etwa `elevenlabs text-to-sound-effects convert --text "One short rubber shoe skid on dry asphalt, close mic, no music" --model-id eleven_text_to_sound_v3 --output skid.mp3` im Projektordner ausführen. Binde den lokalen Dateinamen wie einen eigenen Effekt ein. Keine bezahlten Generierungen ohne passenden Auftrag.
5. Setze `sound.voice`, `sound.music` und `sound.effects` nach Bedarf. Zeiten beziehen sich auf den fertigen Schnitt in 30 Marken pro Sekunde. Rendere mit `--fetch` für neue Buttons. Der Cache bleibt unter `projects/sounds/`. Nutze bei unverändertem Bild `sound.py --remix` mit voller Filmlänge. Prüfe das Ergebnis über Kopfhörer und auf kleinen Lautsprechern. Kein fremdes Audio und keine Schlüssel in Git.
