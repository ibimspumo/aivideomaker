# Ein Format ergänzen

1. Lege unter `formats/<name>/` eine Werkzeugkarte, ein kleines Beispiel ohne private Medien und die nötigen Module ab. Gib Zeiten, Achsen, Dateiformate und die Grenzen der mitgelieferten Presets an.
2. Lege unter `skills/<name>/SKILL.md` den Einstieg mit Name und Beschreibung an. Verweise auf die Werkzeugkarte und lade lange Referenzen erst bei Bedarf. Ergänze die Auswahl in AGENTS.md und README.
3. Übernimm aus fertigen Folgen nur wiederverwendbare Teile. Notiere Quelle und Lizenz. Bei Feedback festhalten, was sichtbar oder hörbar schiefging und wie man die Korrektur überprüft.
4. Teste aus einer frischen Kopie ohne alte Projektordner. Die Tests für den ersten Schnitt laufen mit `uv run --locked python -m unittest discover -s tests`. Für den Grafiktest `uv run --locked town.py sheet --width 270` und für den Videotest `uv run --locked town.py render` ausführen. Für die Bildfolge in der README zunächst ein Projekt mit `town.py new` anlegen und die Vorlage unverändert rendern.
5. Vor einem Release Links, [Lizenzangaben](SOURCES.md) und die Dateiliste prüfen. Projektmedien, Kontodaten und lokale Ausgaben bleiben außerhalb von Git.
