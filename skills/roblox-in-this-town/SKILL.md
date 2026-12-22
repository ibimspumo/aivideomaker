---
name: roblox-in-this-town
description: Produziere vertikale In-this-town-Shorts mit eigenen Blockfiguren, wiederverwendbaren Aktionen, C++-Rendering, Meme-Sounddesign und optionalem Gameplay.
---

# In this town

Nutze die [Schnittregie](references/production.md) und die [gemeinsame Produktionsabnahme](../production/SKILL.md).

Arbeite im Repo mit der [Werkzeugkarte](../../formats/roblox-in-this-town/TOOLS.md). Die gemeinsame Quelle für Zeit, Posen, Untertitel und Geräusche ist `projects/<name>/edit.json`. Die Regie verwendet 30 Marken pro Sekunde, auch bei 60 fps. Die [C++-Engine](../rendering/references/engine.md) rendert standardmäßig in `high`. Roblox Studio wird nicht benötigt.

## Vor der ersten Pose

1. Übernimm bekannte Angaben aus Profil und Briefing. Kläre offene Fragen wie in [AGENTS.md](../../AGENTS.md). Nutze für neue Folgen `uv run --locked town.py new projects/<name>`. Verändere vorhandene Folgen im eigenen Projekt und bewahre freigegebene Exporte auf.
2. Suche in [SQLite](../video-research/references/database.md) nach Beispielen mit Zeitmarken. Nutze für neue Studien [Video-Recherche](../video-research/SKILL.md). Die [drei früheren Produktionen](references/production.md) zeigen, wie sich Tempo, Pause und Gegenschuss auf den Gag auswirken.
3. Zeige die absurde Regel im ersten Bild. Lass eine Figur die Ausnahme entdecken. Platziere einen frühen Hinweis, der in der Auflösung einen zweiten Sinn erhält. Für Werbung zeige erst den Gag und halte den CTA in der Handlung. Liefert der Nutzer eine andere Erzählform, folge ihr.
4. Plane [Ton und Memes](../sound-design/SKILL.md) bereits in der Schnittliste. Übernimm vorhandene Takes. Für neue Sprecher ist [ElevenLabs](../text-to-speech/SKILL.md) die erste Wahl nach Freigabe. Halte Zeitfenster für klare Reaktionen frei. Setze Wortzeiten in `captions` und die passenden Quellintervalle der sprechenden Figur in `speak`.

## Regie mit vorhandenen Bausteinen

5. Lies `uv run --locked town.py catalog`. Wähle eine Rolle, dann [Aktion, Blick und Mimik](../../formats/roblox-in-this-town/PERFORMANCE.md). Gib der Figur eine eigene Spur in `performances`. Tausche für eine andere Besetzung nur `model`. Füge weitere Schauspieler in `actors` hinzu. Baue einen Replay aus denselben Quellmarken. Nutze fertige Shots wie `reaction` oder `jump` für bereits passende Gags.
6. Nur fehlende Spezialaktionen gehören in `scenes.py`. Nutze Hand- und Kopfanker des Rigs und fertige Requisiten. Wenn eine Aktion in mehreren Folgen vorkommt, überführe sie samt Test in die gemeinsame Bibliothek. Halte Kundendaten und Einzelanfertigungen aus den Vorlagen heraus.
7. Lege eine deutliche Lichtrichtung und schwächere Aufhellung fest. [Lichtreferenz ab 6:50](https://www.youtube.com/watch?v=tLwUxViXynU&t=410s). Ein Stoffärmel, Metallknopf und eine Pfütze erhalten getrennte Materialien. Lass Asphalt matt. Halte [Partikel](../rendering/references/particles.md) von Gesichtern fern. Vergleiche die gleiche Marke zuerst in `draft`, dann in `high`.

## Kontrolle und Ausgabe

8. Prüfe den ersten kurzen Abschnitt als Bogen, dann in Bewegung. Achte auf Fußkontakt, Blickachsen, lesbare Silhouetten und den ersten Frame nach jedem Schnitt. Kontrolliere vor und nach Sprüngen und schnellen Gesichtswechseln auch halbe Marken im 60-fps-Export.
9. Mische die [Sound-IDs](../sound-design/references/mix.md) aus dem lokalen Katalog direkt mit `town.py render --fetch`. Verwende für reine Tonänderungen `sound.py --remix` mit dem unveränderten vollen Schnitt. Halte die Originalbuttons und generierten Takes lokal.
10. Prüfe die tatsächliche MP4 mit Bild, Sprache, Akzenten, Untertiteln, Loop und gegebenenfalls CTA. Berichte über fehlende Medien. Liefere die vereinbarte Fassung ohne automatisch etwas zu veröffentlichen.

## Stimme und Pausen

In sieben englischen Beispielen liegt der Median bei 2,60 erkannten Wörtern je Sekunde über die gesamte Laufzeit. Beim [Partyeinstieg](https://www.tiktok.com/@larpniverse/video/7707635922652630285) nimmt die schnelle Stimme zwischen etwa 2 und 4,5 s eine Pause für zwei Gruppen kurzer Rufe. Das höhere Tempo der drei früheren Werbefolgen ist eine eigene Variante. Starte mit `town`, sprich die Ausnahme in einem Zug, räume den Akzenten Platz ein und setze danach mit derselben Stimme fort.

Prüfe `uv run --locked research.py --concept roblox-in-this-town voices` und die [Stimmenauswahl, Messgrenzen und Montage](../text-to-speech/references/casting.md). Alle Tempoangaben schließen die gesamte Laufzeit ein.
