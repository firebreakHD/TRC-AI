<p align="center"><img src="trc_ai/logo.png" alt="TRC-AI" width="260"></p>

# TRC-AI

TRC-AI ist eine lokal betriebene Assistenzplattform für Home Assistant. Sie verbindet Chat und Sprache mit Dokumenten, Smart Home, Marktdaten und vorhandenen Automatisierungen. Ziel ist eine schnelle, kontextbewusste Assistenz, die Werkzeuge auswählt, Quellen zusammenführt und freigegebene Aufgaben nachvollziehbar erledigt.

## Installationsstand

| | TRC-AI (Stable-Kanal) | TRC-AI DEV |
| --- | --- | --- |
| Zweck | Bestehende Installation | Separat installierbare Entwicklungsvariante |
| Verfügbarer Stand | **v0.7.0** als GitHub-Prerelease | **0.3.0** als [DEV-Prerelease](https://github.com/firebreakHD/TRC-AI/releases/tag/next-v0.3.0) veröffentlicht |
| Slug | `trc_ai` | `trc_ai_next` |
| Store-Kanal | `#codex/backend-integration` laut aktueller Anleitung | `#codex/backend-integration` |
| HA-Integration | `trc_conversation` | Eigene Conversation-Identität geplant |
| Prüfevidenz | AMD64-CI mit Upgrade, Chromium, Core, PostgreSQL, Qdrant, CouchDB und Modell-Fixtures | Phase B, lokale Grundsystemprüfung und spätere HAOS-Abnahme |

Der aktuelle GitHub-Branch `main` entspricht `v0.1.0`. Der veröffentlichte App-Store-Stand `v0.7.0` liegt auf dem Backend-Kanal. Die tatsächlich nutzbare Updatequelle einer vorhandenen Installation richtet sich nach deren Supervisor-App-ID. [Release v0.7.0](https://github.com/firebreakHD/TRC-AI/releases/tag/v0.7.0) · [CI](https://github.com/firebreakHD/TRC-AI/actions/runs/46632566845)

## Was v0.7.0 enthält

- Webchat mit Verlauf, Anhängen, Wissensquellen, Tabellen und Kursdiagrammen.
- Dokumentverarbeitung mit PDF, OCR, DOCX, Markdown und Tabellenimport. PostgreSQL und Qdrant speichern und durchsuchen indexierte Inhalte.
- Lesende Obsidian-LiveSync-Anbindung an eine vorhandene CouchDB, einschließlich verschlüsselter Vaults und persistentem Spiegel.
- Bearer-geschützte n8n-Import-API, lokale Marktdaten und kompatible Workflow-Verträge.
- Optionale native Home-Assistant-Conversation-Integration, Ingress und Textdeltas für unterstützte Assist-Pipelines.

Der Entwicklungsstand enthält die gemeinsame Engine, JARVIS und FRIDAY, persönliche Erinnerungen und wiederaufnehmbare Hintergrundaufgaben. Dokumentauswertung nach Seiten und Abschnitten sowie der dauerhafte Dokumenteneingang folgen in den nächsten Phasen. Der veröffentlichte Stand verwendet noch regelbasiertes Routing und den bisherigen Dokumenten-Watcher. [Bekannte Einschränkungen](KNOWN_ISSUES.md)

## Zielarchitektur

~~~mermaid
flowchart LR
    Client[Webchat und HA Assist] --> Engine[Intelligence Engine]
    Engine --> Policy[Registry und Policy]
    Engine --> Context[Kontext und Gedächtnis]
    Engine --> Jobs[Persistente Aufträge]
    Jobs --> Policy
    Context --> Store[(PostgreSQL)]
    Policy --> HA[Home Assistant und freigegebene Dienste]
    Policy --> Knowledge[Dokumente, Obsidian und Marktdaten]
    Knowledge --> Store
    Knowledge --> Index[(Qdrant)]
~~~

JARVIS und FRIDAY teilen Engine und Wissensinfrastruktur und erhalten eigene Modell-, Stimm- und Berechtigungseinstellungen. Das Zielsystem ist ein Fujitsu G6012 mit Intel Core i5, 32 GB RAM, AMD64, HAOS und lokaler CPU-Inferenz. Vorhandene Installationen von Ollama, Whisper, Piper, n8n und CouchDB werden weiterverwendet.

## Installation und Konfiguration

Stable und DEV verwenden **denselben Store-Eintrag** unter `https://github.com/firebreakHD/TRC-AI#codex/backend-integration`. Der Katalog enthält beide Apps, und das AMD64-Image von DEV ist öffentlich abrufbar. Die Vor-Ort-Abnahme bleibt offen. [Anleitung für beide Apps](docs/INSTALLATION.md) · [Release-Prozess](RELEASE_PROCESS.md)


1. Für **v0.7.0** in Home Assistant **Einstellungen → Apps → App-Store → Repositories** öffnen. Bei einer Neuinstallation den dokumentierten Kanal hinzufügen. Bei einem bestehenden System den vorhandenen Store-Eintrag beibehalten.
2. App installieren und über den Sidebar-Eintrag öffnen. Im Control Center das vorhandene Ollama konfigurieren. Je nach Zugriffspfad die vorgesehenen Rollen und separaten Zugangsdaten einrichten.
3. Bei Bedarf die optionale Conversation-Integration installieren und in einer selbst gewählten Assist-Pipeline nutzen. Vorhandene Whisper- und Piper-Dienste bleiben zuständig.
4. Eine externe Quelle erst nach Prüfung ihrer Adresse, Rechte und vorgesehenen Schreibwirkung verbinden. Host-Portfreigaben sind standardmäßig aus.

[Installation v0.7.0](docs/INSTALLATION.md) · [Vorhandener Store-Kanal](https://github.com/firebreakHD/TRC-AI/tree/codex/backend-integration) · [Assist](docs/HA_CONVERSATION.md) · [Konfiguration](docs/CONFIGURATION.md) · [Obsidian](docs/OBSIDIAN_INTEGRATION.md) · [n8n](docs/N8N_INTEGRATION.md)

## Update, Migration und Rollback

Vor einem Update ein kaltes App-Backup erstellen. Die bestehende Repo-Adresse und App-ID behalten. Nach dem Update Datenbank, Chat, Dokumentzugriff und aktive Integrationen prüfen. Bei einem Fehlschlag den vorherigen App-Stand und die dazugehörige Sicherung gemeinsam wiederherstellen. Externe `/share`-Dateien separat sichern.

Für Next sind zwei getrennte Wege vorgesehen. Die Dev-Kopie übernimmt Daten in eine eigene Installation. Das spätere stabile Upgrade soll unter der bestehenden App-ID laufen und kompatible Konfigurationen, Daten und Anbindungen bewahren. Der neue Migrationsassistent und die Produktivmigration sind noch ausstehend. [Upgrade v0.7.0](docs/UPGRADE.md) · [Backup und Restore](docs/BACKUP_RESTORE.md) · [Migrationsentwurf](MIGRATION.md)

## Entwicklung

`dev` ist der Entwicklungsbranch. `main` wird erst nach ausdrücklicher Abnahme aktualisiert. Der Anwendungskern wird einmal entwickelt und für beide App-Identitäten paketiert. Bestehende Tags und produktive Kanäle bleiben erhalten.

[Projektvision](PROJECT_VISION.md) · [Architektur](ARCHITECTURE.md) · [Entscheidungen](ARCHITECTURE_DECISIONS.md) · [Anforderungsmatrix](REQUIREMENTS.md) · [Entwicklungsstand](DEVELOPMENT_STATUS.md) · [Wiederverwendung](REUSE_MATRIX.md) · [Abnahme](ACCEPTANCE_CRITERIA.md) · [Testbericht](TEST_REPORT.md) · [Release-Prozess](RELEASE_PROCESS.md)

## Portable Sicherungen

Der Menüpunkt **Verwaltung → Backup & Wiederherstellung** führt durch Export, Prüfung, selektiven Restore und die Übernahme zwischen Stable und DEV. [Backup und Wiederherstellung](docs/BACKUP_RESTORE.md)
