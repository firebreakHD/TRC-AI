# Entwicklungsstand V3.0

Stand 2. Dezember 2026. Phase A dokumentiert die Zielarchitektur und den geprüften Ausgangspunkt. Die Umsetzung der neuen Laufzeit beginnt nach Abstimmung der wesentlichen Architekturentscheidungen.

| Stand | Ergebnis |
| --- | --- |
| Geplant | Gemeinsame Next-Laufzeit mit drei Pfaden, exakt zwei Assistenten, Registry, Policy, Kontext, Gedächtnis und persistenten Aufträgen. Danach Dokumentauswertung, getrennter Eingangsmodus, Adapter, Paketierung und beide Migrationswege |
| Implementiert | Phase-A-Dokumentation. Lokaler `dev` auf `v0.7.0` vorgezogen. Obsidian-Integration ist im geerbten Code enthalten. Keine neue Runtime-Implementierung in diesem Commit |
| Automatisiert getestet | Basis v0.7.0 einschließlich erfolgreichem lokalem Upgrade-, Obsidian- und Restore-Smoke sowie Dokumentprüfung. Next-Abnahmeszenarien A–AJ offen |
| Echte Dienste | Geerbte CI mit PostgreSQL, Qdrant, CouchDB, Core, Chromium und n8n. Lokal PostgreSQL, Qdrant und CouchDB im Docker-Smoke wiederholt. Ollama durch Protokoll-Fixture ersetzt. Evidenz im TEST_REPORT.md |
| Reale HAOS-Hardware | V3.0 nennt einen beobachteten Bestands-Watcher-Lauf und eine Einzelmessung der Modellzeit. App-Version und Installationskanal des Betreibers sind offen. Keine durchgeführte Next-Hardwareabnahme |
| Langfristige Eignung | Zielarchitektur vorgeschlagen. Abnahme setzt die funktionierende vertikale Kette, wiederaufnehmbare Aufträge, echte Dienstintegration und dokumentierte Migration voraus |

## Phasen

- **A · Analyse und Entwurf.** Repo- und Release-Basis identifiziert, Obsidian übernommen, Reuse- und Anforderungsmatrix, Varianten- und Migrationstrennung, HAOS-Quellprüfung und Abnahme entworfen. Entscheidungsliste in ARCHITECTURE_DECISIONS.md.
- **B · Grundsystem.** Nächster konkreter Auftrag nach Abstimmung ist die vertikale Kette über normale Chat-Einstiegspunkte mit Fast-, Intelligent- und persistentem Agentic-Pfad. Zwei Profile, Registrierung eines bisher unbekannten Tools, realer PostgreSQL-Jobzustand, Benutzer-/Tool-Policy, explizite Erinnerung und strukturierte Beobachtung. Deterministische Uhrzeit, autorisierte Datenabfrage und wiederaufnehmbarer mehrstufiger Auftrag sind geplante durchgängige Prüfpfade. Mindestens ein realer Modelladapter-Test wird getrennt ausgewiesen.
- **C–G · Offen.** Bestehende Fähigkeiten anbinden, Dokumentenqualität und Originalpersistenz beweisen, getrennt paketieren, beide Migrationen testen und erst nach Abnahme eine stabile Übernahme beantragen.

## Offene Entscheidungen

- Phase-B-Architektur aus ADR-02 und ADR-03 abstimmen.
- Tatsächlich installierte HAOS-App-ID, Version, Store-URL und Supervisor-Version vor Migrations- und Paketabnahme bestätigen.
- Vor schreibfähigem SMB-Eingang Strategie zum getrennten Mount oder Freigabe für `share:rw` klären. Der bestehende Watcher bleibt lesend.
- Main-README-Vorschlag enthält nur Dokumentation auf dem lokalen Branch `docs/main-readme-v3` (`88448b4`). Kein Merge und kein neues Release.
