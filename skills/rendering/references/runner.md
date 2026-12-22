# C++-Versuch mit dem vorhandenen Läufer

Der [Vergleich von Jad M.H](https://www.youtube.com/watch?v=6DOYYY76xL4&t=323s) trennt Vorbereitung und Ausgabe. [Ab 6:30](https://www.youtube.com/watch?v=6DOYYY76xL4&t=390s) empfiehlt er Blender für reine Animationen und zeigt C++ als schnellen Entwurf vor einer weiteren Videogenerierung. Für dieses Repo entsteht bereits das fertige Bild aus Code auf der GPU.

## Was hier getestet wird

[runner.cpp](../../../experiments/cpp/runner.cpp) berechnet Laufphase, Hüftbewegung und Gelenkhierarchie. Die sechs lokalen 4×4-Matrizen liefern Position und Rotation für Oberkörper, Kopf, zwei Arme und zwei Beine. [compare.py](../../../experiments/cpp/compare.py) verbindet sie mit den vorhandenen Meshes, Haaren, Gesichtern, Ärmeln und Hosen. Python kontrolliert die Szene, die bestehenden OpenGL-Shader berechnen Beleuchtung und Pixel. Dieser Versuch ist unabhängig vom [C++-Produktionsrenderer](engine.md).

Windows x64 mit Visual Studio Build Tools, MSVC und Windows SDK

```powershell
.\experiments\cpp\build.cmd
uv run --locked python experiments/cpp/compare.py
```

Für Linux mit g++ im Repo-Stamm, passendem OpenGL-Kontext und denselben Python-Abhängigkeiten

```sh
mkdir -p output/cpp
g++ -std=c++17 -O2 -shared -fPIC experiments/cpp/runner.cpp -o output/cpp/runner.so
uv run --locked python experiments/cpp/compare.py
```

Geprüft wurde Windows. Die Datei `output/cpp/poses.png` zeigt oben die bisherigen Posen und unten die C++-Variante. `output/cpp/results.json` enthält den größten Matrixfehler über 120 Posen, den mittleren absoluten Farbfehler je Bildpaar auf einer Skala von 0 bis 255 und die Zeit für den Aufbau einer Figur. Fünf Durchläufe, Median pro Figur, ohne GPU und Videoexport. Zeitwerte sind rechnerabhängig. Getestet ist der Laufzyklus des Helden mit festem Gesicht. Die Python-Fassung verwaltet zusätzlich Regiemetadaten.

Bei einem Wechsel des Renderers müssten Geometrie, Materialparameter, Texturatlas, Kamera, Licht und Shader als Schnittstelle erhalten bleiben. Die vorhandenen starren Gelenke lassen sich direkt als lokale Matrizen auswerten. Gesichtsausdrücke wechseln Texturen. Für neue sichtbare Qualität zuerst Schatten, Materialmodell, Kantenglättung und Licht im selben Motiv vergleichen. Eine weitere Portierung lohnt sich, wenn Messungen im vollständigen Film einen Engpass zeigen.
