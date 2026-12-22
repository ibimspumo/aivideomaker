---
name: rendering
description: Rendere lokale 3D-Szenen mit der C++-Engine. Prüfe Licht, Schatten, PBR-Materialien, Partikel und die Ausgabequalität.
---

# Rendering

Für die Erstinstallation folge [SETUP.md](../../SETUP.md). Nutze für das Video die [Werkzeugkarte](../../formats/roblox-in-this-town/TOOLS.md) des Formats. Die Einstellungen, Beispielbefehle und Grenzen stehen in der [Engine-Referenz](references/engine.md).

1. Prüfe Kamera und Pose zuerst mit `--look draft`. Vergleiche bei Licht und PBR dieselbe Marke mit `high`. Ohne Angabe ist `high` aktiv. Wähle `legacy` nur auf ausdrücklichen Wunsch.
2. Bestimme Schattenrichtung und Aufhellung. Gib Stoff, Glas, Metall, Asphalt und Wasser eigene Materialien. Setze Lampenschatten zuerst an den Lichtern ein, die für die Handlung entscheidend sind.
3. Ergänze bei Bedarf [Partikel](references/particles.md) mit reproduzierbarer Bewegung. Kontrolliere Bodenkontakt, Sicht auf die Gesichter und Reflexionen in Bewegung.
4. Versioniere geänderte Ausgaben mit `-o`. Der [Versuch zum Laufzyklus](references/runner.md) ist nur für die Weiterentwicklung des Rigs relevant.
