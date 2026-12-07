# TRC-AI

Persönliches, lokal betriebenes Assistenzsystem für Home Assistant OS. Der Entwicklungsstand 0.3.0 enthält die Dokumentenverarbeitung und Wissensdatenbank mit PostgreSQL und Qdrant, das Control Center und die kompatible HTTP-Schnittstelle für n8n. [Netzwerkoptionen und Dienstprofile](docs/NETWORK.md) werden im Control Center verwaltet.

- [TRC Intelligence](docs/CHAT_SYSTEM.md)
- [Upgrade auf 0.3.0](docs/UPGRADE.md)
- [Installation auf HAOS und lokaler Test](docs/INSTALLATION.md)
- [Implementierte Funktionen und Status](docs/FEATURES.md)
- [Wissensdatenbank einrichten](docs/KNOWLEDGE.md)
- [Backend-API](docs/BACKEND_API.md)
- [Architektur](docs/ARCHITECTURE.md)
- [API-Vertrag für n8n](contracts/workflow-contract.md)
- [Testergebnisse](docs/TEST_REPORT.md)
- [Fortsetzung der Entwicklung](docs/DEVELOPMENT_STATUS.md)

## Portable Sicherungen

Der Menüpunkt **Verwaltung → Backup & Wiederherstellung** führt durch Export, Prüfung, selektiven Restore und die Übernahme zwischen Stable und DEV. [Backup und Wiederherstellung](docs/BACKUP_RESTORE.md)
