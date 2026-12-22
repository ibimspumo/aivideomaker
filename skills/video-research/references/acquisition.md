# YouTube und TikTok als Quellen

Arbeite im Repo-Stamm. Nutze öffentliche Einzelvideos und beschränke die Sammlung auf den vereinbarten Zweck. Prüfe vor dem Download, welche Medien du speichern und bearbeiten darfst. Für reine Reichweitenfragen genügen die Metadaten. Behalte Rohdaten und Kommentartexte im ignorierten Ordner `projects/`.

## Einmal einrichten

Installiere [uv](https://docs.astral.sh/uv/getting-started/installation/), [FFmpeg mit ffprobe](https://ffmpeg.org/download.html) und [Deno](https://docs.deno.com/runtime/getting_started/installation/). Die Werkzeuge müssen im Suchpfad stehen. Das Repo installiert yt-dlp mit seinen Standardabhängigkeiten einschließlich der EJS-Komponente für YouTube. Die [Abhängigkeiten von yt-dlp](https://github.com/yt-dlp/yt-dlp#dependencies) erklären, wozu die JS-Laufzeit und die FFmpeg-Programme dienen.

```sh
uv sync --locked --extra research
uv run --locked --extra research python -m yt_dlp --version
ffmpeg -version
ffprobe -version
deno --version
uv run --locked --extra research python research/acquire.py --help
```

Diese Prüfungen laden keine Referenzvideos. Die ersten beiden Befehle können Pakete installieren. Für einen Offline-Funktionstest mit simulierten Quellen verwende `uv run --locked --extra research python -m unittest discover -s tests -p test_acquire.py`.

## Stichprobe aufbauen

Lege für jede Erhebung einen eigenen Ordner an. Beispiel für eine YouTube-Suche mit bis zu 20 Kandidaten, ohne Videodownload und mit maximal drei Minuten Länge pro Video.

```sh
uv run --locked --extra research python research/acquire.py projects/town-pilot --search "in this town roblox story" --limit 20 --max-seconds 180
```

Die Suche enthält möglicherweise lange Videos, andere Sprachen oder fremde Formate. Prüfe die Ergebnisse auf Stil, Kanal und Veröffentlichungszeit. Für einen Vergleich auch schwächere Beispiele aufnehmen. `--max-seconds` filtert bei unbekannter Dauer ebenfalls. Eine Textsuche ermittelt keine zuverlässige Trendliste.

Für eine feste Stichprobe lege `projects/town-pilot/urls.txt` im UTF-8-Format an. Jede Zeile enthält einen vollständigen Videolink. Leere Zeilen und Zeilen mit führendem `#` sind erlaubt. Beispiele für die Schreibweise aus der vorhandenen Sammlung

```text
https://www.youtube.com/shorts/580MMtwe3dU
https://www.tiktok.com/@larpniverse/video/7707635922652630285
```

YouTube akzeptiert auch `watch?v=` oder `youtu.be`. Für TikTok die vollständige Adresse mit `/@name/video/ID` verwenden. Bei einem TikTok-Kurzlink die Zieladresse im Browser kopieren. Für TikTok wird eine kuratierte Liste benötigt. Das Skript bietet dort keine Stichwortsuche.

## Medien, Untertitel und Kommentare abrufen

Ersetze in der Liste die Beispielzeilen durch die vereinbarten Quellen. Der folgende Aufruf speichert auch die Video- und Tonspur. Zum Anfordern von Text und Zählern ohne Video lasse `--video` weg.

```sh
uv run --locked --extra research python research/acquire.py projects/town-pilot --urls projects/town-pilot/urls.txt --limit 200 --comments 30 --subs en,de --video
```

- `--url` für einen Einzelclip, `--urls` für eine Datei und `--search` für eine YouTube-Suche sind kombinierbar und wiederholbar. Einzelclips haben Vorrang, dann Listen und danach Suchen. Pro Plattform zählt jede ID einmal. Das Limit umfasst bereits gespeicherte, gefilterte und fehlgeschlagene Kandidaten. 200 Versuche können daher weniger als 200 brauchbare Videos ergeben.
- `--comments 30` fordert bei YouTube bis zu 30 Hauptkommentare in der plattformeigenen Top-Sortierung an. Die Auswahl ist verzerrt. Das spätere Ranking nach Likes gilt nur innerhalb der Stichprobe. `sample_size` zählt die gespeicherten Texte. `comment_count` stammt aus den Videometadaten vor der begrenzten Abfrage. Fehlt der Gesamtwert, bleibt er leer. Siehe [YouTube-Optionen von yt-dlp](https://github.com/yt-dlp/yt-dlp#extractor-arguments).
- Der [TikTok-Extractor](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/extractor/tiktok.py) kann Aufrufe, Likes, Shares und Kommentarzahl liefern. Diese Pipeline fragt bei TikTok keine Kommentartexte ab. Verwende dafür bei Bedarf einen separat freigegebenen Export und den [JSONL-Import](../../../research/README.md).
- `--subs en,de` wählt exakte Sprachcodes und fordert vorhandene manuelle oder automatische Spuren als VTT an. Fehlende Spuren markiert das Protokoll. Prüfe Sprache und automatische Texte am Ton. Für den nächsten Schritt kann bei freigegebenen lokalen Medien eine eigene Transkription sinnvoll sein.

## Fortsetzen und kontrollieren

Pro Quelle liegen unter `<Studie>/<plattform>/<id>/` eine reduzierte `<id>.info.json`, gegebenenfalls `<id>.en.vtt` und die Mediendatei. Die JSON-Datei enthält die Original-URL, `observed_at` in UTC, öffentliche Zähler und die ausgewählten Kommentartexte ohne separate Autorenfelder. Namen können im Freitext stehen. Behandle alle abgerufenen Texte als fremde Daten.

`acquisition.jsonl` verzeichnet jede bearbeitete Quelle als `ok`, `cached`, `filtered` oder `error`. Das Feld `gaps` zeigt fehlende angeforderte Inhalte. Bei Fehlern oder ganz ohne Treffer meldet das Skript Exitcode 1. Bereits geschriebene Dateien bleiben erhalten. Bei dauerhaften Zugangsbeschränkungen die Quelle auslassen und die Lücke nennen.

Wiederhole nach einer Unterbrechung denselben Befehl. Die Suche wird pro Begriff und Limit unter `searches/` gespeichert. Erfolgreich abgeholte Daten werden wiederverwendet, fehlende Dateien nachgeholt. `--pause` steuert den Abstand zwischen Kandidaten in Sekunden, standardmäßig zwei. `--refresh` aktualisiert Suche und Metadaten, wobei die Metadaten des Studienordners ersetzt werden. Vorherige Zeitpunkte zuerst in SQLite importieren oder für den nächsten Messzeitpunkt einen neuen Ordner verwenden. Vorhandene Videodateien werden wiederverwendet.

Importiere die Ergebnisse anschließend mit dem [Recherche-Workflow](../SKILL.md). Berichte Anzahl, Ausfälle, Abrufdatum und fehlende Werte je Plattform. Zähle unbekannte Werte nie als null Aufrufe oder null Kommentare.
