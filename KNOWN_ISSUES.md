# Bekannte Einschränkungen

Aktuelle TAU-/Remote- und Restore-Grenzen werden zusätzlich unter [Offene Punkte](docs/OPEN_ISSUES.md) und [Entwicklungsstand](DEVELOPMENT_STATUS.md) gepflegt. Dazu gehören die ausstehende tatsächliche HAOS-Netzwerkabnahme, der fehlende Dream-Worker und der noch nicht abgesicherte vollständige Rücksprung auf alte HAOS-Snapshots.

| Bereich | Befund | Abnahme |
| --- | --- | --- |
| Wissensabfrage | `grounded` in 0.7.0 prüft maximal drei wörtliche Zitate. Der vom Nutzer berichtete Seitenfehler bei der Frage nach dem letzten Abschnitt ist als Regression erfasst | X, Y, Z, AJ |
| Profile | `general` ist in 0.7.0 noch aktive Profil-ID und Default. Profil-Migration und Entfernung stehen aus | W |
| Intelligenz | Statische Regex-Routen, definierte Kombinationen und In-Memory-Aktionsbelege reichen für Registry, persistenten Agentic Path und Neustart-Sicherheit nicht aus | C, G, I, L, N |
| Watcher | Bestehendes `share:ro`. Die SMB-Datei bleibt an der Quelle. Der neue Eingangsmodus braucht einen abgestimmten Mount und beweisbare Behandlung bei parallelen SMB-Zugriffen | AA–AE, AH, AI |
| Installation | `main`, Tags und dokumentierter Backend-Store-Kanal haben verschiedene Rollen. Die beim Betreiber tatsächlich installierte App-ID und Quelle fehlen | O, Q, S, V |
| Datenmigration | SQLite-Chats besitzen in der geprüften Basis keine durchgängige Nutzerkennung. Profil- und Nutzerzuordnung sowie Feldmigration müssen vor Import explizit geprüft werden | O, S, W |
| Dienste | Vorhandene CI nutzt Modellprotokoll-Fixture und n8n 2.49.7. Reale Ollama-Tool-Calls, n8n 2.47.3 und Sprachhardware sind eigene Prüfungen | B, R, U, VOICE |
| Fehlerdiagnose | Legacy fasst mehrere Fehler in `Unavailable` und generischen Routenantworten zusammen | AG |
| Marktdaten | Die Berichte zu Goldpreis, übernommenen Symbolen und historischen Zeitreihen sind als Regressionen zu prüfen. Einige Alias-Sonderfälle existieren bereits | REG |
| Rechte | Rechteerweiterung und echte Installation zweier Varianten bleiben offen. Dev verwendet getrennte Berechtigungen und standardmäßig keine Produktivaktionen | Q, AH |
