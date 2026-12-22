---
name: text-to-speech
description: Verbinde ElevenLabs für lokale Sprecheraufnahmen und Geräusche. Verwende freigegebene Takes mit dem gemeinsamen Tonmischer.
---

# ElevenLabs

Für die Verbindung folge [Konto und Zugang](references/installation.md). Die lokale [Anbindung](../../tools/eleven.py) liest die Konfiguration selbst. Der Nutzer braucht weder eine Entwicklerkonsole noch Node.js. Die [SDK-Beispiele](references/sdk.md) sind nur für Erweiterungen gedacht.

Lies vor der Besetzung die [Formatprofile, Messgrenzen und Dialogmontage](references/casting.md). Prüfe `uv run --locked tools/eleven.py profiles` lokal.

## Erst bei einem Produktionsauftrag

1. Prüfe vorhandene Aufnahmen und frage nur nach fehlenden Angaben zu Sprache, Sprecher und Umfang. Mit `uv run --locked tools/eleven.py voices` findest du nach dem Verbinden Stimmen und IDs. Nutze eine verfügbare, vom Nutzer gewünschte Stimme. Für schnelle englische Folgen ist Liam eine mögliche Wahl, sofern verfügbar.
2. Lege nur den freigegebenen Sprechtext oder eine kurze Geräuschbeschreibung als UTF-8-Text im Projekt ab. Erkläre vor dem ersten kostenpflichtigen Aufruf, dass das Generieren Guthaben verbraucht. Nutze die folgenden Befehle ausschließlich mit passender Freigabe und ersetze die Beispielwerte. Während des Setups ist keine Generierung vorgesehen.

```sh
uv run --locked tools/eleven.py speak projects/folge/text.txt projects/folge/voice.mp3 --voice STIMMEN_ID --spend-credits
uv run --locked tools/eleven.py effect projects/folge/skid.txt projects/folge/skid.mp3 --spend-credits
```

3. Höre die Ausgabe an. Bewahre freigegebene Takes auf. Bei Blockformaten setze `sound.voice` auf `voice.mp3` und den Geräusch-Cue etwa auf `[45, "skid.mp3", -8]`. Passe Wortzeiten nach jedem Schnitt an und verwende die [Tonregie](../sound-design/SKILL.md). Für einen neuen Take einen neuen Dateinamen wählen.

Die Anbindung verwendet die offiziellen Endpunkte für [Stimmen](https://elevenlabs.io/docs/api-reference/voices/search), [Sprache](https://elevenlabs.io/docs/api-reference/text-to-speech/convert) und [Geräusche](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert).
