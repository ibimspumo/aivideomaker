---
name: sound-design
description: Plane und mische Sprecher, vertraute Myinstants-Meme-Sounds, Geräusche und Musik für AI Video Maker. Ändere Ton ohne erneutes 3D-Rendering.
---

# Tonregie

Lies zuerst die Tonoptionen des gewählten Formats. Die folgende [Mischung](references/mix.md) mit 30 Marken pro Sekunde und `edit.json` gilt für die drei Blockformate. Bei [Marble Music](../marble-music/SKILL.md) steuert die Partitur alle Kontakte. Bei den übrigen Formaten verwende deren eigene Tonspur und Zeitangaben. Plane Meme-Effekte vor allem bei Comedy und lass bei Horror Platz für Stille.

1. Markiere zuerst die verständlichen Sprachfenster. Standard für neue Takes ist [ElevenLabs](../text-to-speech/SKILL.md), falls die Produktion dafür freigegeben ist. Nutze eine vorhandene Aufnahme weiter. Setze Takes, Sprache, Pegel und verwendete Stimme im lokalen Briefing fest. Für eine stumme Probe genügt `--silent`.
2. Plane als Standard für Comedy die wiedererkennbaren Myinstants-Akzente. Suche zuerst lokal, etwa mit `uv run --locked research.py sounds bremsen`, `sounds kevin` oder `sounds impact --limit 5`. Der [Katalog](../../research/sounds.jsonl) enthält pro Eintrag den Originalbutton und einen konkreten Einsatz. Wiederkehrende Figuren dürfen ihr akustisches Erkennungszeichen behalten. Nutzungsrechte an den einzelnen Aufnahmen sind gesondert zu klären. Die MIT-Lizenz des Codes gilt dafür nicht.
3. Setze die Reaktion auf denselben hörbaren Einsatz. Für einen Sprint passt `huss-huss-huss` mit drei freien Akzenten. Bei `huh` öffnet Kevin die Augen. Auf `metal-pipe` kommt der Aufprall, bei `bruh` bleibt ein trockener Blick stehen. Schaffe Platz für die Pointe, indem du Musik und Sprecher dort kurz pausieren lässt. Spiele die ausgewählten Buttons vor der Abgabe ab. Kürze Vorlauf mit dem vierten Cue-Wert in Millisekunden. Werte aus anderen Audiodateien nicht blind übernehmen.
4. Für neue Geräusche oder Atmosphäre nutze nach Freigabe den [ElevenLabs-Skill](../text-to-speech/SKILL.md) mit dem Befehl `effect`. Prüfe zuerst, ob der passende Take bereits lokal vorhanden ist. Binde den lokalen Dateinamen wie einen eigenen Effekt ein. Keine bezahlten Generierungen ohne passenden Auftrag.
5. Setze `sound.voice`, `sound.music` und `sound.effects` nach Bedarf. Zeiten beziehen sich auf den fertigen Schnitt in 30 Marken pro Sekunde. Rendere mit `--fetch` für neue Buttons. Der Cache bleibt unter `projects/sounds/`. Nutze bei unverändertem Bild `sound.py --remix` mit voller Filmlänge. Prüfe das Ergebnis über Kopfhörer und auf kleinen Lautsprechern. Kein fremdes Audio und keine Schlüssel in Git.
