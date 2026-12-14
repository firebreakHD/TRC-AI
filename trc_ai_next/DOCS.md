# TRC-AI DEV

Diese App verwendet ihr eigenes Ingress, ihren eigenen persistenten Speicher und eigene Zugangsdaten. Sie startet standardmäßig manuell. Lege für DEV eigene Datenquellen und Testzugänge an. Die dokumentierten Stable- und DEV-Schritte stehen in [Installation](https://github.com/firebreakHD/TRC-AI/blob/dev/docs/INSTALLATION.md).

Der DEV-Quellcode und sein eigener Store-Katalog liegen auf `https://github.com/firebreakHD/TRC-AI#dev`. Frühere Installationen verwenden teilweise den gemeinsamen Katalog `https://github.com/firebreakHD/TRC-AI#codex/backend-integration`; der Release-Workflow hält dessen DEV-Metadaten nach erfolgreicher Image-Veröffentlichung aktuell. Die separate Remote liegt ausschließlich unter `https://github.com/firebreakHD/TAU-Remote`.

Für ein Update im App-Store **⋮ → Nach Updates suchen** wählen und danach die vorhandene **TRC-AI DEV**-Installation öffnen. Die ursprüngliche Repository-Adresse einer bestehenden Installation beibehalten: Unterschiedliche Branch-URLs ergeben im Supervisor unterschiedliche Repository- und Add-on-Kennungen. Ein neu hinzugefügter Katalog übernimmt die vorhandenen Daten nicht automatisch.

Seit DEV 0.2.1 steht **Daily Briefing** im TRC-Menü. Die Einrichtung für Kalender, Aufgaben, Gmail und Ollama steht unter [Daily Briefing](https://github.com/firebreakHD/TRC-AI/blob/dev/docs/CONFIGURATION.md#daily-briefing-in-trc-ai-dev-021).
