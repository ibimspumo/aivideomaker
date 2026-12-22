---
name: rendering
description: Rendere lokale 3D-Szenen mit der C++-Engine. Prüfe Licht, Schatten, PBR-Materialien, Partikel und die Ausgabequalität.
---

# Rendering

Für die Erstinstallation folge [SETUP.md](../../SETUP.md). Nutze die Anleitung des gewählten 3D-Formats und prüfe seine Optionen mit `uv run --locked video.py <format> still --help`. Die [Engine-Referenz](references/engine.md) erklärt die gemeinsamen Einstellungen anhand der Town-CLI. Verfügbare Schalter und Zeiteinheiten hängen vom Format ab. Für 2D gilt der [Illustrations-Skill](../dread-archives/SKILL.md).

1. Prüfe Kamera und Pose zuerst mit `--look draft`. Vergleiche bei Licht und PBR dieselbe Marke mit `high`. Ohne Angabe ist `high` aktiv. Wähle `legacy` nur auf ausdrücklichen Wunsch.
2. Bestimme Schattenrichtung und Aufhellung. Gib Stoff, Glas, Metall, Asphalt und Wasser eigene Materialien. Setze Lampenschatten zuerst an den Lichtern ein, die für die Handlung entscheidend sind.
3. Ergänze bei Bedarf [Partikel](references/particles.md) mit reproduzierbarer Bewegung. Kontrolliere Bodenkontakt, Sicht auf die Gesichter und Reflexionen in Bewegung.
4. Versioniere geänderte Ausgaben mit `-o`. Der [Versuch zum Laufzyklus](references/runner.md) ist nur für die Weiterentwicklung des Rigs relevant.
