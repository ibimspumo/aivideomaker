# AI Video Maker

Antworte in der Sprache des Nutzers. Lies beim Einrichten oder Produzieren zuerst `projects/profile.md` und das gewählte lokale Projekt, soweit vorhanden. Frage fehlende Entscheidungen über das eingebaute Fragentool ab, ersatzweise kurz im Chat. Halte Antworten im lokalen Profil und Briefings in `projects/<name>/` fest. Keine Zugangsdaten im Chat oder Profil. Halte Downloads, Audio, Kommentare und Transkripte lokal. Keine kostenpflichtigen Aufrufe, Uploads oder Veröffentlichungen ohne passenden Auftrag.

**Einrichtung und Reparatur** nach [SETUP.md](SETUP.md). Ende nach geprüfter Bildvorschau und Verbindungsstatus. Keine Storyfragen und kein erstes Video.

**Produktion** über `uv run --locked video.py list` und `uv run --locked video.py <format> new projects/<name>`. Wähle den passenden Format-Skill und beachte [Pacing und Abnahme](skills/production/SKILL.md). Kläre offene Punkte zu Idee, Ton, Textsprache und Abgabe gebündelt, bei Werbung auch Ziel, Material und CTA. Führe nur geprüften eigenen Projektcode aus.

- [In this town](skills/roblox-in-this-town/SKILL.md) für Stadtregeln und Comedy mit [Werkzeugkarte](formats/roblox-in-this-town/TOOLS.md) und `town.py catalog`.
- [Macht und Verwandlung](skills/roblox-progression/SKILL.md) für Level, Kräfte und Bosskämpfe.
- [Regeln und Entscheidungen](skills/roblox-rules/SKILL.md) für Blockfiguren, Verfolger und Schlupflöcher.
- [Marble Music](skills/marble-music/SKILL.md) für Musikbahnen, Song-Rankings und Jahreslisten.
- [Character Drama](skills/character-drama/SKILL.md) für ernste 3D-Geschichten mit erwachsenen Figuren, Dialog und Perspektivwechsel.
- [Cinematic Shorts](skills/cinematic-shorts/SKILL.md) für runde 3D-Figuren, Reaktionen und visuelle Gags.
- [Dread Archives](skills/dread-archives/SKILL.md) für illustrierte 2D-Schauergeschichten.

Für Ideen und Skill-Verbesserungen zuerst [Video-Recherche](skills/video-research/SKILL.md) mit Zeitmarken im jeweiligen Konzept. [3D-Rendering](skills/rendering/SKILL.md) mit C++ und `high`, `draft` für Proben, `legacy` nur explizit. Für [Ton](skills/sound-design/SKILL.md) und [Stimmen](skills/text-to-speech/SKILL.md) die Formatvorgaben beachten.
