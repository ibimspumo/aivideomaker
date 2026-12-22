# Recherchedaten für Videoformate

Für neue Daten nutze [study.py](../../../study.py) mit dem [Recherche-Skill](../SKILL.md). Der Workflow verbindet Beschaffung, SQLite, VTT-Import, optionale Spracherkennung und Bildwechselanalyse. Die Befehle unten sind für die direkte Arbeit mit SQLite und bestehenden Exporten gedacht. Das Hilfsprogramm `research.py info` ist für externe Dateien mit einem gemeinsamen Abrufzeitpunkt vorgesehen.

`uv run --locked research.py init` erzeugt die SQLite-Datenbank unter `projects/research.sqlite` und liest die kuratierten Quellen aller Formate ein. Sie läuft auch mit Python 3.11 ohne zusätzliche Pakete. Im Repo werden [Quelldaten je Format](../../../formats/roblox-in-this-town/research/references.jsonl) und [Schema](../../../research/schema.sql) versioniert. So bleiben Änderungen prüfbar und ein neuer Checkout enthält keine privaten Transkripte oder Kommentarsammlungen.

## Meme-Sounds finden

`uv run --locked research.py sounds` listet den [Soundkatalog](../../../research/sounds.jsonl). Filtere zum Beispiel mit `sounds kevin`, `sounds impact --limit 5` oder `sounds bremsen`. Jede Zeile enthält einen Button-Link, eine dauerhafte ID, den Moment und einen Einsatzvorschlag. Die Tabelle `sounds` bleibt getrennt von den Videoquellen. Verwende die ID direkt in der [Tonspur](../../sound-design/references/mix.md).

## Ein Beispiel finden

```sh
uv run --locked research.py list
uv run --locked research.py find Goldfisch
uv run --locked research.py find cta
uv run --locked research.py find "switch" --limit 5
```

Der erste Aufruf legt die Datenbank bei Bedarf an. Die Suche liefert Quelle, URL, Typ und Zeitpunkt in Sekunden. Verwende etwa den frühen Hinweis bei 10,03 s und seine Rückkehr bei 68,97 s im [TikTok-Beispiel](https://www.tiktok.com/@larpniverse/video/7707635922652630285) als Beleg für einen erzählerischen Aufbau. Erfinde für die neue Geschichte ein eigenes Detail.

## Quellen und Grenzen

Die erste Sammlung basiert auf der Recherche vom 20. Dezember 2026 für drei Produktionen. Zwei Fassungen desselben Creators zählen als separate Posts. Eine zusätzliche Tondatei zum selben YouTube-Video zählt einmal.

- Vier Videodateien liefern 250 visuell geprüfte Einstellungen aus dem früheren Schnittprotokoll. Die Zeitwerte sind aus Quellframes und Framerate berechnet. Beim TikTok endet das Protokoll vor der Schwarzblende.
- Drei weitere Quellen sind Audioreferenzen. Für alle sieben gibt es Sprechfenster mit Wörtern pro Sekunde, integrierte Lautheit in LUFS und Spitzenpegel in dBTP. Bei den Audioreferenzen ist die Laufzeit die Länge der Tonspur. Vergleiche Sprechproben nur bei vergleichbaren Fenstern.
- Sechs YouTube-Aufrufzahlen stammen aus damaligen yt-dlp-Ausgaben in T3. Die UTC-Zeit ist die protokollierte Abfragezeit. Titel sind um Hashtags und störende Zeichen bereinigt. Für TikTok fehlen direkt gemessene Aufrufe und der gesicherte Originaltitel. Fehlende Angaben bleiben NULL. Für diese Sammlung lagen keine verlässlichen Ranglisten der Kommentare vor.
- Die lokale Arbeitskopie enthält zusätzlich drei automatisch erzeugte englische VTT-Spuren und vier lokale Whisper-Transkripte. Die Texte können Fehler enthalten. Für Zitate am Original prüfen. Bei den VTT-Dateien wurden wiederholte Zeilen entfernt und die letzten Zeiten auf die Medienlänge begrenzt.

## Originalvideos erneut untersuchen

Jeder Eintrag in `videos` enthält die Originalseite in `url`. Für yt-dlp kommt sie aus `webpage_url`. Verwende bei eigenen Importen den dauerhaften Videolink ohne Tracking, Zugangsdaten oder zeitlich befristete Stream-Parameter. Sowohl `list` als auch `find` geben die URL zurück. Ein erneuter Import derselben Plattform-ID erhält den ersten Link. Ob die Quelle noch öffentlich erreichbar ist, zeigt erst der erneute Abruf.

Mit `urls` erhältst du pro Konzept eine deduplizierte Liste. Ohne `-o` erscheinen die Links im Terminal. Für eine erneute Messung mit aktuellem Zeitstempel in einem neuen Studienordner genügen diese Befehle.

```sh
uv run --locked research.py --concept roblox-in-this-town urls -o projects/vergleich-02/quellen.txt
uv run --locked --extra research study.py projects/vergleich-02 --concept roblox-in-this-town -- --urls projects/vergleich-02/quellen.txt --limit 200 --comments 20 --subs en --refresh
```

Für eine neue Sichtung nur der beiden [Making-of-Videos](../../../research/rendering.jsonl) nutze `--concept rendering`. Mit `uv run --locked research.py --concept rendering find lighting` findest du die überprüften Stellen zur Lichtsetzung. Für die erneute Bildanalyse einer einzelnen Quelle nutze den Link mit `--url` und bei Bedarf `--video` gemäß der [Anleitung](acquisition.md).

## Neue Studie importieren

Sammle nur für den Auftrag freigegebene Quellen. Lege Downloads, Metadaten und Texte unter `projects/<studie>/` ab. Verwende für einen Stapel das echte Abrufdatum mit Zeitzone. Für 200 Quellen funktioniert derselbe Ordnerimport wie für eine einzelne Datei.

```sh
uv run --locked research.py --concept roblox-in-this-town info projects/studie --at 2026-12-20T13:34:12Z --top 5
```

`info` liest lokale `*.info.json` von yt-dlp rekursiv. Er speichert Titel, Kanal, URL, Veröffentlichungsdatum, Laufzeit und vorhandene Zähler. Die Kommentarreihenfolge beruht auf Likes innerhalb der vorliegenden Auswahl. Der Import übernimmt keine Nutzernamen der Kommentierenden. Mit `--top 0` entfallen die Texte. Der Befehl lädt keine Videos herunter. Die Zeiten im Beispiel sind nur Muster.

Für eigene Analysen und Transkripte nutze `uv run --locked research.py --concept roblox-in-this-town import projects/studie/analyse.jsonl`. Pro Zeile steht ein Objekt. Dieses fiktive Beispiel zeigt die optionalen Felder.

```json
{"platform":"example","id":"demo","url":"https://example.org/demo","title":"Der letzte Bus","creator":"Demo","duration":48,"source":"Eigene Sichtung","metrics":[{"at":"2026-12-20T12:00:00Z","views":123,"likes":7,"comment_count":2}],"events":[{"kind":"hook","start":0.4,"end":1.5,"text":"Der Bus fährt rückwärts."}],"transcripts":[{"lang":"de","source":"Eigene Aufnahme","segments":[{"start":0,"end":2,"text":"Der Bus ist wieder da."}]}],"comments":[{"at":"2026-12-20T12:00:00Z","rank":1,"text":"Warum rückwärts?","likes":3}]}
```

Die Kombination aus Plattform und Video-ID verhindert doppelte Videos. Ein Video darf mehreren Konzepten angehören. Neue Messzeitpunkte erhalten die Historie. Derselbe Zeitpunkt aktualisiert die Messung. Importiere je Sprache und Transkriptquelle immer die vollständige Spur, je Kommentarzeitpunkt die komplette Auswahl. `init` liest die kuratierten Zeilen erneut ein. Lokale Zusatzdaten bleiben erhalten. Nur eigene Notizen, belegte Messwerte und Quellen nach bewusster Prüfung in `formats/<name>/research/*.jsonl` übernehmen.

## Von Beobachtungen zu Ideen

1. Definiere vor der Sammlung Konzept, Plattform, Zeitraum und Vergleichsgruppe. Nimm auch weniger erfolgreiche Posts auf. Halte fehlende Daten von echten Nullen getrennt.
2. Erfasse Hook, Regel, erste sichtbare Ausnahme, Wechsel, Setup, Pointe und CTA als einzelne Ereignisse. Verknüpfe sie mit einer Zeitmarke und einer knappen Beobachtung. Nutze `shot` für Einstellungen, `speech` mit `value` für Wörter pro Sekunde.
3. Vergleiche Reichweite nur bei ähnlichem Videoalter, Kanal und Plattform. Berichte Stichprobengröße und Ausnahmen. Aufrufe allein verraten weder Zuschauerbindung noch Ursache. Kommentare können eine Idee für den nächsten Test liefern.
4. Gib beim Skriptvorschlag Beleg, Interpretation und neue Idee getrennt an. Leite daraus einen überprüfbaren Unterschied für den nächsten Schnitt ab.

Für eigene SQLite-Abfragen verknüpft `latest` jedes Video mit der jüngsten Messung, `evidence` vereint Titel, Beobachtungen, Transkriptsegmente und Kommentare.

```sql
SELECT l.title, l.url, l.views, l.at, e.start, e.text
FROM latest l JOIN concepts c USING(video) JOIN events e USING(video)
WHERE c.concept = 'roblox-in-this-town' AND e.kind = 'hook'
ORDER BY l.views DESC;
```

## Stimmen, Tempo und Pausen

`uv run --locked research.py --concept character-drama voices` zeigt die Tabelle `voice_profiles` mit der Original-URL. Die [Messanleitung](../../text-to-speech/references/casting.md) erklärt die Auswertung und das lokale Format. Pro Quelle enthält das optionale Objekt `voice` mindestens `source` und `seconds`. Ergänze `lang`, `speech_share`, `first_speech`, `pauses`, `median_pause`, `words`, `wps` und die selbst formulierte Hörnotiz `direction` nur bei vorliegendem Beleg. Für Musik ohne Sprachtranskription gehören keine Wortzahlen oder Sprechpausen ins Profil.
