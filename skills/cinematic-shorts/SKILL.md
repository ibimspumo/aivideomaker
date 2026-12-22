---
name: cinematic-shorts
description: Entwickle und rendere kurze vertikale 3D-Komödien mit eigenen runden Figuren, Nahaufnahmen, kleinen Alltagsrequisiten und überraschenden Reaktionen. Geeignet für Dialoge, Erklärsketche und fantastische Was-wäre-wenn-Szenen.
---

# Cinematic Shorts

Nutze die [Schnittregie](references/pacing.md) und die [gemeinsame Produktionsabnahme](../production/SKILL.md).

Lies das lokale Profil und das Briefing im Projekt. Kläre offene Punkte gebündelt über das Fragentool. Dazu gehören die Idee, freie Story oder Werbung, Dauer, Sprache für Stimme und Schrift, Tonquelle und gewünschte Abgabe. Bei Werbung kommen Ziel, verfügbares Material und Handlungsaufforderung hinzu. Halte Antworten im lokalen Projekt fest. Arbeite ohne Uploads, fremde Filmteile oder kostenpflichtige Aufrufe, sofern dafür kein Auftrag vorliegt.

## Regie

1. Prüfe [Beobachtungen und Gegenbeispiele](references/study.md) und suche in der lokalen Sammlung nach einem passenden Moment. Lege fest, welche Figur etwas will und welcher kleine Gegenstand den Plan stört. Gestalte eigene Figuren mit klar unterschiedlicher Silhouette, Farbe und Geste.
2. Zeige das Vorhaben sofort. Bei einer Alltagskomödie kann ein vertrauter Gegenstand plötzlich reagieren. Bei einem Vergleich bleibt das Prüfobjekt gleich und jeder Versuch bekommt eine neue sichtbare Folge. Bei Werbung muss die Verwendung des Produkts den Konflikt nachvollziehbar verändern.
3. Plane eine Zweieraufnahme, ein Detail, die unmittelbare Reaktion und das Ergebnis. Gib Augen, Händen und Requisiten getrennte Bildflächen. Ein Wechsel der Blickrichtung kündigt die nächste Einstellung an. Zeige eine zweite Bedeutung desselben Gegenstands im Schlussbild. Eine Zuschauerwahl braucht zwei konkrete Folgen.
4. Beleuchte die Gesichter weich von schräg vorne und trenne dunkle Haare durch eine helle Kante vom Hintergrund. Reserviere Funken und kurz aufleuchtende Lampen für den Auslöser. Schreibe pro Einblendung eine knappe Sinneinheit. Hebe nur das Wort hervor, auf das die Figur reagiert.
5. Lege Sprechfenster vor dem Mundspiel fest. Prüfe Gesicht, Requisite und Pointe auch ohne Ton. Die [Demo](../../formats/cinematic-shorts/demo/edit.json) benutzt selbst erzeugte Signaltöne. Eigene lokale Tonmischungen sind möglich.

## Produzieren

Befehle ab Repo-Stamm. Die [Werkzeugkarte](references/production.md) erklärt das Szenenskript, die Kamera, eigene Tonspuren und die Abnahme. Ein neues Projekt enthält ausführbaren Python-Code. Öffne nur vertrauenswürdige Projekte.

```sh
uv run --locked research.py --concept cinematic-shorts find callback
uv run --locked video.py cinematic-shorts new projects/backstube
uv run --locked video.py cinematic-shorts still projects/backstube --look draft --start 3.8 --width 360 -o projects/backstube/probe.png
uv run --locked video.py cinematic-shorts still projects/backstube --start 3.8 --width 360 -o projects/backstube/licht.png
uv run --locked video.py cinematic-shorts render projects/backstube --width 1080 -o projects/backstube/v1.mp4
```

Bearbeite die Projektkopie. Vergleiche identische Zeitpunkte mit `draft` und `high`. Prüfe den fertigen Film einschließlich der Übergänge im Hochformat und liefere den vereinbarten Ausschnitt oder die komplette Fassung mit lokalem Pfad. Nenne fehlende Sprachaufnahmen und sonstige Grenzen.

## Stimme und Pausen

Wähle die Sprechweise anhand der Szene. Die zwei deutschen [Erzählungen](https://www.tiktok.com/@babytoni01/video/7720604961586810145) [mit Komplizen](https://www.tiktok.com/@babytoni01/video/7721721963286252833) kommen auf 3,61 und 3,62 erkannte Wörter je Sekunde. Bei 44 s im ersten Clip und 14 s im zweiten folgt der Nachsatz nach kurzen parallelen Aussagen. Nutze `deadpan` als erwachsene, trockene Erzählerstimme. Die [englische Vergleichsfolge](https://www.tiktok.com/@marvel.whatifs/video/7721864039374064910) liegt bei 2,25 mit tiefer Stimme und hörbarer Pause vor dem Namen. Teste `comparison`. Im [deutschen Familiengespräch](https://www.tiktok.com/@fahrschul.guide/video/7719990114914520353) mit 2,35 wechseln nach Musik eine tiefe Frage und eine höhere zögernde Antwort. Plane getrennte Takes mit `witness` und `reply`.

Prüfe `uv run --locked research.py --concept cinematic-shorts voices` und die [Stimmenauswahl, Messgrenzen und Montage](../text-to-speech/references/casting.md). Alle Tempoangaben schließen die gesamte Laufzeit ein.
