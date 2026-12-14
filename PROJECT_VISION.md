# TRC-AI Next

Eine deutschsprachige, lokale Assistenzplattform für Alltag, Smart Home, persönliches Wissen, Recherche und Automatisierung. Webchat, Home Assistant Assist, Sprache und Benachrichtigungen nutzen dieselbe Intelligence Engine und dieselben Berechtigungsregeln. Der spätere ausdrückliche Betreiberauftrag legt für DEV ausschließlich TAU als aktives Profil ohne Profilwechsel fest. Stable behält JARVIS und FRIDAY; historische Verläufe bleiben erhalten. Die Profile teilen Infrastruktur und können eigene Persönlichkeit, Stimme, Modelle, Werkzeuge, Gedächtniszugriffe und Autonomiegrenzen erhalten.

Die Plattform wählt verfügbare Fähigkeiten anhand der Anfrage, des Kontexts und der Berechtigungen. Sie kann Informationen aus mehreren Quellen prüfen, Ergebnisse verbinden und komplexe Aufträge über Neustarts hinweg fortsetzen. Sie informiert, schlägt Aktionen vor oder handelt innerhalb ausdrücklich erteilter Freigaben. Der Nutzer sieht Quellen, Status und bestätigungspflichtige Aktionen.

Zielhardware ist der Fujitsu G6012 mit Intel Core i5, AMD64, HAOS und lokaler CPU-Inferenz. Der tatsächliche RAM-Ausbau ist nicht bestätigt; frühere Angaben von 16 und 32 GiB werden durch gemessene bzw. konfigurierbare Werte ersetzt. Als Maßstab für normale Assistenz dienen reproduzierbare Messungen mit dem bestehenden Ollama-Modell und neuen Kandidaten bei vergleichbaren Aufgaben. Home Assistant, Minecraft, Ollama, Whisper, Piper, n8n, CouchDB, Obsidian LiveSync, Nextcloud, Talk, Samba und AdGuard bleiben eigenständig. Hermes und OpenClaw sind keine zusätzlichen Backends. Beeper bleibt zurückgestellt. Kostenpflichtige Modell- oder Dienstabonnements sind keine Betriebsanforderung.

Eine gemeinsame Codebasis im Repository `firebreakHD/TRC-AI`. `dev` dient der Entwicklung. `main` dient der stabilen Veröffentlichung nach ausdrücklicher Abnahme. Das stabile Paket behält die bestehende TRC-AI-Identität. Das Entwicklungspaket heißt TRC-AI DEV und erhält Slug `trc_ai_next`, Sidebar-Titel **TRC Next**, eigene Daten, eigene Paketidentität und eigene Grafik. Der erste Entwicklungstag lautet `next-v0.1.0`.

TAU Remote wird auf späteren ausdrücklichen Betreiberwunsch im eigenen Repository `firebreakHD/TAU-Remote` entwickelt und installiert. Sie ist eine administrative Fernbedienung mit zwei Tasten und eigener Update-Identität; Intelligence Engine und Wissensdatenbank bleiben ausschließlich in TRC-AI. Die [TAU-Zielarchitektur](docs/TAU_ARCHITECTURE.md) ergänzt Motivation, simulierte Zustände, Lernen, Autonomie, Selbstentwicklung, Ressourcenmanagement und geräteunabhängige Darstellung. Ihr vollständiger Umfang bleibt maßgeblich; der [Entwicklungsstand](DEVELOPMENT_STATUS.md) unterscheidet implementierte Pfade und offene Arbeit.

TRC wertet Dokumente anhand von Fragen natürlich und überprüfbar aus. Originale aus dem ausdrücklich konfigurierten Eingangsordner bleiben in TRC dauerhaft erhalten. Der Quelldatei darf erst nach überprüfter Indexierung eine Bereinigung folgen. Obsidian nutzt die bereits ausgelieferte LiveSync-Implementierung als lesende Wissensquelle derselben Engine.

## Entwicklungsphasen

| Phase | Ergebnis |
| --- | --- |
| A | Quellen- und Testprüfung, Wiederverwendungsmatrix, Anforderungen, Architekturverträge und abgestimmte Entscheidungen |
| B | Drei reale Ausführungspfade, Nutzer- und Profilkontext, Registry, Policy, Gedächtnis, persistente Jobs und eine durchgängige API-Ausführung |
| C | RAG, PostgreSQL, Qdrant, Marktdaten, Dokumente, n8n, Webchat, Home Assistant und Sprache. Obsidian nach Einwegprüfung |
| D | Getrennte HAOS-Installation, Dev-Kopie, Vorbereitung des stabilen Upgrades, Backup und Rollback |
| E | Google, Nextcloud, Recherche und weitere Fähigkeiten. Beeper bleibt zurückgestellt |
| F | Benchmarks, Optimierung und UI-Feintuning nach erfolgreicher Grundfunktion |
| G | Stabiles Upgrade nach Abnahme mit identischem Anwendungskern und erhaltener stabiler App-Identität |

Das gemeinsame Add-on-Repository bietet Stable und DEV im selben Store-Katalog. Daily Briefing ergänzt den Chat um eine persönliche Arbeitszentrale. Der gemeinsame Obsidian-Workspace bekommt begrenzte Schreibrechte für Gemeinsames und KI-Arbeitsdateien, getrennt von privaten Inhalten.
