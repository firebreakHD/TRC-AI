# Entwicklungsstand V3.0

Stand 2. Dezember 2026. `dev` enthält die Phase-B-Grundfunktion auf Basis von `v0.7.0`.

| Stand | Ergebnis |
| --- | --- |
| Implementiert | Fast, Intelligent und Agentic Path im normalen Chat-Aufruf. JARVIS und FRIDAY, profilgebundene Registry, serverseitige Policy, explizite Erinnerungen, TTL-Kontext, Hintergrundaufträge und Wiederanlauf. Die geerbte Obsidian-Integration bleibt nutzbar |
| Automatisiert getestet | Phase-B-API-Abnahme mit PostgreSQL, echte Datenimporte, neues Testwerkzeug, Zugriffsgrenzen, Workflow-Fixture und Container-Neustart nach persistiertem Checkpoint. Upgrade und Restore separat geprüft |
| Echte Dienste | PostgreSQL, Qdrant und CouchDB liefen im Docker-Test. Testbericht unterscheidet den Ollama-Protokoll-Test von lokalen Modellversuchen |
| Reale HAOS-Hardware | V3.0 enthält Bestandsbeobachtungen des Betreibers. Für Phase B stehen HAOS, produktive Assist-Pipeline, Zielhardware-Benchmarks und Installationsvarianten aus |
| Geplant | In Phase C bestehende Adapter vervollständigen, Dokumentauswertung nach Seiten und Abschnitten, dauerhaften Eingang und aussagekräftige Fehlerdiagnose ausbauen. Phasen D–G umfassen Paketierung, Migration, weitere Dienste, Feintuning und stabile Übernahme |

## Entwicklungsphasen

- **A · Analyse und Entwurf.** Repo- und Release-Basis identifiziert, Obsidian übernommen, Reuse- und Anforderungsmatrix, Migrationsvarianten, HAOS-Quellprüfung und Abnahme entworfen. Entscheidungsliste in ARCHITECTURE_DECISIONS.md.
- **B · Grundsystem.** Vertikale Kette ausgeführt. Hintergrundaufträge wiederholen bei Neustart keine bereits persistierten Werkzeugschritte. Modell und Datenzugriff werden separat geprüft. Der dokumentierte Altpfad übernimmt vorerst Anhänge, explizite Kompatibilitätsmodi und bestehende HA-Aktionen.
- **C · Nächster konkreter Auftrag.** Vorhandene Wissens-, Dokumenten-, HA- und Sprachadapter über den einheitlichen Vertrag vervollständigen. Die dokumentierte Fehlantwort auf die Frage nach dem letzten Dokumentabschnitt mit einem synthetischen Mietvertrag reproduzieren und korrigieren. Den vorhandenen Obsidian-Lesepfad erhalten. Die SMB-Analyse und Entscheidung zum erforderlichen Schreibrecht vor dem Eingangsordner abschließen.
- **D–G · Offen.** Getrennte App-Pakete und beide Datenmigrationen, weitere Integrationen, Performance-Feintuning und stabile Übernahme nach Abnahme.

## Offene Entscheidungen und technische Schulden

- Tatsächlich installierte HAOS-App-ID, Version, Store-URL und Supervisor-Version vor Migrations- und Paketabnahme bestätigen.
- Vor schreibfähigem SMB-Eingang getrennten Mount oder nötige Rechteerweiterung abstimmen. Der bestehende Watcher bleibt lesend.
- Die neue Engine veröffentlicht strukturierte Antworten nach der Quellenprüfung als Ganzes. Tokenweises Streaming und native Sprach-Wiedergabe der neuen Antworten stehen aus.
- Die beim Upgrade migrierten Chats des früheren Standardprofils werden in Phase B JARVIS zugeordnet. Die explizite Profil- und Besitzerzuordnung in beiden Migrationswegen folgt in Phase D.
- Main-README-Vorschlag enthält nur Dokumentation auf dem lokalen Branch `docs/main-readme-v3` (`88448b4`). Kein Merge und kein neues Release.
