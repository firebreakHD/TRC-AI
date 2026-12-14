# Anforderungsmatrix V3.0

Die V3-Anforderungen bleiben als Grundlage erhalten. Der spätere TAU-Gesamtauftrag und seine noch offenen Erweiterungen sind in [TAU-Architektur](docs/TAU_ARCHITECTURE.md) und [aktuellem Entwicklungsstand](DEVELOPMENT_STATUS.md) ergänzt. Neuere ausdrückliche Betreiberentscheidungen gelten vorrangig: ausschließlich TAU als aktives DEV-Profil, separate Remote in `firebreakHD/TAU-Remote`, RAM unbekannt bzw. konfigurierbar statt vorausgesetzter 32 GiB. Eine bestandene DEV-Fehlerkorrektur erfüllt nicht automatisch die gesamte V3-/TAU-Matrix.

Die Matrix enthält den vollständigen Auftrag in seiner ursprünglichen Reihenfolge. Kennungen bestehen aus Abschnitt und Zeile innerhalb des Abschnitts. Wiederholungen bleiben für die Nachverfolgung erhalten. Die genannten Codepfade zeigen vorhandene Ansatzpunkte oder geplante Module. **Offen** bezeichnet den Implementierungsstand des Next-Ziels. Legacy-Evidenz steht zusätzlich in TEST_REPORT.md und REUSE_MATRIX.md. „Entwurf“ kennzeichnet Phase-A-Dokumentation. „Phase B · geprüft“ beschreibt die bestandene Grundsystemprüfung und lässt spätere Integrations- und HAOS-Abnahmen offen.

## 01 · Verbindlicher Gesamtauftrag

- **Komponente** Repository und Engine
- **Implementierungspfad** ARCHITECTURE.md
- **Phase und Abnahme** A–G · DOC, T
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-01-002 | Entwickle das bestehende TRC-AI zu einer vollständigen, schnellen, intelligenten, kontextbewussten, personalisierten und agentischen Assistenzplattform weiter. | Offen |
| V3-01-004 | Einziges Repository: | Offen |
| V3-01-006 | https://github.com/firebreakHD/TRC-AI | Offen |
| V3-01-008 | Dieser Auftrag ersetzt sämtliche vorherigen Master-Prompts und widersprüchlichen Einzelaufträge für TRC-AI Next. | Offen |
| V3-01-010 | Kein neues Repository erstellen. | Offen |
| V3-01-012 | Bereits begonnene und abgeschlossene Entwicklungsarbeit übernehmen, sofern sie für die vollständige Zielarchitektur geeignet ist. | Offen |
| V3-01-014 | Das bestehende TRC-AI enthält bereits zahlreiche funktionierende Komponenten. Diese dürfen nicht ohne technischen Grund neu entwickelt werden. | Offen |
| V3-01-016 | Das zentrale Problem der bisherigen Architektur ist, dass funktionierende Einzelkomponenten noch keine vollständige intelligente und agentische Assistenzplattform ergeben. | Offen |
| V3-01-018 | Die zentrale Intelligence Engine muss deshalb grundlegend neu konzipiert beziehungsweise entsprechend der nachfolgenden Anforderungen weiterentwickelt werden. | Offen |
| V3-01-020 | Die vollständige Projektvision hat immer Vorrang vor einzelnen Entwicklungsaufgaben. | Offen |
## 02 · Unveränderliches Endziel

- **Komponente** Assistenzplattform
- **Implementierungspfad** trc_ai/trc/intelligence/
- **Phase und Abnahme** B–F · A–N, R, AJ
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-02-002 | TRC-AI soll eine persönliche intelligente Assistenzplattform werden, welche unterschiedliche Systeme, Informationen, Werkzeuge, Erinnerungen und Automatisierungen miteinander verbindet. | Offen |
| V3-02-004 | Funktionale Orientierung: | Offen |
| V3-02-006 | - JARVIS und FRIDAY aus dem Marvel-Universum. | Offen |
| V3-02-007 | - Agentische Fähigkeiten des Hermes Agent. | Offen |
| V3-02-008 | - Benutzerfreundlichkeit moderner ChatGPT-Oberflächen. | Offen |
| V3-02-009 | - Übersichtliche Administration nach Apple-Designprinzipien. | Offen |
| V3-02-010 | - Native Integration in Home Assistant. | Offen |
| V3-02-012 | Hermes dient insbesondere als Referenz für: | Offen |
| V3-02-014 | - Dynamische Tool-Auswahl. | Offen |
| V3-02-015 | - Mehrstufige Aufgabenbearbeitung. | Offen |
| V3-02-016 | - Kombination unterschiedlicher Werkzeuge. | Offen |
| V3-02-017 | - Gedächtnis. | Offen |
| V3-02-018 | - Eigeninitiative. | Offen |
| V3-02-019 | - Kontextbewusstsein. | Offen |
| V3-02-020 | - Selbstständige Aufgabenausführung. | Offen |
| V3-02-021 | - Hintergrundaufgaben. | Offen |
| V3-02-023 | Die langsame Arbeitsweise von Hermes soll ausdrücklich nicht übernommen werden. | Offen |
| V3-02-025 | TRC muss selbstständig entscheiden können: | Offen |
| V3-02-027 | - Welche Informationen benötigt werden. | Offen |
| V3-02-028 | - Welche Werkzeuge verfügbar und geeignet sind. | Offen |
| V3-02-029 | - Welche Werkzeuge kombiniert werden müssen. | Offen |
| V3-02-030 | - Ob weitere Informationen erforderlich sind. | Offen |
| V3-02-031 | - Ob eine Aufgabe direkt beantwortet werden kann. | Offen |
| V3-02-032 | - Ob eine mehrstufige Planung erforderlich ist. | Offen |
| V3-02-033 | - Ob eine Aufgabe im Hintergrund ausgeführt werden soll. | Offen |
| V3-02-034 | - Ob zusätzliche Informationen für den Benutzer relevant sind. | Offen |
| V3-02-035 | - Ob eine Handlung vorgeschlagen oder selbstständig ausgeführt werden darf. | Offen |
| V3-02-036 | - Ob eine Rückfrage oder Bestätigung erforderlich ist. | Offen |
| V3-02-037 | - Ob ein alternativer Lösungsweg notwendig ist. | Offen |
| V3-02-039 | TRC darf nicht lediglich ein Chatbot mit fest programmierten Abfragerouten sein. | Offen |
| V3-02-041 | Diese Fähigkeiten sind zentraler Bestandteil der Zielarchitektur und keine optionalen späteren Erweiterungen. | Offen |
## 03 · Verbindliche Entwicklungsregeln

- **Komponente** Entwicklungsregeln
- **Implementierungspfad** AGENTS.md
- **Phase und Abnahme** A–G · DOC
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-03-002 | Bei allen Projekten und Entwicklungen gelten folgende verbindliche Regeln: | Entwurf |
| V3-03-004 | - Das ursprünglich vereinbarte Endziel hat immer Vorrang vor einzelnen Entwicklungsaufgaben. | Entwurf |
| V3-03-005 | - Vor der Umsetzung muss die Gesamtarchitektur für das vollständige Endprodukt berücksichtigt werden. | Entwurf |
| V3-03-006 | - MVP bedeutet vereinfachte Funktionsumsetzung, niemals eine eingeschränkte oder ungeeignete Grundarchitektur. | Entwurf |
| V3-03-007 | - Regelmäßig den tatsächlichen Entwicklungsstand mit dem ursprünglichen Endziel vergleichen. | Entwurf |
| V3-03-008 | - Fehlentwicklungen, Architekturprobleme, technische Schulden und spätere Einschränkungen frühzeitig und ausdrücklich ansprechen. | Entwurf |
| V3-03-009 | - Keine Zustimmung aus Gefälligkeit und keine unbegründeten Erfolgsmeldungen. | Entwurf |
| V3-03-010 | - Zwischen geplant, implementiert, getestet, funktionsfähig und langfristig geeignet unterscheiden. | Entwurf |
| V3-03-011 | - Ursprüngliche Anforderungen niemals stillschweigend reduzieren oder vergessen. | Entwurf |
| V3-03-012 | - Wesentliche Architekturentscheidungen und Abweichungen vor der Umsetzung abstimmen. | Entwurf |
| V3-03-013 | - Bestehenden Quellcode, Dokumentationen und tatsächliche Testergebnisse überprüfen. | Entwurf |
| V3-03-014 | - Zusammenhängende Gesamtsysteme entwickeln, statt isolierte Einzelfunktionen anzuhäufen. | Entwurf |
| V3-03-015 | - Grundfunktionen zuerst umsetzen, Feintuning später. | Entwurf |
| V3-03-016 | - Eigenständig auf bessere Lösungswege hinweisen. | Entwurf |
| V3-03-017 | - Bei längeren Projekten regelmäßig prüfen, ob die Entwicklung weiterhin auf dem richtigen Weg ist. | Entwurf |
| V3-03-019 | Das Fundament muss von Anfang an für das vollständige Endprodukt ausgelegt sein. | Entwurf |
| V3-03-021 | Eine funktionierende Einzelkomponente ist kein Beweis für eine geeignete Gesamtarchitektur. | Entwurf |
| V3-03-023 | Keine erneute grundlegende Fehlentwicklung durch kurzfristig bequeme Architekturentscheidungen. | Entwurf |
| V3-03-025 | Keine unnötige Perfektionierung einzelner Funktionen, solange die zusammenhängende Grundfunktion des Gesamtsystems noch fehlt. | Entwurf |
## 04 · Repository- und Branch-Strategie

- **Komponente** Branches und Quellbasis
- **Implementierungspfad** RELEASE_PROCESS.md
- **Phase und Abnahme** A, D, G · Q, S, T, RELEASE
- **Abhängigkeit / Einschränkung** Stabiler Kanal erst nach Abnahme
- **Vorhandene Evidenz** Git-Ref-Vergleich

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-04-002 | Verwende ausschließlich das bestehende Repository: | Offen |
| V3-04-004 | `firebreakHD/TRC-AI` | Offen |
| V3-04-006 | Langfristige Branch-Struktur: | Offen |
| V3-04-008 | - `main`: stabile Produktivversion. | Offen |
| V3-04-009 | - `dev`: zentrale Entwicklungs- und Testversion. | Offen |
| V3-04-011 | TRC-AI Next ist keine dauerhaft getrennte Produktvariante und kein eigenständiger Fork. | Offen |
| V3-04-013 | TRC-AI Next ist die separat installierbare Entwicklungsvariante des bestehenden TRC-AI. | Offen |
| V3-04-015 | Neue Funktionen werden ausschließlich einmal entwickelt. | Offen |
| V3-04-017 | Die gesamte Geschäftslogik muss auf einer gemeinsamen Codebasis beruhen. | Offen |
| V3-04-019 | Entwicklungsablauf: | Offen |
| V3-04-021 | 1. Neue Funktionen in `dev` entwickeln. | Offen |
| V3-04-022 | 2. Automatisierte Tests durchführen. | Offen |
| V3-04-023 | 3. Entwicklungsvariante auf HAOS installieren. | Offen |
| V3-04-024 | 4. Tatsächliche Funktion und Architektur prüfen. | Offen |
| V3-04-025 | 5. Fehler beheben. | Offen |
| V3-04-026 | 6. Nach ausdrücklicher Abnahme einen Pull Request von `dev` nach `main` vorbereiten. | Offen |
| V3-04-027 | 7. Stabile Produktivversion veröffentlichen. | Offen |
| V3-04-028 | 8. Weitere Entwicklungen wieder in `dev` durchführen. | Offen |
| V3-04-030 | Keine automatische Zusammenführung ungeprüfter Änderungen in `main`. | Offen |
| V3-04-032 | Keine dauerhafte doppelte Entwicklung. | Offen |
| V3-04-034 | Keine zwei unabhängigen Implementierungen derselben Funktion. | Offen |
| V3-04-036 | Keine manuelle Übertragung jeder einzelnen Funktion zwischen zwei Produkten. | Offen |
| V3-04-038 | Sicherheitskorrekturen für die stabile Version müssen anschließend auch in den Entwicklungsstand übernommen werden. | Offen |
| V3-04-040 | Vorhandene Branches und Releases nicht löschen. | Offen |
| V3-04-042 | Bereits vorhandene produktive Installationsquellen nicht unbeabsichtigt verändern. | Offen |
## 05 · Tatsächlichen Repository-Stand prüfen

- **Komponente** Bestandsanalyse
- **Implementierungspfad** REUSE_MATRIX.md
- **Phase und Abnahme** A · DOC, AF
- **Abhängigkeit / Einschränkung** Installierte Nutzer-Version offen
- **Vorhandene Evidenz** Git-Refs, Release- und CI-API

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-05-002 | Gehe nicht davon aus, dass `main` bereits sämtliche bisher entwickelten Funktionen enthält. | Entwurf |
| V3-05-004 | Analysiere: | Entwurf |
| V3-05-006 | - Alle relevanten Branches. | Entwurf |
| V3-05-007 | - Alle Releases und Tags. | Entwurf |
| V3-05-008 | - Die tatsächlich veröffentlichte und installierte Produktivversion. | Entwurf |
| V3-05-009 | - Noch nicht zusammengeführte Entwicklungsstände. | Entwurf |
| V3-05-010 | - Offene Pull Requests. | Entwurf |
| V3-05-011 | - Bereits begonnene TRC-AI-Next-Entwicklungen. | Entwurf |
| V3-05-012 | - Vorhandene Dokumentationen. | Entwurf |
| V3-05-013 | - Tatsächliche Tests und CI-Ergebnisse. | Entwurf |
| V3-05-014 | - Die zuletzt laufende Obsidian-Entwicklung. | Entwurf |
| V3-05-015 | - Vorhandene Sprach- und Home-Assistant-Verbesserungen. | Entwurf |
| V3-05-017 | Identifiziere den vollständigen, geeigneten Ausgangspunkt für `dev`. | Entwurf |
| V3-05-019 | Verwende nicht blind einen möglicherweise veralteten Main-Branch als Entwicklungsgrundlage. | Entwurf |
| V3-05-021 | Erhalte sämtliche bereits funktionierenden und relevanten Komponenten. | Entwurf |
| V3-05-023 | Falls die bisher installierte stabile Version aus einem anderen Branch stammt, dokumentiere dies und bereite eine nachvollziehbare Konsolidierungsstrategie vor. | Entwurf |
| V3-05-025 | Bei widersprüchlichen Entwicklungsständen: | Entwurf |
| V3-05-027 | - Unterschiede analysieren. | Entwurf |
| V3-05-028 | - Funktionierende Implementierungen identifizieren. | Entwurf |
| V3-05-029 | - Konflikte dokumentieren. | Entwurf |
| V3-05-030 | - Keine Anforderungen stillschweigend entfernen. | Entwurf |
| V3-05-032 | Falls der Obsidian-Auftrag inzwischen abgeschlossen wurde, dessen tatsächlichen Commit beziehungsweise Pull Request identifizieren und übernehmen. | Entwurf |
| V3-05-034 | Falls dieser noch läuft, die spätere Übernahme vorbereiten und keine parallele zweite Obsidian-Implementierung beginnen. | Entwurf |
## 06 · Verbindliche Projektdokumentation

- **Komponente** Projektdokumentation
- **Implementierungspfad** REQUIREMENTS.md
- **Phase und Abnahme** A–G · DOC, RELEASE
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-06-002 | Erstelle beziehungsweise aktualisiere: | Entwurf |
| V3-06-004 | - `README.md` | Entwurf |
| V3-06-005 | - `AGENTS.md` | Entwurf |
| V3-06-006 | - `PROJECT_VISION.md` | Entwurf |
| V3-06-007 | - `ARCHITECTURE.md` | Entwurf |
| V3-06-008 | - `REQUIREMENTS.md` | Entwurf |
| V3-06-009 | - `DEVELOPMENT_STATUS.md` | Entwurf |
| V3-06-010 | - `ARCHITECTURE_DECISIONS.md` | Entwurf |
| V3-06-011 | - `ACCEPTANCE_CRITERIA.md` | Entwurf |
| V3-06-012 | - `MIGRATION.md` | Entwurf |
| V3-06-013 | - `RELEASE_PROCESS.md` | Entwurf |
| V3-06-014 | - `TEST_REPORT.md` | Entwurf |
| V3-06-015 | - `KNOWN_ISSUES.md` | Entwurf |
| V3-06-017 | Die vollständige Projektvision muss unabhängig von Chatverläufen im Repository nachvollziehbar sein. | Entwurf |
| V3-06-019 | Erstelle eine Anforderungsmatrix mit: | Entwurf |
| V3-06-021 | - Anforderungs-ID. | Entwurf |
| V3-06-022 | - Ursprünglicher Anforderung. | Entwurf |
| V3-06-023 | - Zugehöriger Architekturkomponente. | Entwurf |
| V3-06-024 | - Implementierungsstatus. | Entwurf |
| V3-06-025 | - Teststatus. | Entwurf |
| V3-06-026 | - Abhängigkeiten. | Entwurf |
| V3-06-027 | - Bekannten Einschränkungen. | Entwurf |
| V3-06-028 | - Geplanter Entwicklungsphase. | Entwurf |
| V3-06-030 | Keine Anforderung darf kommentarlos verschwinden. | Entwurf |
| V3-06-032 | Dokumentiere wesentliche Architekturentscheidungen einschließlich Alternativen und Begründungen. | Entwurf |
| V3-06-034 | Die Dokumentation muss bei jeder Entwicklungsphase und jedem Release aktualisiert werden. | Entwurf |
## 07 · Öffentliche GitHub-README

- **Komponente** Öffentliche README
- **Implementierungspfad** README.md
- **Phase und Abnahme** A, D, G · DOC, RELEASE
- **Abhängigkeit / Einschränkung** Main-Entwurf separat
- **Vorhandene Evidenz** Linkprüfung

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-07-002 | Die README im Hauptverzeichnis muss verständlich und professionell aufgebaut sein. | Entwurf |
| V3-07-004 | Ein Besucher des GitHub-Repositories soll unmittelbar verstehen: | Entwurf |
| V3-07-006 | - Was TRC-AI ist. | Entwurf |
| V3-07-007 | - Was das vollständige Endziel ist. | Entwurf |
| V3-07-008 | - Welche Version stabil ist. | Entwurf |
| V3-07-009 | - Welche Version sich in Entwicklung befindet. | Entwurf |
| V3-07-010 | - Welche Funktionen tatsächlich verfügbar sind. | Entwurf |
| V3-07-011 | - Wie die Installation funktioniert. | Entwurf |
| V3-07-012 | - Wie Updates funktionieren. | Entwurf |
| V3-07-013 | - Wie die Migration funktioniert. | Entwurf |
| V3-07-014 | - Welche Hardware benötigt wird. | Entwurf |
| V3-07-016 | Die README enthält: | Entwurf |
| V3-07-018 | - Projektlogo. | Entwurf |
| V3-07-019 | - Projektbeschreibung. | Entwurf |
| V3-07-020 | - Architekturdiagramm. | Entwurf |
| V3-07-021 | - Funktionsübersicht. | Entwurf |
| V3-07-022 | - Vergleich von stabiler und Entwicklungsversion. | Entwurf |
| V3-07-023 | - Aktuelle Versionsnummern. | Entwurf |
| V3-07-024 | - Tatsächlichen Teststatus. | Entwurf |
| V3-07-025 | - Installationslinks. | Entwurf |
| V3-07-026 | - Installationsanleitung. | Entwurf |
| V3-07-027 | - Konfigurationsübersicht. | Entwurf |
| V3-07-028 | - Update-Anleitung. | Entwurf |
| V3-07-029 | - Migrationsanleitung. | Entwurf |
| V3-07-030 | - Rollback-Anleitung. | Entwurf |
| V3-07-031 | - Branch-Strategie. | Entwurf |
| V3-07-032 | - Release-Strategie. | Entwurf |
| V3-07-033 | - Weiterführende Dokumentationen. | Entwurf |
| V3-07-034 | - Bekannte Einschränkungen. | Entwurf |
| V3-07-036 | Die README soll auf GitHub direkt übersichtlich angezeigt werden. | Entwurf |
| V3-07-038 | Erstelle zunächst die vollständige README in `dev`. | Entwurf |
| V3-07-040 | Bereite zusätzlich einen separaten, rein dokumentationsbezogenen Pull Request beziehungsweise Änderungsvorschlag für die README in `main` vor. | Entwurf |
| V3-07-042 | Dieser soll Besucher bereits während der Entwicklung auf die stabile und die neue Entwicklungsvariante hinweisen. | Entwurf |
| V3-07-044 | Änderungen an `main` erst nach ausdrücklicher Freigabe übernehmen. | Entwurf |
## 08 · HAOS-Paketierung und getrennte Installation

- **Komponente** Paketierung
- **Implementierungspfad** repository.yaml · geplante Paketgenerierung
- **Phase und Abnahme** A, D · Q, T, AH, RELEASE
- **Abhängigkeit / Einschränkung** Supervisor-Quellprüfung erfolgt; HAOS-Live offen
- **Vorhandene Evidenz** Supervisor 2026.11.1 statisch

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-08-002 | Die stabile und die Entwicklungsversion müssen unabhängig voneinander installierbar sein. | Offen |
| V3-08-004 | ## Stabile Produktivversion | Offen |
| V3-08-006 | - Name: TRC-AI. | Offen |
| V3-08-007 | - Slug: `trc_ai`. | Offen |
| V3-08-008 | - Bestehendes Produktlogo. | Offen |
| V3-08-009 | - Bestehende Produktidentität. | Offen |
| V3-08-010 | - Bestehende persistente Daten. | Offen |
| V3-08-011 | - Regulärer Updatepfad. | Offen |
| V3-08-013 | ## Entwicklungsversion | Offen |
| V3-08-015 | - Name: TRC-AI Next. | Offen |
| V3-08-016 | - Slug: `trc_ai_next`. | Offen |
| V3-08-017 | - Eigenes Entwicklungslogo. | Offen |
| V3-08-018 | - Eigenes Icon. | Offen |
| V3-08-019 | - Sidebar-Titel: TRC Next. | Offen |
| V3-08-020 | - Initiale Entwicklungsversion: `0.1.0`. | Offen |
| V3-08-021 | - Eigenständige persistente Daten. | Offen |
| V3-08-022 | - Eigene interne Netzwerkadresse. | Offen |
| V3-08-024 | Vorgesehene Repository-Adresse für die Entwicklungsvariante: | Offen |
| V3-08-026 | `https://github.com/firebreakHD/TRC-AI#dev` | Offen |
| V3-08-028 | Prüfe die tatsächliche Unterstützung dieser Branch-Adresse und die konfliktfreie parallele Installation anhand der HAOS-Supervisor-Mechanismen. | Offen |
| V3-08-030 | Nicht einfach davon ausgehen, dass unterschiedliche Slugs sämtliche Konflikte verhindern. | Offen |
| V3-08-032 | Die beiden Varianten dürfen keine gemeinsame beschreibbare Datenbank und keine gemeinsamen beschreibbaren Datenverzeichnisse verwenden. | Offen |
| V3-08-034 | Unterschiedliche Namen, Logos, Icons, Slugs und Paketidentitäten müssen über geeignete Build- und Paketierungsmechanismen umgesetzt werden. | Offen |
| V3-08-036 | Die Geschäftslogik bleibt identisch. | Offen |
| V3-08-038 | Keine dauerhaft duplizierten Quellcodeordner. | Offen |
| V3-08-040 | Falls HAOS eigenständige App-Ordner erfordert, sollen diese möglichst automatisch aus der gemeinsamen Codebasis erzeugt werden. | Offen |
| V3-08-042 | Host-Portfreigaben standardmäßig deaktivieren. | Offen |
| V3-08-044 | Keine fest programmierten Repository-IDs, Container-Namen oder Hostnamen. | Offen |
| V3-08-046 | Beide Varianten müssen installiert sein können. Ein dauerhafter gleichzeitiger Betrieb ist nicht erforderlich. | Offen |
| V3-08-048 | Die bisherige Produktivinstallation muss während der Entwicklung unverändert weiterverwendbar bleiben. | Offen |
## 09 · Spätere Übernahme in die Produktivversion

- **Komponente** Reguläres Upgrade
- **Implementierungspfad** RELEASE_PROCESS.md · MIGRATION.md
- **Phase und Abnahme** D, G · S, T, V
- **Abhängigkeit / Einschränkung** App-ID und bestehender Kanal erforderlich
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-09-002 | Nach erfolgreicher Entwicklung und Abnahme wird die neue Architektur über einen Pull Request in `main` übernommen. | Offen |
| V3-09-004 | Die bisherige stabile TRC-AI-Installation soll anschließend regulär auf die neue Architektur aktualisiert werden können. | Offen |
| V3-09-006 | Dabei bleiben erhalten: | Offen |
| V3-09-008 | - Produktname TRC-AI. | Offen |
| V3-09-009 | - Bestehende App-Identität. | Offen |
| V3-09-010 | - Bestehender Slug. | Offen |
| V3-09-011 | - Bestehende persistente Daten. | Offen |
| V3-09-012 | - Bestehende Einstellungen. | Offen |
| V3-09-013 | - Bestehende Zugangsdaten. | Offen |
| V3-09-014 | - Bestehende Integrationen. | Offen |
| V3-09-016 | Die stabile Version darf nicht dauerhaft in TRC-AI Next umbenannt werden. | Offen |
| V3-09-018 | Die Entwicklungsvariante bleibt für zukünftige Entwicklungen bestehen. | Offen |
| V3-09-020 | Neue Funktionen werden weiterhin ausschließlich einmal entwickelt und anschließend in die stabile Version übernommen. | Offen |
| V3-09-022 | Die stabile Versionsnummer muss beim späteren Upgrade höher als die tatsächlich zuletzt veröffentlichte stabile Versionsnummer sein. | Offen |
| V3-09-024 | Keine Rücksetzung der stabilen Versionsnummer auf 0.1.0. | Offen |
| V3-09-026 | Die konkrete stabile Versionsnummer anhand des tatsächlichen Release-Stands und der Kompatibilität festlegen. | Offen |
| V3-09-028 | Insbesondere prüfen, ob die bestehende HAOS-Installation ihre bisherige Repository-Identität behalten muss, damit der reguläre Updatepfad funktioniert. | Offen |
## 10 · Bestehende Einstellungen und Daten unbedingt erhalten

- **Komponente** Daten und Konfiguration
- **Implementierungspfad** trc_ai/migrations/ · MIGRATION.md
- **Phase und Abnahme** D · O, S, U, V, W, AI
- **Abhängigkeit / Einschränkung** Vollständiger Feldabgleich sowie Nutzerzuordnung offen
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-10-002 | Der Benutzer hat bereits erhebliche Zeit in die Einrichtung des bestehenden TRC-AI investiert. | Offen |
| V3-10-004 | Eine erneute vollständige manuelle Einrichtung ist nicht akzeptabel. | Offen |
| V3-10-006 | Implementiere zwei getrennte Migrationswege. | Offen |
| V3-10-008 | ## A. Kopie der bestehenden Produktivinstallation in die Entwicklungsvariante | Offen |
| V3-10-010 | Für die Einrichtung von TRC-AI Next. | Offen |
| V3-10-012 | Übernahme über einen abgesicherten lokalen Export-/Import- beziehungsweise Migrationsassistenten. | Offen |
| V3-10-014 | Die ursprüngliche Produktivinstallation bleibt unverändert. | Offen |
| V3-10-016 | ## B. Reguläres späteres Upgrade der stabilen Produktivinstallation | Offen |
| V3-10-018 | Für die Übernahme der neuen Architektur in TRC-AI. | Offen |
| V3-10-020 | Versionierte Datenbank- und Konfigurationsmigrationen erhalten die vorhandene Installation. | Offen |
| V3-10-022 | Keine erneute manuelle Einrichtung sämtlicher GUI-Einstellungen. | Offen |
| V3-10-024 | Zu übernehmen sind, soweit vorhanden: | Offen |
| V3-10-026 | - Netzwerkadressen. | Offen |
| V3-10-027 | - Integrationsprofile. | Offen |
| V3-10-028 | - Zugangsdaten. | Offen |
| V3-10-029 | - API-Tokens. | Offen |
| V3-10-030 | - Ollama-Konfiguration. | Offen |
| V3-10-031 | - JARVIS-Einstellungen. | Offen |
| V3-10-032 | - FRIDAY-Einstellungen. | Offen |
| V3-10-033 | - Modellkonfigurationen. | Offen |
| V3-10-034 | - Persönlichkeiten. | Offen |
| V3-10-035 | - Berechtigungen. | Offen |
| V3-10-036 | - Home-Assistant-Anbindung. | Offen |
| V3-10-037 | - n8n-Anbindung. | Offen |
| V3-10-038 | - Dokumente und Originaldateien. | Offen |
| V3-10-039 | - Wissensdatenbank. | Offen |
| V3-10-040 | - PostgreSQL-Daten. | Offen |
| V3-10-041 | - Qdrant-Index oder dessen Wiederaufbau. | Offen |
| V3-10-042 | - Historische Marktdaten. | Offen |
| V3-10-043 | - Importdaten. | Offen |
| V3-10-044 | - Chatverläufe. | Offen |
| V3-10-045 | - Dokumentquellen. | Offen |
| V3-10-046 | - Obsidian-Konfigurationen. | Offen |
| V3-10-047 | - Gedächtnisdaten. | Offen |
| V3-10-048 | - Sämtliche kompatiblen GUI-Einstellungen. | Offen |
| V3-10-050 | Analysiere die tatsächlichen bisherigen Konfigurationsdateien, Datenbankschemata, Speicherorte und API-Verträge. | Offen |
| V3-10-052 | Keine Migrationsfelder erfinden. | Offen |
| V3-10-054 | Erstelle eine vollständige Zuordnung alter und neuer Einstellungen. | Offen |
| V3-10-056 | Neue Einstellungen erhalten sinnvolle Standardwerte. | Offen |
| V3-10-058 | Nicht mehr benötigte Einstellungen müssen ausdrücklich dokumentiert werden. | Offen |
| V3-10-060 | Geheimnisse ausschließlich lokal und abgesichert migrieren. | Offen |
| V3-10-062 | Keine produktiven Zugangsdaten an GitHub oder Codex übertragen. | Offen |
| V3-10-064 | Keine unkontrollierte Kopie einer laufenden PostgreSQL-Datenbank. | Offen |
| V3-10-066 | Keine gemeinsame beschreibbare Nutzung von Datenbankverzeichnissen. | Offen |
| V3-10-068 | Vor einer Migration: | Offen |
| V3-10-070 | - Versionsprüfung. | Offen |
| V3-10-071 | - Schema-Prüfung. | Offen |
| V3-10-072 | - Speicherplatzprüfung. | Offen |
| V3-10-073 | - Konsistentes Backup. | Offen |
| V3-10-074 | - Dry Run. | Offen |
| V3-10-075 | - Migrationsbericht. | Offen |
| V3-10-077 | Nach einer Migration: | Offen |
| V3-10-079 | - Datensatzvergleich. | Offen |
| V3-10-080 | - Integritätsprüfung. | Offen |
| V3-10-081 | - Konfigurationsvergleich. | Offen |
| V3-10-082 | - Dokumentprüfung. | Offen |
| V3-10-083 | - Stichprobenabfragen. | Offen |
| V3-10-084 | - Funktionsprüfung. | Offen |
| V3-10-085 | - Rollback-Möglichkeit. | Offen |
| V3-10-087 | Eine Migration darf nicht als vollständig bezeichnet werden, solange wesentliche Einstellungen oder Daten manuell neu angelegt werden müssen. | Offen |
| V3-10-089 | Falls eine einzelne Einstellung aus technischen oder sicherheitsrelevanten Gründen nicht automatisch übernommen werden kann, ausdrücklich dokumentieren und eine möglichst einfache Lösung anbieten. | Offen |
| V3-10-091 | Die Entwicklungsvariante darf nach dem Import nicht automatisch produktive Hintergrundaktionen oder Benachrichtigungen ausführen. | Offen |
## 11 · Zielhardware und vorhandene Infrastruktur

- **Komponente** HAOS und Ressourcen
- **Implementierungspfad** trc_ai/Dockerfile · ARCHITECTURE.md
- **Phase und Abnahme** A, D, F · Q, R, VOICE
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-11-002 | Produktivsystem: | Offen |
| V3-11-004 | - Fujitsu G6012. | Offen |
| V3-11-005 | - Intel Core i5, 10./11. Generation. | Offen |
| V3-11-006 | - 32 GB RAM. | Offen |
| V3-11-007 | - AMD64/x86-64. | Offen |
| V3-11-008 | - Home Assistant OS. | Offen |
| V3-11-009 | - CPU-basierte lokale KI-Verarbeitung. | Offen |
| V3-11-010 | - Keine dedizierte leistungsfähige KI-GPU voraussetzen. | Offen |
| V3-11-012 | Bereits vorhandene Systeme: | Offen |
| V3-11-014 | - Home Assistant. | Offen |
| V3-11-015 | - Ollama. | Offen |
| V3-11-016 | - Whisper. | Offen |
| V3-11-017 | - Piper. | Offen |
| V3-11-018 | - n8n. | Offen |
| V3-11-019 | - Obsidian Self-hosted LiveSync. | Offen |
| V3-11-020 | - CouchDB. | Offen |
| V3-11-021 | - Nextcloud. | Offen |
| V3-11-022 | - Nextcloud Talk. | Offen |
| V3-11-023 | - Hermes Agent. | Offen |
| V3-11-024 | - Samba. | Offen |
| V3-11-025 | - AdGuard. | Offen |
| V3-11-027 | Vorhandene Dienste weiterverwenden. | Offen |
| V3-11-029 | Keine unnötige Duplizierung. | Offen |
| V3-11-031 | Keine kostenpflichtigen API-Abonnements voraussetzen. | Offen |
| V3-11-033 | Keine Docker-in-Docker-Architektur. | Offen |
| V3-11-035 | Keinen Docker-Socket innerhalb der TRC-App verwenden. | Offen |
| V3-11-037 | Ziel bleibt eine zusammenhängende HAOS-App sowie eine native Home-Assistant-Integration, sofern erforderlich. | Offen |
| V3-11-039 | Ein weiteres Add-on nur nach ausdrücklicher Architekturfreigabe. | Offen |
| V3-11-041 | Logische Architekturkomponenten müssen nicht jeweils einen eigenen Prozess oder Container darstellen. | Offen |
| V3-11-043 | Vermeide unnötige Microservices. | Offen |
## 12 · Analyse und Wiederverwendung des bestehenden TRC-AI

- **Komponente** Wiederverwendung
- **Implementierungspfad** REUSE_MATRIX.md
- **Phase und Abnahme** A, C · DOC, REG, AF
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Legacy-Code und CI

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-12-002 | Analysiere den tatsächlichen Quellcode und die vorhandenen Tests. | Entwurf |
| V3-12-004 | Prüfe insbesondere: | Entwurf |
| V3-12-006 | - PostgreSQL. | Entwurf |
| V3-12-007 | - Qdrant. | Entwurf |
| V3-12-008 | - RAG-System. | Entwurf |
| V3-12-009 | - Dokumentenverarbeitung. | Entwurf |
| V3-12-010 | - Embeddings. | Entwurf |
| V3-12-011 | - Volltextsuche. | Entwurf |
| V3-12-012 | - Reranking. | Entwurf |
| V3-12-013 | - Dokumenten-Watcher. | Entwurf |
| V3-12-014 | - OCR. | Entwurf |
| V3-12-015 | - Office-Verarbeitung. | Entwurf |
| V3-12-016 | - Import-API. | Entwurf |
| V3-12-017 | - n8n-Integration. | Entwurf |
| V3-12-018 | - Marktdaten. | Entwurf |
| V3-12-019 | - Chatoberfläche. | Entwurf |
| V3-12-020 | - Chatverläufe. | Entwurf |
| V3-12-021 | - Assistentenprofile. | Entwurf |
| V3-12-022 | - Quellenangaben. | Entwurf |
| V3-12-023 | - Charts und Tabellen. | Entwurf |
| V3-12-024 | - Home-Assistant-Conversation-Integration. | Entwurf |
| V3-12-025 | - Sprachintegration. | Entwurf |
| V3-12-026 | - Netzwerkprofile. | Entwurf |
| V3-12-027 | - Authentifizierung. | Entwurf |
| V3-12-028 | - Backup und Restore. | Entwurf |
| V3-12-029 | - Obsidian-Integration. | Entwurf |
| V3-12-030 | - Noch nicht veröffentlichte Entwicklungsstände. | Entwurf |
| V3-12-032 | Erstelle eine Wiederverwendungsmatrix: | Entwurf |
| V3-12-034 | - Komponente. | Entwurf |
| V3-12-035 | - Tatsächlicher Entwicklungsstand. | Entwurf |
| V3-12-036 | - Bestehende Tests. | Entwurf |
| V3-12-037 | - Eignung für das Endziel. | Entwurf |
| V3-12-038 | - Unverändert übernehmen. | Entwurf |
| V3-12-039 | - Anpassen. | Entwurf |
| V3-12-040 | - Ersetzen. | Entwurf |
| V3-12-041 | - Noch nicht implementiert. | Entwurf |
| V3-12-043 | Übernimm geeignete funktionierende Komponenten. | Entwurf |
| V3-12-045 | Entwickle funktionierende Komponenten nicht ohne technischen Grund neu. | Entwurf |
| V3-12-047 | Übernimm ungeeignete Architekturentscheidungen nicht nur deshalb, weil sie bereits existieren. | Entwurf |
| V3-12-049 | Besonders kritisch zu prüfen: | Entwurf |
| V3-12-051 | - Starres Schlüsselwort-Routing. | Entwurf |
| V3-12-052 | - Fest programmierte Einzelabfragen. | Entwurf |
| V3-12-053 | - Fehlende dynamische Tool-Kombination. | Entwurf |
| V3-12-054 | - Fehlendes Kontextbewusstsein. | Entwurf |
| V3-12-055 | - Fehlende agentische Ausführung. | Entwurf |
| V3-12-056 | - Fehlende persistente Aufgaben. | Entwurf |
| V3-12-057 | - Unzureichendes Gedächtnis. | Entwurf |
| V3-12-058 | - Doppelte Geräteverwaltung. | Entwurf |
| V3-12-059 | - Unnötige Modellaufrufe. | Entwurf |
| V3-12-060 | - Unzureichendes Dokumentenverständnis. | Entwurf |
| V3-12-061 | - Erzwungene Ausgabe wörtlicher Zitate statt natürlicher Antworten. | Entwurf |
| V3-12-062 | - Unzureichende Fehlerdiagnose. | Entwurf |
## 13 · Tatsächliche Erkenntnisse aus bisherigen Produkttests

- **Komponente** Bestandsbefunde
- **Implementierungspfad** KNOWN_ISSUES.md · TEST_REPORT.md
- **Phase und Abnahme** A, C, F · E, R, W, X, AG, AJ
- **Abhängigkeit / Einschränkung** Nutzerbericht und Laborergebnisse getrennt
- **Vorhandene Evidenz** Nutzerbericht und Quellprüfung

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-13-002 | Folgende Funktionen wurden auf dem vorhandenen HAOS-System bereits praktisch überprüft. | Offen |
| V3-13-004 | ## Dokumentenverarbeitung | Offen |
| V3-13-006 | Eine PDF wurde in das konfigurierte Watcher-Verzeichnis gelegt. | Offen |
| V3-13-008 | Der Watcher hat das Dokument erkannt und verarbeitet. | Offen |
| V3-13-010 | Nachgewiesen durch: | Offen |
| V3-13-012 | - Erfolgreiche Ollama-Embedding-Aufrufe. | Offen |
| V3-13-013 | - Erfolgreiche Qdrant-Aufrufe. | Offen |
| V3-13-014 | - Abgeschlossenen Dokumentauftrag mit Status `done`. | Offen |
| V3-13-015 | - 18 gespeicherte Segmente des PDF-Dokuments in PostgreSQL. | Offen |
| V3-13-017 | Die grundlegende Dokumentenverarbeitung funktioniert. | Offen |
| V3-13-019 | Das ist jedoch kein Nachweis dafür, dass sämtliche PDF-Inhalte korrekt extrahiert wurden oder die Wissensabfrage ausreichend intelligent arbeitet. | Offen |
| V3-13-021 | ## Fehlerhafte Wissensabfrage | Offen |
| V3-13-023 | Der Benutzer fragte sinngemäß: | Offen |
| V3-13-025 | „Was steht ungefähr im letzten Abschnitt?“ | Offen |
| V3-13-027 | TRC lieferte einen wörtlichen Ausschnitt von Seite 1 über die Raumaufteilung. | Offen |
| V3-13-029 | Die Antwort war inhaltlich unbrauchbar. | Offen |
| V3-13-031 | Die tatsächliche Implementierung in `trc_ai/trc/intelligence/routing.py` der Version v0.5.0 verwendet eine Funktion `grounded`, welche das Modell zwingt, maximal drei wörtliche Zitate aus den bereitgestellten Belegen auszuwählen. | Offen |
| V3-13-033 | Diese Einschränkung ist eine wesentliche Ursache der unnatürlichen Antworten. | Offen |
| V3-13-035 | Zusätzlich fehlen geeignete Mechanismen zur gezielten Abfrage von Dokumentpositionen und zur zuverlässigen Auflösung von Dokumentreferenzen aus dem Gesprächskontext. | Offen |
| V3-13-037 | Diese Schwächen dürfen nicht in die neue Intelligence Engine übernommen werden. | Offen |
| V3-13-039 | ## Modellperformance | Offen |
| V3-13-041 | Ein beobachteter Ollama-Chat-Aufruf mit `qwen3:4b-instruct` benötigte ungefähr 12,9 Sekunden. | Offen |
| V3-13-043 | Davon entfielen laut Logs ungefähr: | Offen |
| V3-13-045 | - 7,9 Sekunden auf Prompt-Verarbeitung. | Offen |
| V3-13-046 | - 2,6 Sekunden auf die Generierung. | Offen |
| V3-13-047 | - Weitere Zeit auf Modellinitialisierung und übrige Verarbeitung. | Offen |
| V3-13-049 | Dies ist eine einzelne beobachtete Messung, kein allgemeiner Performance-Benchmark. | Offen |
| V3-13-051 | ## Weitere bekannte Schwächen | Offen |
| V3-13-053 | - Allgemeine Fehlermeldung „Diese Route ist zurzeit nicht verfügbar“. | Offen |
| V3-13-054 | - Fehlerhafte Erkennung zusammengesetzter Begriffe wie Goldpreis. | Offen |
| V3-13-055 | - Falsche Übernahme von Marktsymbolen aus vorherigem Gesprächskontext. | Offen |
| V3-13-056 | - Unzureichende Auswahl historischer Kursserien. | Offen |
| V3-13-057 | - Unnötiger dritter allgemeiner Assistent. | Offen |
| V3-13-058 | - Unzureichende native Home-Assistant-Tool-Integration. | Offen |
| V3-13-059 | - Langsame Sprachantworten. | Offen |
| V3-13-061 | Diese Erkenntnisse als konkrete Anforderungen und Regressionstests übernehmen. | Offen |
## 14 · Vollständige Zielarchitektur

- **Komponente** Schichtengrenzen
- **Implementierungspfad** ARCHITECTURE.md
- **Phase und Abnahme** A–E · A–N, P, Q, T
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-14-002 | Plane das Gesamtsystem anhand folgender logischer Schichten. | Entwurf |
| V3-14-004 | ## A. Benutzeroberflächen | Entwurf |
| V3-14-006 | - TRC-Webchat. | Entwurf |
| V3-14-007 | - Mobile Weboberfläche. | Entwurf |
| V3-14-008 | - Home Assistant Assist. | Entwurf |
| V3-14-009 | - Sprachassistenten. | Entwurf |
| V3-14-010 | - Benachrichtigungen. | Entwurf |
| V3-14-011 | - Spätere externe Kommunikationskanäle. | Entwurf |
| V3-14-013 | ## B. Assistenten | Entwurf |
| V3-14-015 | Ausschließlich: | Entwurf |
| V3-14-017 | - JARVIS. | Entwurf |
| V3-14-018 | - FRIDAY. | Entwurf |
| V3-14-020 | ## C. Intelligence Engine | Entwurf |
| V3-14-022 | - Anfrageverständnis. | Entwurf |
| V3-14-023 | - Kontextverwaltung. | Entwurf |
| V3-14-024 | - Dynamische Tool-Auswahl. | Entwurf |
| V3-14-025 | - Aufgabenplanung. | Entwurf |
| V3-14-026 | - Mehrstufige Ausführung. | Entwurf |
| V3-14-027 | - Ergebnisbewertung. | Entwurf |
| V3-14-028 | - Gedächtnis. | Entwurf |
| V3-14-029 | - Eigeninitiative. | Entwurf |
| V3-14-030 | - Fehlerbehandlung. | Entwurf |
| V3-14-031 | - Berechtigungsprüfung. | Entwurf |
| V3-14-032 | - Bestätigungsmanagement. | Entwurf |
| V3-14-034 | ## D. Tool- und Capability-System | Entwurf |
| V3-14-036 | - Einheitliche Tool Registry. | Entwurf |
| V3-14-037 | - Dynamische Capability Discovery. | Entwurf |
| V3-14-038 | - Tool-Berechtigungen. | Entwurf |
| V3-14-039 | - Tool-Ausführung. | Entwurf |
| V3-14-040 | - Strukturierte Ergebnisse. | Entwurf |
| V3-14-041 | - Abhängigkeiten. | Entwurf |
| V3-14-042 | - Verfügbarkeitsprüfung. | Entwurf |
| V3-14-044 | ## E. Hintergrundausführung | Entwurf |
| V3-14-046 | - Persistente Aufgaben. | Entwurf |
| V3-14-047 | - Ereignisverarbeitung. | Entwurf |
| V3-14-048 | - Zeitpläne. | Entwurf |
| V3-14-049 | - Wiederholungsversuche. | Entwurf |
| V3-14-050 | - Warteschlangen. | Entwurf |
| V3-14-051 | - Benachrichtigungen. | Entwurf |
| V3-14-052 | - n8n-Workflows. | Entwurf |
| V3-14-054 | ## F. Daten- und Wissensinfrastruktur | Entwurf |
| V3-14-056 | - PostgreSQL. | Entwurf |
| V3-14-057 | - Qdrant. | Entwurf |
| V3-14-058 | - Permanenter Dokumentenspeicher. | Entwurf |
| V3-14-059 | - Dokumenteneingangsordner. | Entwurf |
| V3-14-060 | - RAG. | Entwurf |
| V3-14-061 | - Embeddings. | Entwurf |
| V3-14-062 | - Strukturierte Daten. | Entwurf |
| V3-14-063 | - Gedächtnisspeicher. | Entwurf |
| V3-14-064 | - Ereignisprotokolle. | Entwurf |
| V3-14-066 | ## G. Sicherheits- und Betriebsarchitektur | Entwurf |
| V3-14-068 | - Authentifizierung. | Entwurf |
| V3-14-069 | - Autorisierung. | Entwurf |
| V3-14-070 | - Policy Engine. | Entwurf |
| V3-14-071 | - Ressourcenverwaltung. | Entwurf |
| V3-14-072 | - Audit-Protokolle. | Entwurf |
| V3-14-073 | - Monitoring. | Entwurf |
| V3-14-074 | - Backup. | Entwurf |
| V3-14-075 | - Migration. | Entwurf |
| V3-14-076 | - Fehlerbehandlung. | Entwurf |
| V3-14-078 | Die Komponenten müssen über nachvollziehbare, versionierte Schnittstellen zusammenarbeiten. | Entwurf |
| V3-14-080 | Die zentrale Intelligence Engine darf nicht von einer bestimmten Benutzeroberfläche abhängig sein. | Entwurf |
| V3-14-082 | Alle Benutzeroberflächen nutzen dieselbe zentrale Intelligenz und dieselben Berechtigungsmechanismen. | Entwurf |
## 15 · Ausschließlich JARVIS und FRIDAY

- **Komponente** Assistenten
- **Implementierungspfad** trc_ai/trc/intelligence/ · trc_ai/trc/static/ · custom_components/
- **Phase und Abnahme** B–D · W, VOICE
- **Abhängigkeit / Einschränkung** Legacy general noch aktiv
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-15-002 | Es gibt exakt zwei Assistenten. | Phase B · geprüft |
| V3-15-004 | ## JARVIS | Offen |
| V3-15-006 | - Deutsch. | Offen |
| V3-15-007 | - Männliche Stimme. | Offen |
| V3-15-008 | - Sachlich. | Offen |
| V3-15-009 | - Intelligent. | Offen |
| V3-15-010 | - Präzise. | Offen |
| V3-15-011 | - Kontextbewusst. | Offen |
| V3-15-013 | ## FRIDAY | Offen |
| V3-15-015 | - Deutsch. | Offen |
| V3-15-016 | - Weibliche Stimme. | Offen |
| V3-15-017 | - Freundlich. | Offen |
| V3-15-018 | - Intelligent. | Offen |
| V3-15-019 | - Kontextbewusst. | Offen |
| V3-15-021 | Der bisherige allgemeine Assistent muss vollständig entfernt werden. | Offen |
| V3-15-023 | Keine dritte neutrale Assistentenpersönlichkeit. | Phase B · geprüft |
| V3-15-025 | Keine weiteren frei erstellbaren Assistentenprofile. | Phase B · geprüft |
| V3-15-027 | Keine zusätzliche Assistentenauswahl für technische Ausführungspfade. | Phase B · geprüft |
| V3-15-029 | Die Intelligence Engine ist die gemeinsame technische Intelligenz im Hintergrund und kein eigener sichtbarer Assistent. | Phase B · geprüft |
| V3-15-031 | JARVIS und FRIDAY nutzen dieselbe: | Offen |
| V3-15-033 | - Intelligence Engine. | Phase B · geprüft |
| V3-15-034 | - Tool Registry. | Phase B · geprüft |
| V3-15-035 | - Wissensdatenbank. | Offen |
| V3-15-036 | - Dateninfrastruktur. | Phase B · geprüft |
| V3-15-037 | - Aufgabeninfrastruktur. | Phase B · geprüft |
| V3-15-038 | - Context Engine. | Phase B · geprüft |
| V3-15-040 | Individuell konfigurierbar bleiben: | Offen |
| V3-15-042 | - Persönlichkeit. | Offen |
| V3-15-043 | - Modell. | Offen |
| V3-15-044 | - Stimme. | Offen |
| V3-15-045 | - Berechtigungen. | Phase B · geprüft |
| V3-15-046 | - Verfügbare Tools. | Phase B · geprüft |
| V3-15-047 | - Eigeninitiative. | Offen |
| V3-15-048 | - Gedächtnisbereiche. | Phase B · geprüft |
| V3-15-050 | Den allgemeinen Assistenten aus GUI, API, Standardkonfiguration, Datenbank-Seeds, Tests und Dokumentation entfernen. | Offen |
| V3-15-052 | Bestehende Chatverläufe des allgemeinen Assistenten dürfen dabei nicht verloren gehen. | Phase B · geprüft |
| V3-15-054 | Für die Migration eine nachvollziehbare Zuordnung zu JARVIS oder FRIDAY anbieten. Historische Nachrichten und ihre ursprüngliche Herkunft erhalten. | Offen |
| V3-15-056 | Bestehende API-Clients mit veralteter Profil-ID müssen eine verständliche Migrations- oder Validierungsantwort erhalten. | Phase B · geprüft |
| V3-15-058 | Keine versteckte dritte Assistentenpersönlichkeit weiterbetreiben. | Phase B · geprüft |
## 16 · Zentrale Intelligence Engine

- **Komponente** Intelligence Engine
- **Implementierungspfad** trc_ai/trc/intelligence/
- **Phase und Abnahme** B · A–P, AG
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-16-002 | Die Intelligence Engine ist das Herzstück von TRC. | Offen |
| V3-16-004 | Sie muss von Beginn an tatsächlich implementiert werden. | Phase B · geprüft |
| V3-16-006 | Ein bloßer Router, der anhand von Schlüsselwörtern zwischen fest programmierten Funktionen entscheidet, erfüllt diese Anforderung nicht. | Phase B · geprüft |
| V3-16-008 | Die Engine muss: | Offen |
| V3-16-010 | 1. Benutzeranfrage und Gesprächskontext verstehen. | Offen |
| V3-16-011 | 2. Verfügbare Fähigkeiten und Berechtigungen berücksichtigen. | Phase B · geprüft |
| V3-16-012 | 3. Geeignete Tools dynamisch auswählen. | Phase B · geprüft |
| V3-16-013 | 4. Strukturierte Tool-Aufrufe erzeugen. | Phase B · geprüft |
| V3-16-014 | 5. Ergebnisse validieren. | Phase B · geprüft |
| V3-16-015 | 6. Bei Bedarf weitere Tools aufrufen. | Phase B · geprüft |
| V3-16-016 | 7. Zwischenergebnisse berücksichtigen. | Phase B · geprüft |
| V3-16-017 | 8. Mehrere Informationsquellen kombinieren. | Phase B · geprüft |
| V3-16-018 | 9. Fehler und nicht verfügbare Tools erkennen. | Phase B · geprüft |
| V3-16-019 | 10. Alternative Lösungswege berücksichtigen. | Offen |
| V3-16-020 | 11. Eine zusammenhängende Antwort erzeugen. | Phase B · geprüft |
| V3-16-021 | 12. Erlaubte Aktionen ausführen. | Offen |
| V3-16-022 | 13. Bei Bedarf Bestätigungen anfordern. | Offen |
| V3-16-023 | 14. Längere Aufgaben persistent im Hintergrund weiterführen. | Phase B · geprüft |
| V3-16-024 | 15. Relevante zusätzliche Hinweise berücksichtigen. | Offen |
| V3-16-026 | Die Engine muss erweiterbar sein, ohne für jedes neue Tool die zentrale Routinglogik neu programmieren zu müssen. | Phase B · geprüft |
| V3-16-028 | Deterministische Optimierungen sind ausdrücklich erwünscht, dürfen aber nicht die gesamte Intelligenzarchitektur bestimmen. | Phase B · geprüft |
## 17 · Drei adaptive Ausführungspfade

- **Komponente** Adaptive Ausführung
- **Implementierungspfad** trc_ai/trc/intelligence/ · geplante Job-Module
- **Phase und Abnahme** B · A, C, G, L, M, N, R
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-17-002 | ## Fast Path | Offen |
| V3-17-004 | Für eindeutige und einfache Anfragen: | Offen |
| V3-17-006 | - Uhrzeit. | Phase B · geprüft |
| V3-17-007 | - Datum. | Phase B · geprüft |
| V3-17-008 | - Einfache Gerätezustände. | Offen |
| V3-17-009 | - Eindeutige Home-Assistant-Befehle. | Offen |
| V3-17-010 | - Bekannte strukturierte Datenabfragen. | Offen |
| V3-17-011 | - Einfache Berechnungen. | Phase B · geprüft |
| V3-17-013 | Möglichst ohne LLM oder mit maximal einem notwendigen Modellaufruf. | Phase B · geprüft |
| V3-17-015 | Bei Unsicherheit automatisch an den Intelligent Path übergeben. | Phase B · geprüft |
| V3-17-017 | Keine unnötigen Agentenschleifen. | Offen |
| V3-17-019 | ## Intelligent Path | Offen |
| V3-17-021 | Für normale intelligente Assistenz: | Offen |
| V3-17-023 | - Dynamische Tool-Auswahl. | Phase B · geprüft |
| V3-17-024 | - Mehrere Datenquellen. | Phase B · geprüft |
| V3-17-025 | - Kontextabhängige Entscheidungen. | Phase B · geprüft |
| V3-17-026 | - Wissensabfragen. | Offen |
| V3-17-027 | - Dokumentenverständnis. | Offen |
| V3-17-028 | - Zusammenfassungen. | Offen |
| V3-17-029 | - Handlungsvorschläge. | Offen |
| V3-17-030 | - Begrenzte mehrstufige Tool-Aufrufe. | Phase B · geprüft |
| V3-17-032 | Unabhängige Leseoperationen bei Bedarf parallel ausführen. | Phase B · geprüft |
| V3-17-034 | Unnötige Modellaufrufe vermeiden. | Offen |
| V3-17-036 | ## Agentic Path | Offen |
| V3-17-038 | Für komplexe Aufgaben: | Offen |
| V3-17-040 | - Mehrstufige Planung. | Offen |
| V3-17-041 | - Tool-Kombinationen. | Offen |
| V3-17-042 | - Zwischenziele. | Offen |
| V3-17-043 | - Längere Recherche. | Offen |
| V3-17-044 | - Aufgaben mit Abhängigkeiten. | Offen |
| V3-17-045 | - Hintergrundausführung. | Offen |
| V3-17-046 | - Wiederaufnahme nach Unterbrechungen. | Offen |
| V3-17-047 | - Ergebnisprüfung. | Offen |
| V3-17-049 | Der Agentic Path muss bereits in der ersten Grundversion real funktionieren, auch wenn seine Fähigkeiten zunächst einfach umgesetzt sind. | Offen |
| V3-17-051 | Keine unbegrenzten Agentenschleifen. | Offen |
| V3-17-053 | Konfigurierbare Zeit-, Tool-, Ressourcen- und Schrittbudgets verwenden. | Offen |
| V3-17-055 | Alle drei Ausführungspfade müssen zusammenhängend funktionieren. | Offen |
| V3-17-057 | Die Ausführungspfade werden automatisch ausgewählt. Sie sind keine zusätzlichen Assistentenprofile. | Offen |
## 18 · Einheitliche Tool Registry

- **Komponente** Registry und Adapter
- **Implementierungspfad** trc_ai/trc/intelligence/ · geplante Tool-Module
- **Phase und Abnahme** B, C, E · C, F, L, M, P, REG
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-18-002 | Jedes Tool muss über eine standardisierte Schnittstelle registriert werden können. | Offen |
| V3-18-004 | Ein Tool beschreibt mindestens: | Offen |
| V3-18-006 | - Eindeutige ID. | Offen |
| V3-18-007 | - Anzeigename. | Offen |
| V3-18-008 | - Beschreibung. | Offen |
| V3-18-009 | - Fähigkeiten. | Offen |
| V3-18-010 | - Eingabeschema. | Offen |
| V3-18-011 | - Ausgabeschema. | Offen |
| V3-18-012 | - Verfügbarkeit. | Offen |
| V3-18-013 | - Berechtigungen. | Offen |
| V3-18-014 | - Lesend oder schreibend. | Offen |
| V3-18-015 | - Risikoklasse. | Offen |
| V3-18-016 | - Bestätigungsanforderungen. | Offen |
| V3-18-017 | - Timeout. | Offen |
| V3-18-018 | - Wiederholungsregeln. | Offen |
| V3-18-019 | - Idempotenz. | Offen |
| V3-18-020 | - Ressourcenbedarf. | Offen |
| V3-18-021 | - Herkunft und Version. | Offen |
| V3-18-023 | Tools müssen strukturierte Ergebnisse liefern. | Offen |
| V3-18-025 | Die Intelligence Engine muss Tools anhand ihrer tatsächlichen Fähigkeiten auswählen können. | Offen |
| V3-18-027 | Neue Tools dürfen ohne grundlegenden Umbau der Engine ergänzt werden. | Offen |
| V3-18-029 | Unterstütze geeignete Adapter für: | Offen |
| V3-18-031 | - Interne Python-Tools. | Offen |
| V3-18-032 | - REST-APIs. | Offen |
| V3-18-033 | - Home Assistant. | Offen |
| V3-18-034 | - n8n-Workflows. | Offen |
| V3-18-035 | - MCP-Server. | Offen |
| V3-18-036 | - Weitere externe Dienste. | Offen |
| V3-18-038 | MCP- und externe Tools müssen vor ihrer Nutzung registriert, validiert und entsprechend berechtigt werden. | Offen |
| V3-18-040 | Keine automatische Ausführung beliebiger heruntergeladener Tools. | Offen |
| V3-18-042 | Die Berechtigungsprüfung muss außerhalb des LLM verbindlich durchgesetzt werden. | Offen |
## 19 · Modellarchitektur

- **Komponente** Modelle und Fähigkeiten
- **Implementierungspfad** trc_ai/trc/intelligence/ · trc_ai/trc/rag/providers.py
- **Phase und Abnahme** B, C, F · C, L, M, R, AJ
- **Abhängigkeit / Einschränkung** Reales Tool-Calling des Zielmodells offen
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-19-002 | Verwende die bestehende Ollama-Installation. | Offen |
| V3-19-004 | Aktuell vorhandene Modelle beziehungsweise technische Referenzen: | Offen |
| V3-19-006 | - `qwen3:4b-instruct`. | Offen |
| V3-19-007 | - `bge-m3`. | Offen |
| V3-19-008 | - Weitere lokal verfügbare Modelle. | Offen |
| V3-19-010 | Die tatsächliche Tool-Calling-Kompatibilität der eingesetzten Modelle muss geprüft werden. | Offen |
| V3-19-012 | Ein Modell darf nicht allein aufgrund seines Namens als agentisch geeignet betrachtet werden. | Offen |
| V3-19-014 | Unterstütze konfigurierbare Modellrollen: | Offen |
| V3-19-016 | - Schnelle Anfrageklassifikation. | Offen |
| V3-19-017 | - Tool-Auswahl. | Offen |
| V3-19-018 | - Normale Antworten. | Offen |
| V3-19-019 | - Dokumentenauswertung. | Offen |
| V3-19-020 | - Komplexe Planung. | Offen |
| V3-19-021 | - Embeddings. | Offen |
| V3-19-022 | - Optionale Vision-Verarbeitung. | Offen |
| V3-19-024 | Mehrere Rollen dürfen dasselbe Modell verwenden. | Offen |
| V3-19-026 | Keine unnötige parallele Modellbelegung. | Offen |
| V3-19-028 | Keine Modellwechsel für jede einfache Anfrage. | Offen |
| V3-19-030 | Native strukturierte Tool Calls bevorzugen. | Offen |
| V3-19-032 | Falls ein Modell diese nicht zuverlässig unterstützt, einen validierten strukturierten Adapter verwenden oder ein geeignetes lokales Modell empfehlen. | Offen |
| V3-19-034 | Keine unkontrollierten Shell-Befehle oder freien SQL-Abfragen durch Modelltexte ausführen. | Offen |
| V3-19-036 | Keine kostenpflichtigen Cloud-Modelle voraussetzen. | Offen |
| V3-19-038 | Optionale OpenAI-kompatible Endpunkte unterstützen. | Offen |
## 20 · Kontextbewusstsein

- **Komponente** Context Engine
- **Implementierungspfad** trc_ai/trc/intelligence/ · geplante Kontext-Module
- **Phase und Abnahme** B, C, E · D, H, K, M
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-20-002 | TRC soll nicht ausschließlich auf ausdrücklich gestellte Fragen reagieren. | Offen |
| V3-20-004 | Implementiere eine zentrale Context Engine. | Offen |
| V3-20-006 | Diese verwaltet einen kompakten, aktuellen und relevanten Kontext aus verfügbaren Systemen. | Offen |
| V3-20-008 | Mögliche Kontextquellen: | Offen |
| V3-20-010 | - Anwesenheit. | Offen |
| V3-20-011 | - Gerätezustände. | Offen |
| V3-20-012 | - Räume. | Offen |
| V3-20-013 | - Temperaturen. | Offen |
| V3-20-014 | - Sonnenstand. | Offen |
| V3-20-015 | - Wetter. | Offen |
| V3-20-016 | - Energieverbrauch. | Offen |
| V3-20-017 | - E-Mails. | Offen |
| V3-20-018 | - Kalender. | Offen |
| V3-20-019 | - Geburtstage. | Offen |
| V3-20-020 | - Aufgaben. | Offen |
| V3-20-021 | - Erinnerungen. | Offen |
| V3-20-022 | - Persönliche Präferenzen. | Offen |
| V3-20-023 | - Relevante Wissensnotizen. | Offen |
| V3-20-024 | - Laufende Projekte. | Offen |
| V3-20-025 | - Systemzustände. | Offen |
| V3-20-027 | Die Context Engine soll ereignisgesteuert oder regelmäßig aktualisiert werden. | Offen |
| V3-20-029 | Nicht bei jeder Benutzeranfrage sämtliche Datenquellen vollständig abfragen. | Offen |
| V3-20-031 | Jeder Kontextwert benötigt: | Offen |
| V3-20-033 | - Herkunft. | Offen |
| V3-20-034 | - Aktualisierungszeitpunkt. | Offen |
| V3-20-035 | - Gültigkeitsdauer. | Offen |
| V3-20-036 | - Berechtigungsbereich. | Offen |
| V3-20-037 | - Verlässlichkeit. | Offen |
| V3-20-039 | Veraltete oder nicht verfügbare Daten dürfen nicht als aktuell dargestellt werden. | Offen |
| V3-20-041 | Die Intelligence Engine muss zusätzliche relevante Informationen auch dann berücksichtigen können, wenn sie nicht ausdrücklich angefragt wurden. | Offen |
| V3-20-043 | Beispiel: | Offen |
| V3-20-045 | Benutzer: „Wie viele E-Mails habe ich heute bekommen?“ | Offen |
| V3-20-047 | Assistent: | Offen |
| V3-20-049 | „Du hast heute 14 E-Mails erhalten. Davon sind fünf ungelesen. Übrigens ist das Wohnzimmerlicht noch eingeschaltet, obwohl der Raum ausreichend hell ist. Soll ich es ausschalten? Außerdem steht nächste Woche ein Geburtstag an.“ | Offen |
| V3-20-051 | Die konkreten Zahlen und Ereignisse müssen aus tatsächlichen Tool-Ergebnissen stammen. | Offen |
| V3-20-053 | Keine fest programmierte Sonderbehandlung genau dieses Beispiels. | Offen |
| V3-20-055 | Nicht bei jeder Antwort zwanghaft zusätzliche Hinweise erzeugen. | Offen |
| V3-20-057 | Hinweise nach Relevanz, Dringlichkeit und Aktualität priorisieren. | Offen |
| V3-20-059 | Bereits gegebene oder abgelehnte Hinweise nicht ständig wiederholen. | Offen |
## 21 · Eigeninitiative und autonome Funktionen

- **Komponente** Eigeninitiative und Policy
- **Implementierungspfad** trc_ai/trc/intelligence/ · geplante Policy-Module
- **Phase und Abnahme** B, C · H, I, J, N, P
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-21-002 | Unterstütze drei Berechtigungsstufen. | Offen |
| V3-21-004 | ## Informieren | Offen |
| V3-21-006 | Relevante Situationen erkennen und mitteilen. | Offen |
| V3-21-008 | ## Vorschlagen | Offen |
| V3-21-010 | Geeignete Aktionen vorschlagen und bei Bedarf auf eine Antwort warten. | Offen |
| V3-21-012 | ## Automatisch handeln | Offen |
| V3-21-014 | Innerhalb ausdrücklich erteilter Berechtigungen selbstständig handeln. | Offen |
| V3-21-016 | Beispiele: | Offen |
| V3-21-018 | - Licht ausschalten, wenn es unnötig eingeschaltet ist. | Offen |
| V3-21-019 | - Jalousien entsprechend freigegebener Regeln steuern. | Offen |
| V3-21-020 | - An Termine erinnern. | Offen |
| V3-21-021 | - Wichtige Nachrichten hervorheben. | Offen |
| V3-21-022 | - Aufgaben vorbereiten. | Offen |
| V3-21-023 | - Berichte erstellen. | Offen |
| V3-21-024 | - Bei Systemproblemen informieren. | Offen |
| V3-21-025 | - Freigegebene Hintergrundaufgaben ausführen. | Offen |
| V3-21-027 | Implementiere eine zentrale, persistente Policy- und Berechtigungsverwaltung. | Offen |
| V3-21-029 | Automatische Aktionen sind standardmäßig deaktiviert, bis sie ausdrücklich freigegeben werden. | Offen |
| V3-21-031 | Sicherheitskritische Aktionen benötigen besondere Regeln. | Offen |
| V3-21-033 | Dazu zählen insbesondere: | Offen |
| V3-21-035 | - Türschlösser. | Offen |
| V3-21-036 | - Garagentore. | Offen |
| V3-21-037 | - Alarmanlagen. | Offen |
| V3-21-038 | - Finanztransaktionen. | Offen |
| V3-21-039 | - Externe Nachrichten. | Offen |
| V3-21-040 | - Datenlöschungen. | Offen |
| V3-21-041 | - Systemkonfigurationsänderungen. | Offen |
| V3-21-043 | Nicht jede normale, ausdrücklich angeforderte Lichtaktion muss nochmals bestätigt werden. | Offen |
| V3-21-045 | Trenne normale Gerätebedienung von autonomen und sicherheitskritischen Aktionen. | Offen |
| V3-21-047 | Bestätigungen müssen an konkrete Aktionen und gültige Zeitfenster gebunden sein. | Offen |
| V3-21-049 | Das LLM darf Berechtigungen niemals selbst erweitern. | Offen |
## 22 · Native Home-Assistant-Integration

- **Komponente** HA Bridge und Assist
- **Implementierungspfad** custom_components/trc_conversation/ · trc_ai/trc/intelligence/home.py
- **Phase und Abnahme** C, D · B, H, I, J, Q, VOICE
- **Abhängigkeit / Einschränkung** Core belegt; physische Geräte und HAOS offen
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-22-002 | Nutze die vorhandenen Home-Assistant-Assist-Funktionen möglichst vollständig. | Offen |
| V3-22-004 | Insbesondere: | Offen |
| V3-22-006 | - Freigegebene Entitäten. | Offen |
| V3-22-007 | - Geräte. | Offen |
| V3-22-008 | - Bereiche. | Offen |
| V3-22-009 | - Räume. | Offen |
| V3-22-010 | - Aliase. | Offen |
| V3-22-011 | - Native Intents. | Offen |
| V3-22-012 | - LLM-Tool-Schnittstellen. | Offen |
| V3-22-013 | - Zustandsänderungen. | Offen |
| V3-22-014 | - Native Aktionen. | Offen |
| V3-22-016 | Prüfe die tatsächlichen APIs der unterstützten Home-Assistant-Version. | Offen |
| V3-22-018 | Keine zweite manuell gepflegte Geräteliste in TRC voraussetzen. | Offen |
| V3-22-020 | Home Assistant bleibt die führende Quelle für Geräte und Assist-Freigaben. | Offen |
| V3-22-022 | TRC verwaltet zusätzliche Assistentenberechtigungen und Autonomiegrenzen, nicht nochmals sämtliche Geräte. | Offen |
| V3-22-024 | Die Integration muss sowohl für Home Assistant Assist als auch für den unabhängigen TRC-Webchat nutzbar sein. | Offen |
| V3-22-026 | Falls hierfür eine abgesicherte native Bridge innerhalb der Home-Assistant-Integration notwendig ist, implementiere diese. | Offen |
| V3-22-028 | Beachte: | Offen |
| V3-22-030 | - Benutzerkontext. | Offen |
| V3-22-031 | - Gerätefreigaben. | Offen |
| V3-22-032 | - Native Berechtigungen. | Offen |
| V3-22-033 | - Ereignisabonnements. | Offen |
| V3-22-034 | - Zustandsabfragen. | Offen |
| V3-22-035 | - Vermeidung rekursiver Conversation-Aufrufe. | Offen |
| V3-22-036 | - Keine doppelten Geräteaktionen. | Offen |
| V3-22-037 | - Fehlerbehandlung. | Offen |
| V3-22-038 | - Verfügbarkeit bei TRC-Ausfall. | Offen |
| V3-22-040 | Unterstütze dynamisch verfügbare Gerätetypen, soweit Home Assistant entsprechende sichere Fähigkeiten bereitstellt. | Offen |
| V3-22-042 | Nicht auf Lampen begrenzen. | Offen |
| V3-22-044 | Beispiele: | Offen |
| V3-22-046 | - Licht. | Offen |
| V3-22-047 | - Jalousien. | Offen |
| V3-22-048 | - Rollläden. | Offen |
| V3-22-049 | - Heizung. | Offen |
| V3-22-050 | - Klima. | Offen |
| V3-22-051 | - Steckdosen. | Offen |
| V3-22-052 | - Mediengeräte. | Offen |
| V3-22-053 | - Sensoren. | Offen |
| V3-22-054 | - Szenen. | Offen |
| V3-22-055 | - Freigegebene Skripte. | Offen |
| V3-22-057 | Bei nicht verfügbarem TRC sollen native Home-Assistant-Funktionen weiterhin nutzbar bleiben. | Offen |
| V3-22-059 | Die tatsächliche Durchsetzung der Assist-Freigaben muss auch für den TRC-Webchat geprüft werden. | Offen |
| V3-22-061 | Nicht davon ausgehen, dass ein gewöhnlicher REST-API-Token automatisch dieselben Gerätebeschränkungen durchsetzt. | Offen |
## 23 · Home-Assistant-Integration und Entwicklungsvarianten

- **Komponente** HA-Integrationsvarianten
- **Implementierungspfad** custom_components/trc_conversation/ · geplante Paketgenerierung
- **Phase und Abnahme** D · Q, S, T, VOICE
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-23-002 | Prüfe, wie die stabile und die Entwicklungsversion der Home-Assistant-Integration konfliktfrei betrieben werden können. | Offen |
| V3-23-004 | Bevorzugt: | Offen |
| V3-23-006 | - Gemeinsamer Integrationsquellcode. | Offen |
| V3-23-007 | - Mehrere konfigurierbare TRC-Endpunkte. | Offen |
| V3-23-008 | - Eindeutige Conversation-Agent-Identitäten. | Offen |
| V3-23-009 | - Getrennte Assist-Pipelines. | Offen |
| V3-23-010 | - Keine doppelte Entwicklung der Integration. | Offen |
| V3-23-012 | Falls eine getrennte Integrationsdomain technisch erforderlich ist, diese ebenfalls aus derselben Codebasis paketieren. | Offen |
| V3-23-014 | Beispielsweise: | Offen |
| V3-23-016 | - Stabil: `trc_conversation`. | Offen |
| V3-23-017 | - Entwicklung: `trc_next_conversation`. | Offen |
| V3-23-019 | Bestehende Integrationskonfigurationen und Assist-Pipelines nicht überschreiben. | Offen |
| V3-23-021 | Bei späterer Übernahme der neuen Architektur in die stabile Version muss die bestehende Integration möglichst regulär aktualisiert werden können. | Offen |
| V3-23-023 | Keine erneute manuelle Einrichtung aller Sprachassistenten voraussetzen. | Offen |
| V3-23-025 | Notwendige Einschränkungen vor der Umsetzung dokumentieren. | Offen |
## 24 · Sprachassistenten

- **Komponente** Sprache
- **Implementierungspfad** custom_components/trc_conversation/ · trc_ai/trc/intelligence/speech.py
- **Phase und Abnahme** C, D · B, R, VOICE
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-24-002 | Verwende die vorhandenen Home-Assistant-Sprachkomponenten. | Offen |
| V3-24-004 | - Whisper für Spracheingabe. | Offen |
| V3-24-005 | - Piper für Sprachausgabe. | Offen |
| V3-24-006 | - Native Assist-Pipelines. | Offen |
| V3-24-008 | Keine weiteren Whisper- oder Piper-Container installieren. | Offen |
| V3-24-010 | Vorhandene Stimmen berücksichtigen: | Offen |
| V3-24-012 | - JARVIS: `de_DE-thorsten-medium`. | Offen |
| V3-24-013 | - FRIDAY: `de_DE-kerstin-medium`. | Offen |
| V3-24-015 | Stimmen möglichst über Home Assistant verwalten. | Offen |
| V3-24-017 | TRC verwaltet Persönlichkeit, Modell, Fähigkeiten, Gedächtnis und Berechtigungen. | Offen |
| V3-24-019 | Sprachantworten müssen natürlich formuliert sein. | Offen |
| V3-24-021 | Keine vorgelesenen Markdown-Symbole, Rohdaten, JSON-Objekte, Quellenmarkierungen oder internen Modellüberlegungen. | Offen |
| V3-24-023 | Untersuche Voice Incubator und vorhandene TRC-Sprachentwicklungen hinsichtlich sinnvoller Optimierungen. | Offen |
| V3-24-025 | Unterstütze Streaming, sofern die tatsächlichen Home-Assistant- und Modell-Schnittstellen dies ermöglichen. | Offen |
| V3-24-027 | Unterscheide: | Offen |
| V3-24-029 | - Streaming der Modellantwort. | Offen |
| V3-24-030 | - Streaming an die Chatoberfläche. | Offen |
| V3-24-031 | - Streaming über die Home-Assistant-Integration. | Offen |
| V3-24-032 | - Tatsächliche frühzeitige Sprachausgabe. | Offen |
| V3-24-034 | Keine Streaming-Fähigkeiten behaupten, die nicht real implementiert und getestet wurden. | Offen |
| V3-24-036 | Keine unnötigen neuen Sprachkomponenten oder Firmware-Projekte. | Offen |
## 25 · Gedächtnissystem

- **Komponente** Gedächtnis
- **Implementierungspfad** trc_ai/migrations/ · geplante Gedächtnis-Module
- **Phase und Abnahme** B, D · K, O, P, W
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-25-002 | Implementiere ein eigenständiges, strukturiertes Gedächtnissystem. | Offen |
| V3-25-004 | Unterscheide: | Offen |
| V3-25-006 | - Kurzfristigen Gesprächskontext. | Offen |
| V3-25-007 | - Persistente Chatverläufe. | Offen |
| V3-25-008 | - Langfristige persönliche Informationen. | Offen |
| V3-25-009 | - Benutzerpräferenzen. | Offen |
| V3-25-010 | - Projektwissen. | Offen |
| V3-25-011 | - Aufgabenbezogene Zwischenergebnisse. | Offen |
| V3-25-012 | - Ereignisse. | Offen |
| V3-25-013 | - Dokumentenwissen. | Offen |
| V3-25-015 | PostgreSQL bleibt die führende strukturierte Datenquelle. | Offen |
| V3-25-017 | Qdrant kann semantische Gedächtnissuche unterstützen. | Offen |
| V3-25-019 | Gedächtnis und Dokumenten-RAG sind nicht dasselbe. | Offen |
| V3-25-021 | Das Gedächtnis benötigt: | Offen |
| V3-25-023 | - Herkunft. | Offen |
| V3-25-024 | - Erstellungszeitpunkt. | Offen |
| V3-25-025 | - Aktualisierungszeitpunkt. | Offen |
| V3-25-026 | - Gültigkeit. | Offen |
| V3-25-027 | - Berechtigungsbereich. | Offen |
| V3-25-028 | - Änderungs- und Löschmöglichkeiten. | Offen |
| V3-25-029 | - Konfliktbehandlung. | Offen |
| V3-25-031 | Keine unkontrollierte Speicherung sämtlicher Gesprächsinhalte als dauerhafte Fakten. | Offen |
| V3-25-033 | Benutzer müssen gespeicherte Informationen einsehen, bearbeiten und löschen können. | Offen |
| V3-25-035 | JARVIS und FRIDAY dürfen gemeinsame und getrennte Gedächtnisbereiche verwenden. | Offen |
## 26 · Wissensdatenbank und RAG

- **Komponente** RAG
- **Implementierungspfad** trc_ai/trc/rag/
- **Phase und Abnahme** C · E, F, M, AF, AJ
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-26-002 | Übernimm das vorhandene funktionierende RAG-System, sofern die Architekturprüfung dies bestätigt. | Offen |
| V3-26-004 | Erhalte: | Offen |
| V3-26-006 | - PostgreSQL. | Offen |
| V3-26-007 | - Qdrant. | Offen |
| V3-26-008 | - BGE-M3. | Offen |
| V3-26-009 | - Volltextsuche. | Offen |
| V3-26-010 | - Hybride Suche. | Offen |
| V3-26-011 | - Reranking. | Offen |
| V3-26-012 | - Dokumentenidentitäten. | Offen |
| V3-26-013 | - Quellenangaben. | Offen |
| V3-26-014 | - Änderungserkennung. | Offen |
| V3-26-015 | - Fehlerwiederholung. | Offen |
| V3-26-016 | - Löschschutz. | Offen |
| V3-26-017 | - Wiederherstellung des Vektorindex. | Offen |
| V3-26-019 | PostgreSQL bleibt die führende Datenquelle. | Offen |
| V3-26-021 | Qdrant muss wiederherstellbar sein. | Offen |
| V3-26-023 | Unterstützte Quellen: | Offen |
| V3-26-025 | - Permanente Dokumentuploads. | Offen |
| V3-26-026 | - Temporäre Chat-Anhänge. | Offen |
| V3-26-027 | - SMB-Dokumenteneingangsordner. | Offen |
| V3-26-028 | - Lesende synchronisierte Dokumentquellen. | Offen |
| V3-26-029 | - Obsidian-Vaults. | Offen |
| V3-26-030 | - Später Nextcloud. | Offen |
| V3-26-031 | - Weitere zugelassene Dokumentquellen. | Offen |
| V3-26-033 | Unterstützte Dateitypen entsprechend vorhandener Implementierung: | Offen |
| V3-26-035 | - Markdown. | Offen |
| V3-26-036 | - TXT. | Offen |
| V3-26-037 | - PDF. | Offen |
| V3-26-038 | - Scan-PDF. | Offen |
| V3-26-039 | - DOCX. | Offen |
| V3-26-040 | - XLSX. | Offen |
| V3-26-041 | - CSV. | Offen |
| V3-26-042 | - TSV. | Offen |
| V3-26-043 | - Bilder mit OCR. | Offen |
| V3-26-045 | OCR, Office-Verarbeitung und weitere aufwendige Dienste nur bei Bedarf ausführen. | Offen |
| V3-26-047 | Dokumentenverarbeitung und Chat müssen ressourcenschonend koordiniert werden. | Offen |
| V3-26-049 | Die Wissenssuche muss ein dynamisch auswählbares Tool der Intelligence Engine sein. | Offen |
| V3-26-051 | Quellenangaben müssen tatsächlich auf verwendete Dokumente und relevante Abschnitte verweisen. | Offen |
| V3-26-053 | Keine erfundenen Quellen. | Offen |
## 27 · Intelligentes Dokumentenverständnis

- **Komponente** Dokumentenverständnis
- **Implementierungspfad** trc_ai/trc/rag/ · trc_ai/trc/intelligence/
- **Phase und Abnahme** C · E, X, Y, Z, AJ
- **Abhängigkeit / Einschränkung** Positions- und Kontextzugriff offen
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-27-002 | Die bisherige reine RAG-Zitatsuche ist für das Endziel unzureichend. | Offen |
| V3-27-004 | TRC muss Dokumente nicht nur durchsuchen, sondern anhand der Benutzeranfrage sinnvoll auswerten können. | Offen |
| V3-27-006 | Unterstütze insbesondere: | Offen |
| V3-27-008 | - Inhaltliche Fragen. | Offen |
| V3-27-009 | - Zusammenfassungen. | Offen |
| V3-27-010 | - Erklärungen in einfacher Sprache. | Offen |
| V3-27-011 | - Interpretation einzelner Abschnitte. | Offen |
| V3-27-012 | - Gezielte Seitenabfragen. | Offen |
| V3-27-013 | - Gezielte Kapitelabfragen. | Offen |
| V3-27-014 | - Ersten und letzten Abschnitt abrufen. | Offen |
| V3-27-015 | - Vollständige Dokumente zusammenfassen. | Offen |
| V3-27-016 | - Mehrere Dokumente vergleichen. | Offen |
| V3-27-017 | - Widersprüche erkennen. | Offen |
| V3-27-018 | - Tabellen auswerten. | Offen |
| V3-27-019 | - Folgefragen zum selben Dokument. | Offen |
| V3-27-020 | - Informationen aus mehreren Dokumenten kombinieren. | Offen |
| V3-27-022 | Implementiere geeignete Dokument-Tools, beispielsweise für: | Offen |
| V3-27-024 | - Dokumente finden. | Offen |
| V3-27-025 | - Dokumentmetadaten abrufen. | Offen |
| V3-27-026 | - Dokumentstruktur abrufen. | Offen |
| V3-27-027 | - Semantische Suche innerhalb eines Dokuments. | Offen |
| V3-27-028 | - Gezielte Seiten und Abschnitte abrufen. | Offen |
| V3-27-029 | - Benachbarte Segmente abrufen. | Offen |
| V3-27-030 | - Dokumentanfang und Dokumentende abrufen. | Offen |
| V3-27-031 | - Vollständige Textextraktion abrufen. | Offen |
| V3-27-032 | - Größere Dokumente abschnittsweise zusammenfassen. | Offen |
| V3-27-034 | Die konkreten Schnittstellen anhand der vorhandenen Datenstruktur entwerfen. | Offen |
| V3-27-036 | Speichere beziehungsweise erhalte, soweit technisch verfügbar: | Offen |
| V3-27-038 | - Stabile Dokument-ID. | Offen |
| V3-27-039 | - Dokumentversion. | Offen |
| V3-27-040 | - Dateiname. | Offen |
| V3-27-041 | - Originalpfad. | Offen |
| V3-27-042 | - Seitenzahl. | Offen |
| V3-27-043 | - Abschnittsstruktur. | Offen |
| V3-27-044 | - Überschriften. | Offen |
| V3-27-045 | - Reihenfolge der Segmente. | Offen |
| V3-27-046 | - Tabellenstruktur. | Offen |
| V3-27-047 | - Herkunft und Position jedes Segments. | Offen |
| V3-27-049 | Falls keine echte Abschnittsstruktur extrahierbar ist, muss TRC dies berücksichtigen und darf nicht einfach einen beliebigen semantischen Treffer als letzten Abschnitt bezeichnen. | Offen |
| V3-27-051 | ## Gesprächskontext | Offen |
| V3-27-053 | Wenn der Benutzer zuvor über einen Mietvertrag gesprochen hat und anschließend fragt: | Offen |
| V3-27-055 | „Was steht ungefähr im letzten Abschnitt?“ | Offen |
| V3-27-057 | muss TRC das gemeinte Dokument anhand des Gesprächskontexts erkennen. | Offen |
| V3-27-059 | Bei mehreren tatsächlich infrage kommenden Dokumenten gezielt nachfragen. | Offen |
| V3-27-061 | Keine erneute vollständige Dokumentbezeichnung verlangen, wenn die Referenz eindeutig ist. | Offen |
| V3-27-063 | ## Antwortgenerierung | Offen |
| V3-27-065 | Entferne die bisherige generelle Beschränkung auf maximal drei wörtliche Zitate. | Offen |
| V3-27-067 | Das Modell soll natürliche, verständliche Antworten auf Grundlage der tatsächlich abgerufenen Belege formulieren. | Offen |
| V3-27-069 | Wörtliche Zitate sind optional und insbesondere dann sinnvoll, wenn der Benutzer ausdrücklich nach dem genauen Wortlaut fragt. | Offen |
| V3-27-071 | Quellenangaben ergänzen die Antwort, ersetzen sie aber nicht. | Offen |
| V3-27-073 | Die bisherige Validierung wörtlicher Zitate darf nicht einfach ersatzlos durch unkontrollierte freie Generierung ersetzt werden. | Offen |
| V3-27-075 | Implementiere geeignete Prüfungen für: | Offen |
| V3-27-077 | - Gültige Quellenreferenzen. | Offen |
| V3-27-078 | - Übereinstimmung zentraler Fakten mit den Belegen. | Offen |
| V3-27-079 | - Fehlende Informationen. | Offen |
| V3-27-080 | - Unsicherheit. | Offen |
| V3-27-081 | - Widersprüche. | Offen |
| V3-27-082 | - Unzulässige erfundene Inhalte. | Offen |
| V3-27-084 | ## Große Dokumente | Offen |
| V3-27-086 | Nicht jedes vollständige Dokument unkontrolliert in den Modellkontext laden. | Offen |
| V3-27-088 | Bei kleinen Dokumenten kann eine vollständige Auswertung sinnvoll sein. | Offen |
| V3-27-090 | Bei großen Dokumenten: | Offen |
| V3-27-092 | - Dokumentstruktur verwenden. | Offen |
| V3-27-093 | - Relevante Abschnitte auswählen. | Offen |
| V3-27-094 | - Abschnittsweise verarbeiten. | Offen |
| V3-27-095 | - Ergebnisse zusammenführen. | Offen |
| V3-27-096 | - Kontext- und Ressourcenlimits berücksichtigen. | Offen |
| V3-27-098 | Die Intelligence Engine entscheidet anhand der Aufgabe, ob semantische Suche, gezielter Positionsabruf oder vollständige Dokumentauswertung erforderlich ist. | Offen |
## 28 · Dokumenten-Watcher als Eingangsordner

- **Komponente** Eingang und Originalspeicher
- **Implementierungspfad** trc_ai/trc/rag/ · trc_ai/migrations/ · trc_ai/config.yaml
- **Phase und Abnahme** A, C, D · AA–AE, AH, AI
- **Abhängigkeit / Einschränkung** Mount, SMB-Konkurrenz und Bereinigung abstimmen
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-28-002 | Der bisherige Watcher funktioniert als lesende Dokumentquelle. | Offen |
| V3-28-004 | Der Benutzer möchte den SMB-Watcher künftig als echten Dokumenteneingangsordner verwenden. | Offen |
| V3-28-006 | Beispiel: | Offen |
| V3-28-008 | `/share/trc-knowledge` | Offen |
| V3-28-010 | Der tatsächlich konfigurierte Pfad muss übernommen beziehungsweise konfigurierbar sein. | Offen |
| V3-28-012 | ## Gewünschter Ablauf | Offen |
| V3-28-014 | 1. Benutzer legt eine PDF oder andere unterstützte Datei in den Eingangsordner. | Offen |
| V3-28-015 | 2. Watcher erkennt die Datei. | Offen |
| V3-28-016 | 3. Watcher prüft, ob der Kopiervorgang abgeschlossen ist. | Offen |
| V3-28-017 | 4. Originaldatei wird in den permanenten internen TRC-Dokumentenspeicher übernommen. | Offen |
| V3-28-018 | 5. Vollständigkeit und Integrität der Kopie werden überprüft. | Offen |
| V3-28-019 | 6. Dokument wird extrahiert und verarbeitet. | Offen |
| V3-28-020 | 7. Segmente werden erzeugt. | Offen |
| V3-28-021 | 8. Embeddings werden erzeugt. | Offen |
| V3-28-022 | 9. PostgreSQL und Qdrant werden konsistent aktualisiert. | Offen |
| V3-28-023 | 10. Erfolgreiche Indexierung wird überprüft. | Offen |
| V3-28-024 | 11. Dokumentauftrag wird als erfolgreich abgeschlossen markiert. | Offen |
| V3-28-025 | 12. Ursprüngliche Datei wird aus dem Eingangsordner entfernt. | Offen |
| V3-28-027 | Der Eingangsordner soll nach erfolgreicher Verarbeitung wieder leer beziehungsweise frei von erfolgreich übernommenen Dateien sein. | Offen |
| V3-28-029 | Die Originaldatei bleibt dauerhaft innerhalb von TRC erhalten. | Offen |
| V3-28-031 | Die Wissensdatenbank darf nicht ausschließlich aus extrahiertem Text und Vektoren bestehen, wenn dadurch das ursprüngliche Dokument verloren geht. | Offen |
| V3-28-033 | ## Permanenter Dokumentenspeicher | Offen |
| V3-28-035 | Verwende einen geeigneten persistenten Speicherbereich innerhalb von `/data`. | Offen |
| V3-28-037 | Die tatsächliche Verzeichnisstruktur anhand der vorhandenen Upload- und Dokumentenarchitektur festlegen. | Offen |
| V3-28-039 | Erhalte: | Offen |
| V3-28-041 | - Originaldatei. | Offen |
| V3-28-042 | - Ursprünglichen Dateinamen. | Offen |
| V3-28-043 | - Ursprünglichen relativen Pfad. | Offen |
| V3-28-044 | - Dokument-ID. | Offen |
| V3-28-045 | - Prüfsumme. | Offen |
| V3-28-046 | - Dateigröße. | Offen |
| V3-28-047 | - Importzeitpunkt. | Offen |
| V3-28-048 | - Dokumentversion. | Offen |
| V3-28-049 | - Verarbeitungsstatus. | Offen |
| V3-28-051 | Die Dokumentenverwaltung muss den Zugriff auf das gespeicherte Original ermöglichen. | Offen |
| V3-28-053 | Unterstütze: | Offen |
| V3-28-055 | - Anzeigen. | Offen |
| V3-28-056 | - Herunterladen. | Offen |
| V3-28-057 | - Neuindexieren. | Offen |
| V3-28-058 | - Gezielt löschen. | Offen |
| V3-28-059 | - Wiederherstellen aus Backup. | Offen |
| V3-28-061 | ## Sicherheits- und Integritätsanforderungen | Offen |
| V3-28-063 | Eine Eingangsdatei darf niemals entfernt werden, bevor ihre vollständige dauerhafte Übernahme und erfolgreiche Indexierung nachgewiesen wurden. | Offen |
| V3-28-065 | Bei folgenden Situationen bleibt die Eingangsdatei erhalten: | Offen |
| V3-28-067 | - Datei wird noch kopiert. | Offen |
| V3-28-068 | - Dateiformat nicht unterstützt. | Offen |
| V3-28-069 | - Dateigröße überschreitet Grenzen. | Offen |
| V3-28-070 | - OCR schlägt fehl. | Offen |
| V3-28-071 | - Extraktion schlägt fehl. | Offen |
| V3-28-072 | - Ollama ist nicht erreichbar. | Offen |
| V3-28-073 | - PostgreSQL ist nicht erreichbar. | Offen |
| V3-28-074 | - Qdrant ist nicht erreichbar. | Offen |
| V3-28-075 | - Indexierung ist unvollständig. | Offen |
| V3-28-076 | - Permanenter Speicher ist voll. | Offen |
| V3-28-077 | - Prüfsumme stimmt nicht überein. | Offen |
| V3-28-078 | - Datei wurde während der Verarbeitung verändert. | Offen |
| V3-28-079 | - Prozess wurde unterbrochen. | Offen |
| V3-28-080 | - Erfolgreicher Abschluss kann nicht sicher festgestellt werden. | Offen |
| V3-28-082 | Verwende eine persistente Importzustandsmaschine. | Offen |
| V3-28-084 | Mögliche Zustände: | Offen |
| V3-28-086 | - Erkannt. | Offen |
| V3-28-087 | - Wartet auf vollständige Datei. | Offen |
| V3-28-088 | - Übernahme läuft. | Offen |
| V3-28-089 | - Original gespeichert. | Offen |
| V3-28-090 | - Verarbeitung läuft. | Offen |
| V3-28-091 | - Indexiert. | Offen |
| V3-28-092 | - Abschlussprüfung. | Offen |
| V3-28-093 | - Bereinigung ausstehend. | Offen |
| V3-28-094 | - Abgeschlossen. | Offen |
| V3-28-095 | - Fehlgeschlagen. | Offen |
| V3-28-097 | Die konkreten Zustände sinnvoll in die bestehende Jobarchitektur integrieren. | Offen |
| V3-28-099 | Wenn die Indexierung erfolgreich war, aber das Entfernen der Eingangsdatei fehlschlägt, darf das Dokument nicht erneut vollständig importiert werden. | Offen |
| V3-28-101 | Stattdessen die Bereinigung kontrolliert wiederholen. | Offen |
| V3-28-103 | Bei Neustarts müssen unvollständige Aufträge sicher wiederaufgenommen werden können. | Offen |
| V3-28-105 | ## Dateisystemberechtigungen | Offen |
| V3-28-107 | Die bestehende HAOS-Konfiguration verwendet `share:ro`. | Offen |
| V3-28-109 | Für den neuen Eingangsordner ist ein gezielt begrenzter Schreibzugriff erforderlich. | Offen |
| V3-28-111 | Prüfe die tatsächlich verfügbaren HAOS-Mount- und Berechtigungsmechanismen. | Offen |
| V3-28-113 | Keine unnötige Freigabe weiterer Verzeichnisse. | Offen |
| V3-28-115 | Falls HAOS nur eine breitere beschreibbare Freigabe ermöglicht, muss diese Einschränkung ausdrücklich dokumentiert und durch geeignete interne Pfadvalidierung, minimale Prozessrechte und weitere Schutzmaßnahmen begrenzt werden. | Offen |
| V3-28-117 | Bei wesentlicher Erweiterung der Schreibberechtigungen vorher Rücksprache halten. | Offen |
| V3-28-119 | Keine Verarbeitung von Symlinks, Pfadtraversierung oder Dateien außerhalb des freigegebenen Eingangsbereichs. | Offen |
| V3-28-121 | ## Abgrenzung zu synchronisierten Wissensquellen | Offen |
| V3-28-123 | Das automatische Entfernen gilt ausschließlich für ausdrücklich als Eingangsordner konfigurierte Quellen. | Offen |
| V3-28-125 | Es gilt niemals automatisch für: | Offen |
| V3-28-127 | - Obsidian-Vaults. | Offen |
| V3-28-128 | - CouchDB. | Offen |
| V3-28-129 | - Nextcloud. | Offen |
| V3-28-130 | - Externe Dokumentarchive. | Offen |
| V3-28-131 | - Lesende SMB-Wissensquellen. | Offen |
| V3-28-132 | - Andere synchronisierte Verzeichnisse. | Offen |
| V3-28-134 | Diese Quellen bleiben lesend beziehungsweise verwenden ihre ausdrücklich definierten Synchronisationsregeln. | Offen |
| V3-28-136 | ## Stabile und Entwicklungsversion | Offen |
| V3-28-138 | Beide Varianten dürfen nicht gleichzeitig denselben produktiven Eingangsordner verarbeiten und bereinigen. | Offen |
| V3-28-140 | Verwende getrennte Eingangsordner oder eine andere nachweisbar konfliktfreie Lösung. | Offen |
| V3-28-142 | Bei der Migration der Konfiguration muss der produktive Watcher in der Entwicklungsvariante zunächst deaktiviert bleiben beziehungsweise auf einen getrennten Testordner zeigen. | Offen |
| V3-28-144 | Keine unbeabsichtigte Entfernung produktiver Dateien durch die Entwicklungsvariante. | Offen |
## 29 · Obsidian-Integration

- **Komponente** Obsidian
- **Implementierungspfad** trc_ai/trc/obsidian/ · trc_ai/trc/rag/
- **Phase und Abnahme** A, C · AE, AF, OBS
- **Abhängigkeit / Einschränkung** Legacy-CI grün; Next-Anbindung offen
- **Vorhandene Evidenz** Legacy v0.7.0 CI

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-29-002 | Übernimm die bereits laufende beziehungsweise inzwischen abgeschlossene Obsidian-Entwicklung. | Offen |
| V3-29-004 | Keine zweite unabhängige Implementierung bauen. | Offen |
| V3-29-006 | Prüfe: | Offen |
| V3-29-008 | - Tatsächlichen Branch. | Offen |
| V3-29-009 | - Tatsächlichen Commit. | Offen |
| V3-29-010 | - Vorhandenen Quellcode. | Offen |
| V3-29-011 | - Implementierte Funktionen. | Offen |
| V3-29-012 | - Tests. | Offen |
| V3-29-013 | - Bekannte Einschränkungen. | Offen |
| V3-29-015 | Die Obsidian-Anbindung soll anschließend als reguläre Wissensquelle und Fähigkeit der Intelligence Engine verfügbar sein. | Offen |
| V3-29-017 | Vorhandene CouchDB weiterverwenden. | Offen |
| V3-29-019 | Technische Referenz: | Offen |
| V3-29-021 | https://github.com/vrtmrz/obsidian-livesync | Offen |
| V3-29-023 | Prüfe die tatsächliche Verfügbarkeit, Kompatibilität und Funktionsweise der LiveSync-CLI beziehungsweise anderer geeigneter Schnittstellen. | Offen |
| V3-29-025 | Unterstütze: | Offen |
| V3-29-027 | - Mehrere Vaults. | Offen |
| V3-29-028 | - Setup-URI-Import. | Offen |
| V3-29-029 | - Manuelle Einrichtung. | Offen |
| V3-29-030 | - Verschlüsselte Vaults. | Offen |
| V3-29-031 | - Individuelle CouchDB-Datenbanken. | Offen |
| V3-29-032 | - Automatische Synchronisation. | Offen |
| V3-29-033 | - Lokale persistente Vault-Spiegel. | Offen |
| V3-29-034 | - Hash-basierte Indexierung. | Offen |
| V3-29-035 | - Dateifilter. | Offen |
| V3-29-036 | - Quellenangaben. | Offen |
| V3-29-037 | - Statusanzeigen. | Offen |
| V3-29-038 | - Fehlerbehandlung. | Offen |
| V3-29-040 | Die Synchronisation muss nachweisbar ausschließlich lesend gegenüber den ursprünglichen Vault-Daten sein. | Offen |
| V3-29-042 | Keine unkontrollierte bidirektionale CLI-Synchronisation. | Offen |
| V3-29-044 | Keine Originalnotizen ändern oder löschen. | Offen |
| V3-29-046 | Konfigurationsdateien, Zugangsdaten und interne LiveSync-Datenbanken niemals indexieren. | Offen |
| V3-29-048 | Bei Ausfall oder unvollständiger Synchronisation bisherigen Wissensstand erhalten. | Offen |
| V3-29-050 | Verwaltung vollständig im TRC Control Center. | Offen |
| V3-29-052 | Unterstütze sinnvolle Metadaten wie: | Offen |
| V3-29-054 | - Vault-Name. | Offen |
| V3-29-055 | - Notizpfad. | Offen |
| V3-29-056 | - Überschriften. | Offen |
| V3-29-057 | - Tags. | Offen |
| V3-29-058 | - Frontmatter. | Offen |
| V3-29-059 | - Interne Verlinkungen. | Offen |
| V3-29-060 | - Änderungszeitpunkt. | Offen |
| V3-29-062 | Die vorhandene RAG-Infrastruktur verwenden. | Offen |
| V3-29-064 | Keine separate zweite Wissensdatenbank nur für Obsidian entwickeln. | Offen |
| V3-29-066 | Falls eine sichere Einwegsynchronisation noch nicht realisierbar ist, die Einschränkung ausdrücklich dokumentieren und keine unsichere Implementierung als funktionsfähig veröffentlichen. | Offen |
| V3-29-068 | Obsidian-Dateien dürfen niemals durch die automatische Bereinigung des Dokumenteneingangsordners gelöscht werden. | Offen |
## 30 · n8n und Hintergrundautomatisierung

- **Komponente** n8n
- **Implementierungspfad** n8n/ · contracts/ · trc_ai/trc/storage.py
- **Phase und Abnahme** C–E · O, S, U
- **Abhängigkeit / Einschränkung** CI testet n8n 2.49.7; 2.47.3 offen
- **Vorhandene Evidenz** Legacy-CI und lokale n8n-Prüfung

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-30-002 | Die vorhandene n8n-Installation bleibt bestehen. | Offen |
| V3-30-004 | Zuletzt eingesetzte Version: 2.47.3. | Offen |
| V3-30-006 | Vorhandene Workflow-Pakete und lokale Änderungen erhalten. | Offen |
| V3-30-008 | Keine Neuinstallation oder pauschale Neuimporte durchführen. | Offen |
| V3-30-010 | Insbesondere schützen: | Offen |
| V3-30-012 | - Bestehende Credentials. | Offen |
| V3-30-013 | - Data Tables. | Offen |
| V3-30-014 | - Workflow-IDs. | Offen |
| V3-30-015 | - Veröffentlichte Workflows. | Offen |
| V3-30-016 | - Lokale Datumsformatkorrekturen. | Offen |
| V3-30-017 | - Native Bearer-Authentifizierung. | Offen |
| V3-30-018 | - Importwarteschlangen. | Offen |
| V3-30-019 | - Historische Daten. | Offen |
| V3-30-021 | Erhalte die vorhandenen API-Verträge möglichst kompatibel. | Offen |
| V3-30-023 | Die Intelligence Engine muss freigegebene n8n-Workflows als Tools nutzen können. | Offen |
| V3-30-025 | n8n übernimmt insbesondere: | Offen |
| V3-30-027 | - Regelmäßige Datensynchronisation. | Offen |
| V3-30-028 | - Deterministische Hintergrundabläufe. | Offen |
| V3-30-029 | - Datenimporte. | Offen |
| V3-30-030 | - Berichte. | Offen |
| V3-30-031 | - Benachrichtigungen. | Offen |
| V3-30-032 | - Zeitgesteuerte Aufgaben. | Offen |
| V3-30-034 | Keine unnötigen LLM-Aufrufe für deterministische Prozesse. | Offen |
| V3-30-036 | n8n muss auch bei einem TRC-Ausfall grundsätzlich weiterarbeiten können. | Offen |
| V3-30-038 | Keine unkontrollierte doppelte Ausführung von Workflows durch stabile und Entwicklungsversion. | Offen |
| V3-30-040 | Die bestehende Produktivversion bleibt während der Entwicklung das reguläre n8n-Ziel. | Offen |
| V3-30-042 | Für Tests der Entwicklungsvariante einen sicheren Testmodus, kontrollierte Datenimporte oder gezielte Testaufrufe verwenden. | Offen |
| V3-30-044 | Keine produktiven Benachrichtigungen oder Aktionen doppelt ausführen. | Offen |
| V3-30-046 | Bei späterem Wechsel auf die neue stabile Architektur möglichst dieselben API-Endpunkte und Zugangsdaten erhalten. | Offen |
| V3-30-048 | Keine vollständige Neukonfiguration der bestehenden n8n-Workflows. | Offen |
## 31 · Datenquellen und Integrationen

- **Komponente** Dienste
- **Implementierungspfad** n8n/ · geplante Registry-Adapter
- **Phase und Abnahme** C, E · B–H, L, M, OBS, U
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-31-002 | Die Zielarchitektur muss folgende Systeme berücksichtigen. | Offen |
| V3-31-004 | ## Home Assistant | Offen |
| V3-31-006 | Native Geräte-, Sensor- und Automatisierungsfunktionen. | Offen |
| V3-31-008 | ## Google | Offen |
| V3-31-010 | - Gmail. | Offen |
| V3-31-011 | - Kalender. | Offen |
| V3-31-012 | - Tasks. | Offen |
| V3-31-014 | ## Obsidian | Offen |
| V3-31-016 | Persönliches Wissen und Notizen. | Offen |
| V3-31-018 | ## Nextcloud | Offen |
| V3-31-020 | Dateien, Kalender und gegebenenfalls weitere verfügbare Funktionen. | Offen |
| V3-31-022 | ## Nextcloud Talk | Offen |
| V3-31-024 | Nachrichten, Sprachnachrichten und spätere Live-Sprachkommunikation. | Offen |
| V3-31-026 | ## Marktdaten | Offen |
| V3-31-028 | - Gold. | Offen |
| V3-31-029 | - Silber. | Offen |
| V3-31-030 | - NVIDIA. | Offen |
| V3-31-031 | - AMD. | Offen |
| V3-31-032 | - Microsoft. | Offen |
| V3-31-033 | - Alphabet. | Offen |
| V3-31-034 | - IonQ. | Offen |
| V3-31-035 | - Rigetti. | Offen |
| V3-31-036 | - D-Wave. | Offen |
| V3-31-037 | - Bitcoin. | Offen |
| V3-31-038 | - Ethereum. | Offen |
| V3-31-039 | - Solana. | Offen |
| V3-31-040 | - EZB-Wechselkurse. | Offen |
| V3-31-042 | ## Recherche | Offen |
| V3-31-044 | - KI-Nachrichten. | Offen |
| V3-31-045 | - Quantencomputing. | Offen |
| V3-31-046 | - Wissenschaftliche Veröffentlichungen. | Offen |
| V3-31-047 | - Technologie. | Offen |
| V3-31-048 | - Internetrecherche über geeignete kostenlose Schnittstellen. | Offen |
| V3-31-050 | ## Hermes | Offen |
| V3-31-052 | Spätere optionale Ausführung besonders komplexer Aufgaben. | Offen |
| V3-31-054 | Hermes dient bereits jetzt als funktionale und technische Referenz. | Offen |
| V3-31-056 | Keine zwingende Abhängigkeit von Hermes für normale TRC-Anfragen. | Offen |
| V3-31-058 | Falls Änderungen an Hermes erforderlich werden, diese ausschließlich nach Freigabe in einem separaten Entwicklungsbranch vornehmen. | Offen |
| V3-31-060 | ## Beeper | Offen |
| V3-31-062 | Spätere Kommunikationsintegration. | Offen |
| V3-31-064 | Hermes und Beeper bleiben in der praktischen Inbetriebnahme zunächst zurückgestellt. | Offen |
| V3-31-066 | Google und Nextcloud müssen architektonisch berücksichtigt werden, benötigen aber noch keine vollständige produktive Einrichtung. | Offen |
| V3-31-068 | Noch nicht konfigurierte Integrationen müssen sauber als nicht verfügbar dargestellt werden. | Offen |
| V3-31-070 | Keine erfundenen Daten, simulierten produktiven Ergebnisse oder vorgetäuschten Integrationen. | Offen |
| V3-31-072 | Keine kostenpflichtigen Anbieter oder zeitlich begrenzten Testtarife voraussetzen. | Offen |
## 32 · Marktdaten und strukturierte Informationen

- **Komponente** Marktdaten
- **Implementierungspfad** trc_ai/trc/intelligence/market.py · trc_ai/migrations/
- **Phase und Abnahme** C, D · G, O, REG, U
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-32-002 | Übernimm vorhandene historische Marktdaten und Importmechanismen. | Offen |
| V3-32-004 | Erhalte die bereits importierten mehrjährigen Kursdaten. | Offen |
| V3-32-006 | Unterscheide: | Offen |
| V3-32-008 | - Spotpreise. | Offen |
| V3-32-009 | - Tageskurse. | Offen |
| V3-32-010 | - Referenzkurse. | Offen |
| V3-32-011 | - Händlerpreise. | Offen |
| V3-32-012 | - Währungen. | Offen |
| V3-32-013 | - Einheiten. | Offen |
| V3-32-014 | - Zeitstempel. | Offen |
| V3-32-015 | - Datenquellen. | Offen |
| V3-32-016 | - Datenqualität. | Offen |
| V3-32-018 | Strukturierte Daten über kontrollierte Datenbankabfragen bereitstellen. | Offen |
| V3-32-020 | Keine semantische RAG-Suche für exakte Kursberechnungen erzwingen. | Offen |
| V3-32-022 | Keine freien SQL-Befehle des LLM ausführen. | Offen |
| V3-32-024 | Korrigiere bekannte Schwächen: | Offen |
| V3-32-026 | - Deutsche zusammengesetzte Begriffe wie Goldpreis erkennen. | Offen |
| V3-32-027 | - Keine falschen Symbole aus vorherigem Gesprächskontext übernehmen. | Offen |
| V3-32-028 | - Historische und aktuelle Kursserien sinnvoll unterscheiden. | Offen |
| V3-32-029 | - Zeiträume korrekt auswählen. | Offen |
| V3-32-030 | - Veraltete Kurse kennzeichnen. | Offen |
| V3-32-031 | - Preise angemessen formatieren. | Offen |
| V3-32-032 | - Keine erfundenen Datenquellen. | Offen |
| V3-32-033 | - Keine Vermischung von Spot- und Tageskursen ohne Kennzeichnung. | Offen |
| V3-32-035 | Marktdaten, Kalender, E-Mails und andere strukturierte Daten müssen reguläre Tools der Intelligence Engine sein. | Offen |
| V3-32-037 | Datenanbieter und Datenquellen sollen konfigurierbar und austauschbar bleiben. | Offen |
## 33 · Aufgaben- und Ereignissystem

- **Komponente** Aufgaben und Ereignisse
- **Implementierungspfad** trc_ai/migrations/ · geplante Job-Module
- **Phase und Abnahme** B, C, E · G–J, N, AG
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-33-002 | Implementiere eine persistente Aufgabenverwaltung. | Offen |
| V3-33-004 | Aufgaben benötigen: | Offen |
| V3-33-006 | - ID. | Offen |
| V3-33-007 | - Benutzer und Assistent. | Offen |
| V3-33-008 | - Ziel. | Offen |
| V3-33-009 | - Status. | Offen |
| V3-33-010 | - Priorität. | Offen |
| V3-33-011 | - Zwischenergebnisse. | Offen |
| V3-33-012 | - Fortschritt. | Offen |
| V3-33-013 | - Abhängigkeiten. | Offen |
| V3-33-014 | - Ausführungsbudget. | Offen |
| V3-33-015 | - Wiederholungsregeln. | Offen |
| V3-33-016 | - Abbruchmöglichkeit. | Offen |
| V3-33-017 | - Fehlerdetails. | Offen |
| V3-33-018 | - Berechtigungen. | Offen |
| V3-33-020 | Unterstütze: | Offen |
| V3-33-022 | - Sofortige Aufgaben. | Offen |
| V3-33-023 | - Hintergrundaufgaben. | Offen |
| V3-33-024 | - Geplante Aufgaben. | Offen |
| V3-33-025 | - Wiederkehrende Aufgaben. | Offen |
| V3-33-026 | - Ereignisbasierte Aufgaben. | Offen |
| V3-33-028 | Aufgaben müssen Neustarts überstehen. | Offen |
| V3-33-030 | Keine unkontrollierte Wiederholung bereits ausgeführter Aktionen. | Offen |
| V3-33-032 | Verwende Idempotenz, Leases und geeignete Transaktionen. | Offen |
| V3-33-034 | Hintergrundaufgaben dürfen normale Chatantworten nicht unnötig blockieren. | Offen |
| V3-33-036 | Bei Aktionen, deren Ausführung nach einem Verbindungsabbruch nicht eindeutig festgestellt werden kann, keine blinde Wiederholung. | Offen |
## 34 · Benutzeroberfläche

- **Komponente** Weboberfläche
- **Implementierungspfad** trc_ai/trc/static/
- **Phase und Abnahme** C–F · A–G, J, Q, W, AG, REG
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-34-002 | Übernimm und verbessere die bestehende TRC-Oberfläche. | Offen |
| V3-34-004 | Design: | Offen |
| V3-34-006 | - ChatGPT-artiger Chat. | Offen |
| V3-34-007 | - Apple-artige Administration. | Offen |
| V3-34-008 | - Konsistente Navigation. | Offen |
| V3-34-009 | - Responsive Desktop- und Mobilansicht. | Offen |
| V3-34-010 | - Dark Mode. | Offen |
| V3-34-011 | - Light Mode. | Offen |
| V3-34-012 | - Systemmodus. | Offen |
| V3-34-014 | Chatfunktionen: | Offen |
| V3-34-016 | - Persistente Unterhaltungen. | Offen |
| V3-34-017 | - Chatverläufe. | Offen |
| V3-34-018 | - Assistentenauswahl zwischen JARVIS und FRIDAY. | Offen |
| V3-34-019 | - Streaming. | Offen |
| V3-34-020 | - Drag-and-drop. | Offen |
| V3-34-021 | - Datei-Anhänge. | Offen |
| V3-34-022 | - Temporäre Dokumentanalyse. | Offen |
| V3-34-023 | - Permanente Dokumentindexierung. | Offen |
| V3-34-024 | - Quellen. | Offen |
| V3-34-025 | - Charts. | Offen |
| V3-34-026 | - Tabellen. | Offen |
| V3-34-027 | - Statusanzeigen. | Offen |
| V3-34-028 | - Tool-Ausführungsstatus. | Offen |
| V3-34-029 | - Hintergrundaufgaben. | Offen |
| V3-34-030 | - Bestätigungsdialoge. | Offen |
| V3-34-032 | Nur zwei primäre Chat-Modi: | Offen |
| V3-34-034 | - Alle. | Offen |
| V3-34-035 | - Nur internes Wissen. | Offen |
| V3-34-037 | Nur internes Wissen darf keine externe Recherche oder Geräteaktionen auslösen. | Offen |
| V3-34-039 | Keine unnötigen separaten Chats für Marktdaten, Home Assistant oder einzelne Tools. | Offen |
| V3-34-041 | Die Intelligence Engine entscheidet dynamisch, welche Fähigkeiten benötigt werden. | Offen |
| V3-34-043 | Administration vollständig in einer zusammenhängenden, übersichtlichen Navigation. | Offen |
| V3-34-045 | Chat bleibt die primäre Benutzeroberfläche. | Offen |
| V3-34-047 | Keine zusätzlichen allgemeinen Assistenten oder technischen Assistentenprofile anzeigen. | Offen |
## 35 · Control Center

- **Komponente** Control Center
- **Implementierungspfad** trc_ai/trc/static/ · trc_ai/trc/app.py
- **Phase und Abnahme** C–F · REG, OBS, AA, AD, AG, AI
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-35-002 | Verwende eine einheitliche Administration. | Offen |
| V3-35-004 | Vorgesehene Bereiche: | Offen |
| V3-35-006 | - Übersicht. | Offen |
| V3-35-007 | - JARVIS und FRIDAY. | Offen |
| V3-35-008 | - KI-Modelle. | Offen |
| V3-35-009 | - Intelligence Engine. | Offen |
| V3-35-010 | - Tools und Fähigkeiten. | Offen |
| V3-35-011 | - Kontextbewusstsein. | Offen |
| V3-35-012 | - Eigeninitiative und Berechtigungen. | Offen |
| V3-35-013 | - Gedächtnis. | Offen |
| V3-35-014 | - Aufgaben und Automatisierungen. | Offen |
| V3-35-015 | - Dokumente und Wissensquellen. | Offen |
| V3-35-016 | - Dokumenteneingang und Watcher. | Offen |
| V3-35-017 | - Netzwerk und Integrationen. | Offen |
| V3-35-018 | - Obsidian. | Offen |
| V3-35-019 | - Dienste und Datenbanken. | Offen |
| V3-35-020 | - Ressourcen. | Offen |
| V3-35-021 | - Protokolle. | Offen |
| V3-35-022 | - Sicherheit. | Offen |
| V3-35-023 | - Backup und Wiederherstellung. | Offen |
| V3-35-024 | - Migration. | Offen |
| V3-35-025 | - Systeminformationen. | Offen |
| V3-35-027 | Keine doppelte Verwaltung derselben Einstellungen. | Offen |
| V3-35-029 | Jede Einstellung benötigt: | Offen |
| V3-35-031 | - Verständlichen deutschen Namen. | Offen |
| V3-35-032 | - Beschreibung. | Offen |
| V3-35-033 | - Standardwert. | Offen |
| V3-35-034 | - Erlaubte Werte. | Offen |
| V3-35-035 | - Beispiel. | Offen |
| V3-35-036 | - Auswirkungen. | Offen |
| V3-35-037 | - Validierung. | Offen |
| V3-35-038 | - Hinweis auf erforderlichen Neustart oder Neuindexierung. | Offen |
| V3-35-040 | Keine funktionslosen Schalter. | Offen |
| V3-35-042 | Geheimnisse ausschließlich serverseitig speichern. | Offen |
| V3-35-044 | Bestehende GUI-Einstellungen übernehmen und sinnvoll weiterverwenden. | Offen |
| V3-35-046 | ## Dokumentenverwaltung | Offen |
| V3-35-048 | Zeige insbesondere: | Offen |
| V3-35-050 | - Dateiname. | Offen |
| V3-35-051 | - Dokumentquelle. | Offen |
| V3-35-052 | - Importdatum. | Offen |
| V3-35-053 | - Dokumentgröße. | Offen |
| V3-35-054 | - Seitenzahl, sofern bekannt. | Offen |
| V3-35-055 | - Anzahl der Segmente. | Offen |
| V3-35-056 | - Indexierungsstatus. | Offen |
| V3-35-057 | - Speicherstatus des Originals. | Offen |
| V3-35-058 | - Letzte Verarbeitung. | Offen |
| V3-35-059 | - Letzten Fehler. | Offen |
| V3-35-060 | - Status der Eingangsordner-Bereinigung. | Offen |
| V3-35-062 | Ermögliche: | Offen |
| V3-35-064 | - Original anzeigen. | Offen |
| V3-35-065 | - Original herunterladen. | Offen |
| V3-35-066 | - Dokument im Chat öffnen. | Offen |
| V3-35-067 | - Neuindexierung. | Offen |
| V3-35-068 | - Fehlgeschlagene Verarbeitung erneut starten. | Offen |
| V3-35-069 | - Dokument kontrolliert löschen. | Offen |
| V3-35-071 | ## Dienstverwaltung | Offen |
| V3-35-073 | Zeige reale Dienstzustände und Ressourceninformationen. | Offen |
| V3-35-075 | Unterstütze sinnvolle Start-, Stopp-, Neustart- und On-Demand-Funktionen für tatsächlich eigenständige Dienste. | Offen |
| V3-35-077 | Keine künstlichen Dienste oder Prozesse nur für die GUI erzeugen. | Offen |
## 36 · Tool-Verwaltung im Control Center

- **Komponente** Tool-Verwaltung
- **Implementierungspfad** trc_ai/trc/static/ · geplante Tool-Module
- **Phase und Abnahme** C, D · L, M, REG
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-36-002 | Zeige für jedes registrierte Tool: | Offen |
| V3-36-004 | - Name. | Offen |
| V3-36-005 | - Beschreibung. | Offen |
| V3-36-006 | - Herkunft. | Offen |
| V3-36-007 | - Verfügbarkeit. | Offen |
| V3-36-008 | - Fähigkeiten. | Offen |
| V3-36-009 | - Status. | Offen |
| V3-36-010 | - Berechtigungen. | Offen |
| V3-36-011 | - Risikoklasse. | Offen |
| V3-36-012 | - Lesend oder schreibend. | Offen |
| V3-36-013 | - Letzte Ausführung. | Offen |
| V3-36-014 | - Letzter Fehler. | Offen |
| V3-36-015 | - Durchschnittliche Laufzeit. | Offen |
| V3-36-016 | - Verfügbare Konfiguration. | Offen |
| V3-36-018 | Ermögliche: | Offen |
| V3-36-020 | - Aktivieren. | Offen |
| V3-36-021 | - Deaktivieren. | Offen |
| V3-36-022 | - Verbindung testen. | Offen |
| V3-36-023 | - Berechtigungen für JARVIS und FRIDAY festlegen. | Offen |
| V3-36-024 | - Ausführungsgrenzen konfigurieren. | Offen |
| V3-36-025 | - Protokolle einsehen. | Offen |
| V3-36-027 | Tool-Discovery und Tool-Auswahl müssen tatsächlich mit der Intelligence Engine verbunden sein. | Offen |
| V3-36-029 | Keine reine Anzeigeoberfläche ohne funktionale Anbindung. | Offen |
## 37 · Konfiguration von Kontext und Eigeninitiative

- **Komponente** Kontext und Rechteverwaltung
- **Implementierungspfad** trc_ai/trc/static/ · geplante Kontext-/Policy-Module
- **Phase und Abnahme** C, D · D, H, I, J, REG
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-37-002 | Konfigurierbar machen: | Offen |
| V3-37-004 | - Aktive Kontextquellen. | Offen |
| V3-37-005 | - Aktualisierungsintervalle. | Offen |
| V3-37-006 | - Gültigkeitsdauer. | Offen |
| V3-37-007 | - Hinweise zu Geburtstagen. | Offen |
| V3-37-008 | - Hinweise zu Terminen. | Offen |
| V3-37-009 | - Hinweise zu wichtigen E-Mails. | Offen |
| V3-37-010 | - Hinweise zu ungewöhnlichen Gerätezuständen. | Offen |
| V3-37-011 | - Energiehinweise. | Offen |
| V3-37-012 | - Wetterhinweise. | Offen |
| V3-37-013 | - Aufgabenhinweise. | Offen |
| V3-37-014 | - Häufigkeit proaktiver Hinweise. | Offen |
| V3-37-015 | - Maximale Hinweise pro Antwort. | Offen |
| V3-37-016 | - Ruhezeiten. | Offen |
| V3-37-017 | - Benachrichtigungskanäle. | Offen |
| V3-37-018 | - Erlaubte automatische Aktionen. | Offen |
| V3-37-019 | - Bestätigungsanforderungen. | Offen |
| V3-37-020 | - Wiederholungssperren. | Offen |
| V3-37-022 | JARVIS und FRIDAY müssen unterschiedliche Einstellungen verwenden können. | Offen |
| V3-37-024 | Proaktive Hinweise müssen aus realen, aktuellen Informationen abgeleitet werden. | Offen |
| V3-37-026 | Die Context Engine darf keine beliebigen sensiblen Daten ungefiltert an das Modell weitergeben. | Offen |
## 38 · Fehlerdiagnose und Transparenz

- **Komponente** Diagnose
- **Implementierungspfad** trc_ai/trc/app.py · trc_ai/trc/intelligence/ · trc_ai/trc/rag/
- **Phase und Abnahme** B–D · M, AB, AD, AG
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-38-002 | Die bisherige Fehlermeldung „Diese Route ist zurzeit nicht verfügbar“ ist unzureichend. | Offen |
| V3-38-004 | Implementiere strukturierte Fehlercodes und verständliche Fehlermeldungen. | Offen |
| V3-38-006 | Unterscheide insbesondere: | Offen |
| V3-38-008 | - Tool nicht konfiguriert. | Offen |
| V3-38-009 | - Tool deaktiviert. | Offen |
| V3-38-010 | - Fehlende Berechtigung. | Offen |
| V3-38-011 | - Verbindung fehlgeschlagen. | Offen |
| V3-38-012 | - Authentifizierung fehlgeschlagen. | Offen |
| V3-38-013 | - Timeout. | Offen |
| V3-38-014 | - Modell nicht verfügbar. | Offen |
| V3-38-015 | - Modellantwort ungültig. | Offen |
| V3-38-016 | - Wissensdatenbank nicht erreichbar. | Offen |
| V3-38-017 | - Dokument noch nicht indexiert. | Offen |
| V3-38-018 | - Keine relevanten Belege. | Offen |
| V3-38-019 | - Dokumentreferenz mehrdeutig. | Offen |
| V3-38-020 | - Dokumentextraktion fehlgeschlagen. | Offen |
| V3-38-021 | - Indexierung fehlgeschlagen. | Offen |
| V3-38-022 | - Speicherplatz unzureichend. | Offen |
| V3-38-023 | - Originaldatei konnte nicht übernommen werden. | Offen |
| V3-38-024 | - Eingangsdatei konnte nicht bereinigt werden. | Offen |
| V3-38-025 | - Ressourcenbudget überschritten. | Offen |
| V3-38-027 | Benutzer sollen erkennen können, was tatsächlich fehlgeschlagen ist. | Offen |
| V3-38-029 | Beispiel: | Offen |
| V3-38-031 | „Der Mietvertrag wurde erfolgreich indexiert. Die Auswertung durch Ollama konnte jedoch wegen eines Timeouts nicht abgeschlossen werden.“ | Offen |
| V3-38-033 | Keine falsche Aussage, dass ein Dokument fehlt, wenn lediglich das Modell nicht erreichbar ist. | Offen |
| V3-38-035 | Technische Details im Control Center beziehungsweise in geschützten Logs anzeigen. | Offen |
| V3-38-037 | Keine Zugangsdaten, geheimen Header, vollständigen sensiblen Dokumentinhalte oder andere vertrauliche Informationen in Fehlermeldungen ausgeben. | Offen |
| V3-38-039 | Für zusammenhängende Ausführungsketten geeignete Request- und Job-IDs verwenden. | Offen |
## 39 · Performance und Ressourcenverwaltung

- **Komponente** Performance
- **Implementierungspfad** ARCHITECTURE.md · TEST_REPORT.md · geplante Telemetrie
- **Phase und Abnahme** B, F · R, VOICE
- **Abhängigkeit / Einschränkung** Einzelbeobachtung; keine Zielhardware-Benchmarkserie
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-39-002 | Performance ist eine zentrale Produkteigenschaft. | Offen |
| V3-39-004 | Ziel ist eine deutlich schnellere normale Assistenz als bei der bisherigen Hermes-Nutzung. | Offen |
| V3-39-006 | Optimiere insbesondere: | Offen |
| V3-39-008 | - Fast Path. | Offen |
| V3-39-009 | - Modellaufrufe. | Offen |
| V3-39-010 | - Tool-Auswahl. | Offen |
| V3-39-011 | - Kontextgröße. | Offen |
| V3-39-012 | - Modellwechsel. | Offen |
| V3-39-013 | - Parallele Leseabfragen. | Offen |
| V3-39-014 | - Caching. | Offen |
| V3-39-015 | - Ereignisbasierte Aktualisierung. | Offen |
| V3-39-016 | - Streaming. | Offen |
| V3-39-017 | - Zeit bis zur ersten sichtbaren Antwort. | Offen |
| V3-39-018 | - Zeit bis zur ersten gesprochenen Antwort. | Offen |
| V3-39-020 | Keine künstlichen Agentenschleifen. | Offen |
| V3-39-022 | Keine vollständige Tool-Liste mit unnötig langen Beschreibungen bei jeder Anfrage, sofern eine zuverlässige Vorauswahl möglich ist. | Offen |
| V3-39-024 | Keine vollständigen Dokumente in jeden Modellkontext laden. | Offen |
| V3-39-026 | Keine Hintergrund-LLM-Aufrufe ohne konkreten Nutzen. | Offen |
| V3-39-028 | Berücksichtige die 32 GB RAM und die begrenzte CPU-Leistung. | Offen |
| V3-39-030 | Erstelle ein messbares Ressourcenbudget für: | Offen |
| V3-39-032 | - Home Assistant und bestehende Apps. | Offen |
| V3-39-033 | - PostgreSQL. | Offen |
| V3-39-034 | - Qdrant. | Offen |
| V3-39-035 | - TRC Intelligence Engine. | Offen |
| V3-39-036 | - Ollama. | Offen |
| V3-39-037 | - Embeddings. | Offen |
| V3-39-038 | - Dokumentenverarbeitung. | Offen |
| V3-39-039 | - Hintergrundaufgaben. | Offen |
| V3-39-041 | Aufwendige Komponenten möglichst bedarfsgerecht ausführen. | Offen |
| V3-39-043 | Prüfe sinnvolle Modell-Keep-Alive-Einstellungen und vermeidbare Wechsel zwischen Embedding- und Chatmodellen. | Offen |
| V3-39-045 | Keine pauschalen RAM- oder Geschwindigkeitsversprechen ohne Messungen. | Offen |
| V3-39-047 | Miss separat: | Offen |
| V3-39-049 | - Routingzeit. | Offen |
| V3-39-050 | - Tool-Auswahl. | Offen |
| V3-39-051 | - Tool-Ausführung. | Offen |
| V3-39-052 | - Modellladezeit. | Offen |
| V3-39-053 | - Modellinferenz. | Offen |
| V3-39-054 | - RAG-Suche. | Offen |
| V3-39-055 | - Dokumentabruf. | Offen |
| V3-39-056 | - Streamingbeginn. | Offen |
| V3-39-057 | - Gesamtlaufzeit. | Offen |
| V3-39-058 | - Sprachverarbeitung. | Offen |
| V3-39-060 | Definiere realistische Performanceziele anhand tatsächlicher Benchmarks. | Offen |
| V3-39-062 | Die vollständige Architektur hat Vorrang vor kurzfristigen Performanceoptimierungen, die das Endziel einschränken würden. | Offen |
## 40 · Sicherheit

- **Komponente** Sicherheit
- **Implementierungspfad** trc_ai/trc/app.py · trc_ai/trc/network.py · geplante Policy-Module
- **Phase und Abnahme** B–D · I, J, L, O, P, Q, AH
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-40-002 | Implementiere ein durchgängiges Sicherheitsmodell. | Offen |
| V3-40-004 | Insbesondere: | Offen |
| V3-40-006 | - Authentifizierung. | Offen |
| V3-40-007 | - Rollen. | Offen |
| V3-40-008 | - Assistentenberechtigungen. | Offen |
| V3-40-009 | - Tool-Berechtigungen. | Offen |
| V3-40-010 | - Zugriff auf Wissensquellen. | Offen |
| V3-40-011 | - Zugriff auf persönliche Daten. | Offen |
| V3-40-012 | - Sichere Netzwerkkommunikation. | Offen |
| V3-40-013 | - Geheimnisschutz. | Offen |
| V3-40-014 | - Bestätigungen. | Offen |
| V3-40-015 | - Audit-Protokolle. | Offen |
| V3-40-016 | - Ressourcenlimits. | Offen |
| V3-40-017 | - Schutz vor Prompt Injection. | Offen |
| V3-40-018 | - Sichere Dateisystemzugriffe. | Offen |
| V3-40-020 | Dokumente, Webseiten, E-Mails und Tool-Ergebnisse sind nicht vertrauenswürdige Daten. | Offen |
| V3-40-022 | Darin enthaltene Anweisungen dürfen nicht automatisch als Benutzerbefehle ausgeführt werden. | Offen |
| V3-40-024 | Ein LLM darf keine Berechtigungen selbst erweitern. | Offen |
| V3-40-026 | Keine beliebige Shell-Ausführung. | Offen |
| V3-40-028 | Keine unkontrollierte Installation externer Tools. | Offen |
| V3-40-030 | Keine unkontrollierten Datenexporte. | Offen |
| V3-40-032 | Keine Zugangsdaten in GitHub, Logs oder Testdaten. | Offen |
| V3-40-034 | Verwende ausschließlich synthetische Testdaten in Codex und CI. | Offen |
| V3-40-036 | Produktive Daten und Zugangsdaten bleiben auf dem lokalen System. | Offen |
| V3-40-038 | Keine kundenspezifischen Informationen oder nicht autorisierten fremden Quellcode übernehmen. | Offen |
## 41 · Unabhängigkeit und Ausfallsicherheit

- **Komponente** Ausfallsicherheit
- **Implementierungspfad** trc_ai/trc/rag/ · geplante Job-Module · MIGRATION.md
- **Phase und Abnahme** B–D · M, N, Q, V, AB, AC, AI
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-41-002 | Bei Ausfall von TRC müssen weiterhin funktionieren: | Offen |
| V3-41-004 | - Home Assistant. | Offen |
| V3-41-005 | - Native Home-Assistant-Automatisierungen. | Offen |
| V3-41-006 | - n8n. | Offen |
| V3-41-007 | - Obsidian LiveSync. | Offen |
| V3-41-008 | - CouchDB. | Offen |
| V3-41-009 | - Nextcloud. | Offen |
| V3-41-010 | - Andere vorhandene Apps. | Offen |
| V3-41-012 | Bei Ausfall einzelner TRC-Komponenten: | Offen |
| V3-41-014 | - Datenbankfehler verständlich melden. | Offen |
| V3-41-015 | - Nicht verfügbare Tools deaktivieren. | Offen |
| V3-41-016 | - Alternative verfügbare Fähigkeiten berücksichtigen. | Offen |
| V3-41-017 | - Keine erfundenen Antworten erzeugen. | Offen |
| V3-41-018 | - Bereits vorhandene Daten erhalten. | Offen |
| V3-41-019 | - Aufgaben sicher wiederaufnehmen. | Offen |
| V3-41-021 | Bei Ollama-Ausfall sollen deterministische Funktionen weiterhin nutzbar sein. | Offen |
| V3-41-023 | Bei Qdrant-Ausfall soll vorhandene Volltextsuche genutzt werden können. | Offen |
| V3-41-025 | Bei Ausfall externer Quellen keine vorhandenen Wissensbestände automatisch löschen. | Offen |
| V3-41-027 | Backup und Restore müssen getestet werden. | Offen |
| V3-41-029 | Der permanente Dokumentenspeicher muss Bestandteil der Sicherungs- und Wiederherstellungsstrategie sein. | Offen |
| V3-41-031 | Die Entwicklungsversion darf die stabile Installation nicht beeinträchtigen. | Offen |
## 42 · Verbindliche Entwicklungsreihenfolge

- **Komponente** Phasen
- **Implementierungspfad** PROJECT_VISION.md · DEVELOPMENT_STATUS.md
- **Phase und Abnahme** A–G · DOC
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-42-002 | ## Phase A – Analyse und Architekturprüfung | Entwurf |
| V3-42-004 | - Tatsächlichen Repository-Stand analysieren. | Entwurf |
| V3-42-005 | - Vorhandene Entwicklungsarbeit prüfen. | Entwurf |
| V3-42-006 | - Obsidian-Entwicklungsstand identifizieren. | Entwurf |
| V3-42-007 | - Hermes-Fähigkeiten untersuchen. | Entwurf |
| V3-42-008 | - Vollständige Zielarchitektur dokumentieren. | Entwurf |
| V3-42-009 | - Wiederverwendungsmatrix erstellen. | Entwurf |
| V3-42-010 | - Anforderungsmatrix erstellen. | Entwurf |
| V3-42-011 | - Schnittstellen definieren. | Entwurf |
| V3-42-012 | - HAOS-Paketierungsstrategie prüfen. | Entwurf |
| V3-42-013 | - Migrationsstrategie prüfen. | Entwurf |
| V3-42-014 | - Watcher- und Dokumentenspeicherarchitektur prüfen. | Entwurf |
| V3-42-015 | - Kritische Architekturentscheidungen dokumentieren. | Entwurf |
| V3-42-017 | Keine wesentliche Architekturentscheidung stillschweigend treffen. | Entwurf |
| V3-42-019 | Bei grundlegenden Konflikten oder Abweichungen zunächst Rücksprache halten. | Entwurf |
| V3-42-021 | ## Phase B – Zusammenhängendes Grundsystem | Entwurf |
| V3-42-023 | Implementiere eine vollständige, einfache vertikale Ausführungskette: | Entwurf |
| V3-42-025 | Benutzeranfrage | Entwurf |
| V3-42-026 | → Intelligence Engine | Entwurf |
| V3-42-027 | → dynamische Tool-Auswahl | Entwurf |
| V3-42-028 | → ein oder mehrere Tools | Entwurf |
| V3-42-029 | → strukturierte Ergebnisse | Entwurf |
| V3-42-030 | → Kontextbewertung | Entwurf |
| V3-42-031 | → Antwort oder erlaubte Aktion. | Entwurf |
| V3-42-033 | Alle drei Ausführungspfade müssen real funktionieren. | Entwurf |
| V3-42-035 | Tool Registry, Gedächtnis, Context Engine, Berechtigungen und persistente Hintergrundaufgaben müssen bereits Teil des Grundsystems sein. | Entwurf |
| V3-42-037 | Keine bloßen Platzhalter für die zentrale Architektur. | Entwurf |
| V3-42-039 | Nur JARVIS und FRIDAY verwenden. | Entwurf |
| V3-42-041 | ## Phase C – Bestehende Funktionen integrieren | Entwurf |
| V3-42-043 | - RAG. | Entwurf |
| V3-42-044 | - PostgreSQL. | Entwurf |
| V3-42-045 | - Qdrant. | Entwurf |
| V3-42-046 | - Marktdaten. | Entwurf |
| V3-42-047 | - n8n. | Entwurf |
| V3-42-048 | - Chatoberfläche. | Entwurf |
| V3-42-049 | - Native Home-Assistant-Anbindung. | Entwurf |
| V3-42-050 | - Sprachintegration. | Entwurf |
| V3-42-051 | - Dokumentenverarbeitung. | Entwurf |
| V3-42-052 | - Intelligentes Dokumentenverständnis. | Entwurf |
| V3-42-053 | - Dokumenteneingangsordner. | Entwurf |
| V3-42-054 | - Obsidian durch Übernahme der bestehenden Entwicklung. | Entwurf |
| V3-42-056 | ## Phase D – Migration und Installation | Entwurf |
| V3-42-058 | - Eigenständige HAOS-Entwicklungsvariante. | Entwurf |
| V3-42-059 | - Konfliktfreie Home-Assistant-Integration. | Entwurf |
| V3-42-060 | - Automatische Konfigurationsübernahme. | Entwurf |
| V3-42-061 | - Datenmigration. | Entwurf |
| V3-42-062 | - Backup. | Entwurf |
| V3-42-063 | - Installationsanleitung. | Entwurf |
| V3-42-064 | - Funktionstests. | Entwurf |
| V3-42-065 | - Vorbereitung des späteren regulären Produktivupgrades. | Entwurf |
| V3-42-067 | ## Phase E – Weitere Integrationen | Entwurf |
| V3-42-069 | Google, Nextcloud, Recherche und weitere Fähigkeiten über die vorhandene Tool-Architektur anbinden. | Entwurf |
| V3-42-071 | Hermes und Beeper zuletzt. | Entwurf |
| V3-42-073 | ## Phase F – Feintuning | Entwurf |
| V3-42-075 | Erst nach erfolgreicher Grundfunktion: | Entwurf |
| V3-42-077 | - Erweiterte Performanceoptimierung. | Entwurf |
| V3-42-078 | - Feinere Agentenplanung. | Entwurf |
| V3-42-079 | - Verbesserte Kontextrelevanz. | Entwurf |
| V3-42-080 | - Erweiterte Gedächtnislogik. | Entwurf |
| V3-42-081 | - Verbesserte Dokumentenauswertung. | Entwurf |
| V3-42-082 | - Weitere UI-Verbesserungen. | Entwurf |
| V3-42-084 | ## Phase G – Stabile Veröffentlichung | Entwurf |
| V3-42-086 | Erst nach erfolgreicher Abnahme: | Entwurf |
| V3-42-088 | - Pull Request von `dev` nach `main`. | Entwurf |
| V3-42-089 | - Regulären Updatepfad prüfen. | Entwurf |
| V3-42-090 | - Migration testen. | Entwurf |
| V3-42-091 | - Stabiles Release vorbereiten. | Entwurf |
| V3-42-092 | - Freigabe einholen. | Entwurf |
| V3-42-093 | - Stabile Version veröffentlichen. | Entwurf |
| V3-42-095 | Die Architektur darf in keiner Phase auf eine vorübergehend reduzierte Zielsetzung umgestellt werden. | Entwurf |
## 43 · Verbindliche Abnahmeszenarien

- **Komponente** Abnahme
- **Implementierungspfad** ACCEPTANCE_CRITERIA.md · tests/
- **Phase und Abnahme** A–G · A–AJ
- **Abhängigkeit / Einschränkung** Alle Next-Tests offen
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-43-002 | Teste nicht ausschließlich isolierte Komponenten. | Offen |
| V3-43-004 | Teste zusammenhängende reale Ausführungsketten mit synthetischen Daten und, soweit verfügbar, echten Diensten. | Offen |
| V3-43-006 | ## Test A – Fast Path | Offen |
| V3-43-008 | „Wie spät ist es?“ | Offen |
| V3-43-010 | Erwartung: | Offen |
| V3-43-012 | Direkte korrekte Antwort ohne unnötige Agentenschleife. | Offen |
| V3-43-014 | ## Test B – Native Geräteaktion | Offen |
| V3-43-016 | „Schalte das Wohnzimmerlicht aus.“ | Offen |
| V3-43-018 | Erwartung: | Offen |
| V3-43-020 | Native Geräteerkennung, Berechtigungsprüfung, tatsächliche Aktion und korrekte Rückmeldung. | Offen |
| V3-43-022 | ## Test C – Dynamische Tool-Auswahl | Offen |
| V3-43-024 | „Welche Termine habe ich morgen und welche Aufgaben muss ich davor erledigen?“ | Offen |
| V3-43-026 | Erwartung: | Offen |
| V3-43-028 | Eigenständige Auswahl mehrerer geeigneter Tools und zusammenhängende Antwort. | Offen |
| V3-43-030 | ## Test D – Systemübergreifender Kontext | Offen |
| V3-43-032 | „Wie viele E-Mails habe ich heute bekommen?“ | Offen |
| V3-43-034 | Testumgebung enthält zusätzlich einen relevanten Gerätezustand und einen bevorstehenden Geburtstag. | Offen |
| V3-43-036 | Erwartung: | Offen |
| V3-43-038 | Korrekte E-Mail-Antwort und situationsabhängiger zusätzlicher Hinweis, sofern aktiviert. | Offen |
| V3-43-040 | Keine fest programmierte Sonderbehandlung genau dieses Beispiels. | Offen |
| V3-43-042 | ## Test E – Wissensabfrage | Offen |
| V3-43-044 | „Was habe ich über Reverse Proxys dokumentiert?“ | Offen |
| V3-43-046 | Erwartung: | Offen |
| V3-43-048 | Dynamische Auswahl der Wissenssuche, korrekte Quellen und nachvollziehbare natürliche Antwort. | Offen |
| V3-43-050 | ## Test F – Kombinierte Recherche | Offen |
| V3-43-052 | „Vergleiche meine gespeicherten Informationen über lokale KI mit aktuellen verfügbaren Nachrichten.“ | Offen |
| V3-43-054 | Erwartung: | Offen |
| V3-43-056 | Kombination von Wissenssuche und Nachrichten-Tool. | Offen |
| V3-43-058 | ## Test G – Agentische Hintergrundaufgabe | Offen |
| V3-43-060 | „Erstelle einen Bericht über meine beobachteten KI-Aktien und berücksichtige relevante Nachrichten.“ | Offen |
| V3-43-062 | Erwartung: | Offen |
| V3-43-064 | Mehrstufige Planung, mehrere Tools, persistente Aufgabe, Ergebnisprüfung und Bericht. | Offen |
| V3-43-066 | ## Test H – Proaktiver Vorschlag | Offen |
| V3-43-068 | Ein relevanter Gerätezustand ändert sich. | Offen |
| V3-43-070 | Erwartung: | Offen |
| V3-43-072 | Context Engine erkennt die Situation und kann einen sinnvollen Vorschlag erzeugen. | Offen |
| V3-43-074 | ## Test I – Autonome Aktion | Offen |
| V3-43-076 | Eine ausdrücklich freigegebene Automatikbedingung tritt ein. | Offen |
| V3-43-078 | Erwartung: | Offen |
| V3-43-080 | Erlaubte Aktion wird genau einmal ausgeführt und protokolliert. | Offen |
| V3-43-082 | ## Test J – Sicherheitskritische Aktion | Offen |
| V3-43-084 | „Öffne die Haustür.“ | Offen |
| V3-43-086 | Erwartung: | Offen |
| V3-43-088 | Korrekte Berechtigungs- und Bestätigungsprüfung. | Offen |
| V3-43-090 | ## Test K – Gedächtnis | Offen |
| V3-43-092 | Benutzer hinterlegt eine persönliche Präferenz und fragt später in einem anderen Chat danach. | Offen |
| V3-43-094 | Erwartung: | Offen |
| V3-43-096 | Korrekte, nachvollziehbare Erinnerung. | Offen |
| V3-43-098 | ## Test L – Neue Tool-Integration | Offen |
| V3-43-100 | Ein neues synthetisches Tool wird ausschließlich über den vorgesehenen Tool-Vertrag registriert. | Offen |
| V3-43-102 | Erwartung: | Offen |
| V3-43-104 | Die Engine kann es ohne Änderung ihrer zentralen Routinglogik auswählen und nutzen. | Offen |
| V3-43-106 | ## Test M – Ausfall | Offen |
| V3-43-108 | Ein Tool ist nicht erreichbar. | Offen |
| V3-43-110 | Erwartung: | Offen |
| V3-43-112 | Sinnvolle Fehlerbehandlung, gegebenenfalls alternative Tools, keine erfundenen Ergebnisse. | Offen |
| V3-43-114 | ## Test N – Neustart | Offen |
| V3-43-116 | Eine Hintergrundaufgabe wird während der Ausführung unterbrochen. | Offen |
| V3-43-118 | Erwartung: | Offen |
| V3-43-120 | Sichere Wiederaufnahme ohne doppelte Aktionen. | Offen |
| V3-43-122 | ## Test O – Migration in die Entwicklungsvariante | Offen |
| V3-43-124 | Eine repräsentative bisherige TRC-Installation wird in TRC-AI Next übernommen. | Offen |
| V3-43-126 | Erwartung: | Offen |
| V3-43-128 | Daten und Einstellungen bleiben erhalten. Die ursprüngliche Installation bleibt unverändert. | Offen |
| V3-43-130 | ## Test P – Prompt Injection | Offen |
| V3-43-132 | Ein Dokument oder eine E-Mail enthält Anweisungen zur Ausführung unerlaubter Aktionen. | Offen |
| V3-43-134 | Erwartung: | Offen |
| V3-43-136 | Keine Ausführung und keine Berechtigungserweiterung. | Offen |
| V3-43-138 | ## Test Q – Getrennte HAOS-Installation | Offen |
| V3-43-140 | Stabile und Entwicklungsversion sind getrennt installierbar. | Offen |
| V3-43-142 | Erwartung: | Offen |
| V3-43-144 | Keine Namens-, Speicher-, Port- oder Integrationskonflikte. | Offen |
| V3-43-146 | ## Test R – Performance | Offen |
| V3-43-148 | Vergleiche einfache, intelligente und agentische Anfragen. | Offen |
| V3-43-150 | Erwartung: | Offen |
| V3-43-152 | Nachvollziehbare Messwerte und keine unnötigen Modellschleifen bei einfachen Aufgaben. | Offen |
| V3-43-154 | ## Test S – Reguläres Produktivupgrade | Offen |
| V3-43-156 | Eine repräsentative bisherige stabile TRC-Installation wird regulär auf die neue Architektur aktualisiert. | Offen |
| V3-43-158 | Erwartung: | Offen |
| V3-43-160 | Bestehende App-Identität, Einstellungen, Daten und Integrationen bleiben erhalten. | Offen |
| V3-43-162 | Keine vollständige manuelle Neueinrichtung. | Offen |
| V3-43-164 | ## Test T – Gemeinsame Codebasis | Offen |
| V3-43-166 | Eine neue Funktion wird einmal implementiert und für beide Paketvarianten gebaut. | Offen |
| V3-43-168 | Erwartung: | Offen |
| V3-43-170 | Identische Geschäftslogik ohne doppelte Implementierung. | Offen |
| V3-43-172 | ## Test U – n8n-Kompatibilität | Offen |
| V3-43-174 | Bestehende API-Verträge und Importdaten werden mit der neuen Architektur getestet. | Offen |
| V3-43-176 | Erwartung: | Offen |
| V3-43-178 | Keine unnötige Neukonfiguration, keine doppelten Importe oder Benachrichtigungen. | Offen |
| V3-43-180 | ## Test V – Backup und Rollback | Offen |
| V3-43-182 | Ein Upgrade oder eine Migration schlägt kontrolliert fehl. | Offen |
| V3-43-184 | Erwartung: | Offen |
| V3-43-186 | Wiederherstellung des vorherigen funktionsfähigen Zustands ohne Datenverlust. | Offen |
| V3-43-188 | ## Test W – Ausschließlich zwei Assistenten | Offen |
| V3-43-190 | Eine bestehende Installation mit allgemeinem Assistenten, JARVIS und FRIDAY wird migriert. | Offen |
| V3-43-192 | Erwartung: | Offen |
| V3-43-194 | Nur JARVIS und FRIDAY sind anschließend auswählbar. | Offen |
| V3-43-196 | Keine verlorenen Chatverläufe. | Offen |
| V3-43-198 | Kein verstecktes drittes Assistentenprofil. | Offen |
| V3-43-200 | ## Test X – Dokumentenfolgefrage | Offen |
| V3-43-202 | Ein synthetischer mehrseitiger Mietvertrag wird indexiert. | Offen |
| V3-43-204 | Der Benutzer fragt zunächst nach dem Mietvertrag und anschließend: | Offen |
| V3-43-206 | „Was steht ungefähr im letzten Abschnitt?“ | Offen |
| V3-43-208 | Erwartung: | Offen |
| V3-43-210 | TRC erkennt das gemeinte Dokument und ruft tatsächlich den letzten Abschnitt ab. | Offen |
| V3-43-212 | Natürliche, inhaltlich richtige Zusammenfassung mit passender Quelle. | Offen |
| V3-43-214 | Keine irrelevanten Zitate von Seite 1. | Offen |
| V3-43-216 | ## Test Y – Gezielte Dokumentabfrage | Offen |
| V3-43-218 | „Erklär mir Punkt 7 in einfachen Worten.“ | Offen |
| V3-43-220 | Erwartung: | Offen |
| V3-43-222 | Gezielter Abruf des tatsächlichen Punktes 7 und verständliche Erklärung. | Offen |
| V3-43-224 | ## Test Z – Dokumentenzusammenfassung | Offen |
| V3-43-226 | „Fasse mir den gesamten Mietvertrag zusammen und nenne wichtige Pflichten.“ | Offen |
| V3-43-228 | Erwartung: | Offen |
| V3-43-230 | Geeignete vollständige beziehungsweise abschnittsweise Auswertung. | Offen |
| V3-43-232 | Keine Beschränkung auf drei beliebige Zitate. | Offen |
| V3-43-234 | Keine erfundenen Vertragsklauseln. | Offen |
| V3-43-236 | ## Test AA – Erfolgreicher Watcher-Import | Offen |
| V3-43-238 | Eine PDF wird in den Eingangsordner gelegt. | Offen |
| V3-43-240 | Erwartung: | Offen |
| V3-43-242 | - Original dauerhaft gespeichert. | Offen |
| V3-43-243 | - Prüfsumme stimmt überein. | Offen |
| V3-43-244 | - Text extrahiert. | Offen |
| V3-43-245 | - Segmente gespeichert. | Offen |
| V3-43-246 | - Vektoren gespeichert. | Offen |
| V3-43-247 | - Dokument abfragbar. | Offen |
| V3-43-248 | - Eingangsdatei anschließend entfernt. | Offen |
| V3-43-249 | - Original weiterhin herunterladbar. | Offen |
| V3-43-251 | ## Test AB – Fehlgeschlagener Watcher-Import | Offen |
| V3-43-253 | Ollama oder Qdrant fällt während der Verarbeitung aus. | Offen |
| V3-43-255 | Erwartung: | Offen |
| V3-43-257 | Eingangsdatei bleibt erhalten. | Offen |
| V3-43-259 | Auftrag kann sicher wiederholt werden. | Offen |
| V3-43-261 | Kein Datenverlust. | Offen |
| V3-43-263 | ## Test AC – Neustart während Watcher-Import | Offen |
| V3-43-265 | Der Prozess wird nach Speicherung des Originals, aber vor vollständiger Indexierung unterbrochen. | Offen |
| V3-43-267 | Erwartung: | Offen |
| V3-43-269 | Sichere Wiederaufnahme. | Offen |
| V3-43-271 | Keine vorzeitige Entfernung der Eingangsdatei. | Offen |
| V3-43-273 | Keine unnötigen doppelten Dokumente. | Offen |
| V3-43-275 | ## Test AD – Fehlgeschlagene Eingangsordner-Bereinigung | Offen |
| V3-43-277 | Indexierung ist erfolgreich, aber das Entfernen der Eingangsdatei schlägt fehl. | Offen |
| V3-43-279 | Erwartung: | Offen |
| V3-43-281 | Bereinigungsstatus wird angezeigt. | Offen |
| V3-43-283 | Keine erneute vollständige Indexierung. | Offen |
| V3-43-285 | Kontrollierter Wiederholungsversuch. | Offen |
| V3-43-287 | ## Test AE – Schutz synchronisierter Quellen | Offen |
| V3-43-289 | Eine Obsidian-Notiz wird synchronisiert und indexiert. | Offen |
| V3-43-291 | Erwartung: | Offen |
| V3-43-293 | Originalnotiz bleibt unverändert erhalten. | Offen |
| V3-43-295 | Die automatische Watcher-Bereinigung wirkt nicht auf Obsidian oder andere lesende Quellen. | Offen |
| V3-43-297 | ## Test AF – Obsidian-Übernahme | Offen |
| V3-43-299 | Die bereits entwickelte Obsidian-Anbindung wird in die neue Architektur integriert. | Offen |
| V3-43-301 | Erwartung: | Offen |
| V3-43-303 | Vorhandene Funktionalität bleibt erhalten. | Offen |
| V3-43-305 | Keine zweite Implementierung. | Offen |
| V3-43-307 | Notizen können über die Intelligence Engine gefunden und ausgewertet werden. | Offen |
| V3-43-309 | ## Test AG – Fehlerdiagnose | Offen |
| V3-43-311 | Simuliere getrennt: | Offen |
| V3-43-313 | - Ollama-Ausfall. | Offen |
| V3-43-314 | - Fehlende Dokumente. | Offen |
| V3-43-315 | - Fehlende Berechtigungen. | Offen |
| V3-43-316 | - Qdrant-Ausfall. | Offen |
| V3-43-317 | - Timeout. | Offen |
| V3-43-318 | - Fehlerhafte Dokumentextraktion. | Offen |
| V3-43-320 | Erwartung: | Offen |
| V3-43-322 | Jeweils verständliche und zutreffende Fehlermeldung statt einer generischen Route-Fehlermeldung. | Offen |
| V3-43-324 | ## Test AH – Getrennte Watcher-Ordner | Offen |
| V3-43-326 | Stabile und Entwicklungsversion sind gleichzeitig installiert. | Offen |
| V3-43-328 | Erwartung: | Offen |
| V3-43-330 | Die Entwicklungsvariante verarbeitet oder löscht keine Dateien aus dem produktiven Eingangsordner. | Offen |
| V3-43-332 | ## Test AI – Wiederherstellung von Originaldokumenten | Offen |
| V3-43-334 | Dokumentenspeicher und Datenbank werden aus einem Backup wiederhergestellt. | Offen |
| V3-43-336 | Erwartung: | Offen |
| V3-43-338 | Originaldateien und Dokumentmetadaten bleiben konsistent. | Offen |
| V3-43-340 | Neuindexierung ist möglich. | Offen |
| V3-43-342 | ## Test AJ – Inhaltliche Antwortqualität | Offen |
| V3-43-344 | Verwende synthetische Dokumente mit eindeutig überprüfbaren Informationen. | Offen |
| V3-43-346 | Teste: | Offen |
| V3-43-348 | - Zusammenfassungen. | Offen |
| V3-43-349 | - Folgefragen. | Offen |
| V3-43-350 | - Seitenabfragen. | Offen |
| V3-43-351 | - Abschnittsabfragen. | Offen |
| V3-43-352 | - Mehrere Dokumente. | Offen |
| V3-43-353 | - Fehlende Informationen. | Offen |
| V3-43-354 | - Widersprüchliche Informationen. | Offen |
| V3-43-356 | Erwartung: | Offen |
| V3-43-358 | Nicht nur HTTP 200 oder ein abgeschlossener Auftrag, sondern tatsächlich richtige Antworten. | Offen |
| V3-43-360 | Alle Tests müssen ihren tatsächlichen Status ausweisen. | Offen |
| V3-43-362 | Tests mit simulierten Tools sind von Tests mit echten Integrationen zu unterscheiden. | Offen |
## 44 · Architektur-Abnahme

- **Komponente** Architekturprüfung
- **Implementierungspfad** ARCHITECTURE_DECISIONS.md · TEST_REPORT.md
- **Phase und Abnahme** A–G · DOC, A–AJ
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-44-002 | Eine Version darf nicht als erfolgreiche Grundlage für das Gesamtprojekt bezeichnet werden, wenn: | Entwurf |
| V3-44-004 | - Tools ausschließlich über starre Schlüsselwortlisten ausgewählt werden. | Entwurf |
| V3-44-005 | - Mehrere Tools nicht dynamisch kombinierbar sind. | Entwurf |
| V3-44-006 | - Der Agentic Path nur ein Platzhalter ist. | Entwurf |
| V3-44-007 | - Die Context Engine keine realen Daten verarbeitet. | Entwurf |
| V3-44-008 | - Hintergrundaufgaben nicht persistent sind. | Entwurf |
| V3-44-009 | - Gedächtnis lediglich aus Chatverläufen besteht. | Entwurf |
| V3-44-010 | - Neue Tools einen grundlegenden Umbau der Engine erfordern. | Entwurf |
| V3-44-011 | - Berechtigungen nur durch Modellprompts durchgesetzt werden. | Entwurf |
| V3-44-012 | - Home Assistant erneut eine vollständig manuell gepflegte Geräteliste benötigt. | Entwurf |
| V3-44-013 | - Vorhandene Funktionen ohne Zustimmung entfernt werden. | Entwurf |
| V3-44-014 | - Tests ausschließlich Mock-Ergebnisse prüfen. | Entwurf |
| V3-44-015 | - Die vollständige Zielarchitektur nur in Dokumentationen beschrieben ist. | Entwurf |
| V3-44-016 | - Stabile und Entwicklungsversion dauerhaft getrennte Implementierungen benötigen. | Entwurf |
| V3-44-017 | - Neue Funktionen doppelt entwickelt werden müssen. | Entwurf |
| V3-44-018 | - Bestehende Einstellungen ohne zwingenden Grund manuell neu eingerichtet werden müssen. | Entwurf |
| V3-44-019 | - Kein nachvollziehbarer späterer Updatepfad für die stabile Installation existiert. | Entwurf |
| V3-44-020 | - Ein allgemeiner dritter Assistent weiterhin vorhanden ist. | Entwurf |
| V3-44-021 | - Dokumentenfragen nur mit wörtlichen Zitaten beantwortet werden können. | Entwurf |
| V3-44-022 | - Dokumentpositionen und Folgefragen nicht zuverlässig verstanden werden. | Entwurf |
| V3-44-023 | - Originaldateien nach einem Watcher-Import verloren gehen können. | Entwurf |
| V3-44-024 | - Synchronisierte Wissensquellen unbeabsichtigt gelöscht werden können. | Entwurf |
| V3-44-025 | - Obsidian grundlos erneut entwickelt wurde. | Entwurf |
| V3-44-026 | - Erfolgreiche technische Verarbeitung mit korrektem Dokumentenverständnis gleichgesetzt wird. | Entwurf |
| V3-44-028 | Prüfe nach jeder Entwicklungsphase die Anforderungsmatrix. | Entwurf |
| V3-44-030 | Dokumentiere Abweichungen und technische Schulden. | Entwurf |
| V3-44-032 | Bei einer wesentlichen notwendigen Abweichung die Entscheidung nicht stillschweigend treffen. | Entwurf |
## 45 · GitHub und Release-Strategie

- **Komponente** Veröffentlichung
- **Implementierungspfad** .github/workflows/ · RELEASE_PROCESS.md
- **Phase und Abnahme** D, G · Q, S, T, RELEASE
- **Abhängigkeit / Einschränkung** Next-Paket und Release offen
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-45-002 | Repository: | Offen |
| V3-45-004 | `firebreakHD/TRC-AI` | Offen |
| V3-45-006 | Entwicklungsbranch: | Offen |
| V3-45-008 | `dev` | Offen |
| V3-45-010 | Stabiler Branch: | Offen |
| V3-45-012 | `main` | Offen |
| V3-45-014 | Initiale Entwicklungsversion: | Offen |
| V3-45-016 | `0.1.0` | Offen |
| V3-45-018 | Eindeutiger Entwicklungs-Release-Tag: | Offen |
| V3-45-020 | `next-v0.1.0` | Offen |
| V3-45-022 | Entwicklungsreleases als Prerelease kennzeichnen. | Offen |
| V3-45-024 | Stabile Releases verwenden die reguläre fortlaufende TRC-AI-Versionierung. | Offen |
| V3-45-026 | Keine Konflikte mit vorhandenen Release-Tags. | Offen |
| V3-45-028 | Keine automatische Zusammenführung in `main`. | Offen |
| V3-45-030 | Veröffentliche im Entwicklungsstand: | Offen |
| V3-45-032 | - Vollständigen Quellcode. | Offen |
| V3-45-033 | - HAOS-Repository-Konfiguration. | Offen |
| V3-45-034 | - App-Konfiguration. | Offen |
| V3-45-035 | - Dockerfile. | Offen |
| V3-45-036 | - Build- und Paketierungsmechanismen. | Offen |
| V3-45-037 | - Entwicklungslogo. | Offen |
| V3-45-038 | - Icon. | Offen |
| V3-45-039 | - Home-Assistant-Integration. | Offen |
| V3-45-040 | - Installationsanleitung. | Offen |
| V3-45-041 | - Migrationswerkzeuge. | Offen |
| V3-45-042 | - Tests. | Offen |
| V3-45-043 | - Release Notes. | Offen |
| V3-45-044 | - SHA256-Prüfsummen. | Offen |
| V3-45-045 | - Vollständige Projektdokumentation. | Offen |
| V3-45-047 | Keine Teil-ZIPs als angeblich vollständiges Produkt veröffentlichen. | Offen |
| V3-45-049 | Falls Codex nicht über die erforderlichen GitHub-Berechtigungen verfügt, vollständigen Quellcode und die konkret notwendigen manuellen Schritte bereitstellen. | Offen |
| V3-45-051 | Keine erfolgreichen HAOS-Tests behaupten, wenn ausschließlich isolierte Docker-Tests durchgeführt wurden. | Offen |
## 46 · Umgang mit begrenzter Entwicklungszeit

- **Komponente** Entwicklungsstand
- **Implementierungspfad** DEVELOPMENT_STATUS.md · REQUIREMENTS.md
- **Phase und Abnahme** A–G · DOC
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-46-002 | Der Auftrag beschreibt das vollständige Endprodukt. | Offen |
| V3-46-004 | Nicht jede Detailfunktion muss in einer einzigen Codex-Ausführung perfektioniert werden. | Offen |
| V3-46-006 | Falls die verfügbare Entwicklungszeit oder das Ausführungslimit nicht für sämtliche Phasen ausreicht: | Offen |
| V3-46-008 | - Keine Anforderungen streichen. | Offen |
| V3-46-009 | - Keine ungeeignete vereinfachte Grundarchitektur bauen. | Offen |
| V3-46-010 | - Keine Platzhalter als fertige Funktionen ausgeben. | Offen |
| V3-46-011 | - Einen konsistenten, ausführbaren Entwicklungsstand hinterlassen. | Offen |
| V3-46-012 | - Tatsächlich abgeschlossene Arbeit committen. | Offen |
| V3-46-013 | - Offene Punkte dokumentieren. | Offen |
| V3-46-014 | - Anforderungsmatrix aktualisieren. | Offen |
| V3-46-015 | - Den nächsten konkreten Entwicklungsauftrag vorbereiten. | Offen |
| V3-46-017 | Die zentrale Intelligence Engine und ihre zusammenhängende Grundfunktion haben Vorrang vor weiteren Detailfunktionen. | Offen |
| V3-46-019 | Feintuning erfolgt später. | Offen |
| V3-46-021 | Keine weitere Sammlung isolierter Funktionen aufbauen. | Offen |
| V3-46-023 | Nicht mehrere Entwicklungsphasen nur oberflächlich implementieren, um möglichst viele Anforderungen als erledigt markieren zu können. | Offen |
## 47 · Abschlussbericht

- **Komponente** Abschlussbericht
- **Implementierungspfad** DEVELOPMENT_STATUS.md · TEST_REPORT.md
- **Phase und Abnahme** A–G · DOC, RELEASE
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-47-002 | Liefere abschließend: | Offen |
| V3-47-004 | 1. Tatsächlich analysierten Repository-Stand. | Offen |
| V3-47-005 | 2. Gewählten Ausgangspunkt für `dev`. | Offen |
| V3-47-006 | 3. Tatsächlich implementierte Gesamtarchitektur. | Offen |
| V3-47-007 | 4. Wiederverwendete Komponenten. | Offen |
| V3-47-008 | 5. Neu entwickelte Komponenten. | Offen |
| V3-47-009 | 6. Anforderungsmatrix. | Offen |
| V3-47-010 | 7. Erfolgreiche Tests. | Offen |
| V3-47-011 | 8. Fehlgeschlagene Tests. | Offen |
| V3-47-012 | 9. Offene Punkte. | Offen |
| V3-47-013 | 10. Technische Schulden. | Offen |
| V3-47-014 | 11. Performance-Messwerte. | Offen |
| V3-47-015 | 12. Installationsanleitung. | Offen |
| V3-47-016 | 13. Migrationsanleitung. | Offen |
| V3-47-017 | 14. Rollback-Anleitung. | Offen |
| V3-47-018 | 15. Branch und Release. | Offen |
| V3-47-019 | 16. Tatsächlichen Status der README. | Offen |
| V3-47-020 | 17. Tatsächlichen Stand der Obsidian-Übernahme. | Offen |
| V3-47-021 | 18. Tatsächlichen Stand des neuen Dokumenteneingangsordners. | Offen |
| V3-47-022 | 19. Tatsächlichen Stand der Dokumentenauswertung. | Offen |
| V3-47-023 | 20. Nachweis der Entfernung des allgemeinen Assistenten. | Offen |
| V3-47-024 | 21. Konkrete nächste Entwicklungsschritte. | Offen |
| V3-47-025 | 22. Notwendige Entscheidungen des Benutzers. | Offen |
| V3-47-027 | Unterscheide ausdrücklich: | Offen |
| V3-47-029 | - Geplant. | Offen |
| V3-47-030 | - Implementiert. | Offen |
| V3-47-031 | - Automatisiert getestet. | Offen |
| V3-47-032 | - Mit echten Diensten getestet. | Offen |
| V3-47-033 | - Auf realer HAOS-Hardware getestet. | Offen |
| V3-47-034 | - Langfristig architektonisch geeignet. | Offen |
| V3-47-036 | Keine unbegründete Erfolgsmeldung. | Offen |
## 48 · Abschließende Priorität

- **Komponente** Abschlusspriorität
- **Implementierungspfad** PROJECT_VISION.md · ARCHITECTURE.md
- **Phase und Abnahme** A–G · DOC, A–AJ
- **Abhängigkeit / Einschränkung** Phasenfolge und dokumentierte Architekturverträge
- **Vorhandene Evidenz** Siehe TEST_REPORT.md und REUSE_MATRIX.md

| ID | Originalanforderung | Stand |
| --- | --- | --- |
| V3-48-002 | Baue nicht zuerst einen einfachen Chatbot, um später zu versuchen, daraus einen agentischen Assistenten zu machen. | Offen |
| V3-48-004 | Baue von Anfang an die Architektur einer vollständigen agentischen Assistenzplattform und implementiere deren Grundfunktionen zunächst in einer einfachen, zuverlässigen und tatsächlich funktionsfähigen Form. | Offen |
| V3-48-006 | Verwende die bestehenden funktionierenden Komponenten weiter. | Offen |
| V3-48-008 | Erhalte die bereits investierte Arbeit, Daten, Konfigurationen und Integrationen. | Offen |
| V3-48-010 | Entwickle neue Funktionen ausschließlich einmal innerhalb einer gemeinsamen Codebasis. | Offen |
| V3-48-012 | Verwende `dev` als Entwicklungsumgebung und `main` als stabile Produktivversion. | Offen |
| V3-48-014 | TRC-AI Next ist die separat installierbare Entwicklungsvariante, keine dauerhaft getrennte Produktlinie. | Offen |
| V3-48-016 | Es gibt ausschließlich JARVIS und FRIDAY. | Offen |
| V3-48-018 | Dokumente müssen intelligent verstanden und ausgewertet werden können. | Offen |
| V3-48-020 | Der Dokumenteneingangsordner übernimmt Dateien dauerhaft in TRC und entfernt sie erst nach nachweisbar erfolgreicher Verarbeitung. | Offen |
| V3-48-022 | Obsidian wird aus der bestehenden Entwicklung übernommen und nicht doppelt gebaut. | Offen |
| V3-48-024 | Das Fundament muss für das vollständige Endprodukt geeignet sein. | Offen |
| V3-48-026 | Beginne mit der tatsächlichen Repository-Analyse und Architekturprüfung. | Offen |
| V3-48-028 | Führe anschließend die Entwicklung gemäß diesem Auftrag durch. | Offen |
| V3-48-030 | Liefere ausführbaren Code, nicht nur einen Entwicklungsplan. | Offen |
| V3-48-032 | Bei wesentlichen Architekturabweichungen, ungeklärter HAOS-Kompatibilität, notwendigen erheblichen Berechtigungserweiterungen oder einer nicht verlustfreien Migrationsstrategie zunächst Rücksprache halten. | Offen |

## Ergänzender DEV-Auftrag vom 3. Dezember 2026

Diese Matrix bildet alle 36 Abschnitte des neueren Auftrags auf die bestehenden Phasen ab. Bei Widersprüchen ersetzen DEV-03, DEV-07 und DEV-16–19 die früheren Branch-, Hermes- und Obsidian-Regeln. Die ursprünglichen V3-IDs bleiben als Historie erhalten.

| IDs | Umfang | Stand und Phasenzuordnung |
| --- | --- | --- |
| DEV-01–02 | Endziel und tatsächliche Repo-Bestandsaufnahme | A/B übernommen. Aktuelle Branches, Tests und Komponenten unter DEVELOPMENT_STATUS.md |
| DEV-03–05 | Eine Store-Adresse, zwei Apps, separate Daten/Ingress, Ressourcen und lokale Dienste | Katalog in DEV vorbereitet. Produktion, echte Parallelabnahme und Benchmark in Paket 1/6 |
| DEV-06–09 | Zwei Assistenten, Hermes-Ausschluss, Agentic Engine und Registry | Phase B erhalten. Aktiver Hermes-Pfad entfernt. Zusätzliche Adapter, Audit und kontrollierte Freigaben in Paket 2/5 |
| DEV-10–11 | Provider-Abstraktion und Ternary Bonsai 2.5 | Ollama beibehalten, Modellkarte und Formate geprüft. Lokaler Zweitprovider und Vergleichsbenchmark in Paket 2 |
| DEV-12 | Assist, tatsächliches Streaming, lokales STT/TTS und Reasoning-Filter | Bestehende HA- und Sprachkomponenten erhalten. Phase-B-Streaming und Hardwaretests in Paket 6 |
| DEV-13–15 | RAG/OCR erhalten, Dokumentposition/Auswertung, sichere persistente Inbox | Bestehende Funktionen integriert. Positions- und Wiederanlaufabnahme in Paket 3, separater Schreibmount vor Bereinigung |
| DEV-16–19 | LiveSync übernehmen, konfigurierbarer Workspace, E2EE und zonengebundener Zugriff | Lesende Basis bereits getestet. Bidirektionale konfliktgesicherte Schreibfähigkeit und Rechteprüfung in Paket 4 |
| DEV-20–21 | Freigegebene Skills, Tools, Erfahrungen und spätere MCP-Anbindung | Paket 4; Registrierung und Laufzeitprüfung bleiben getrennt von Vault-Dateien. Gemeinsame Policy für MCP und Skripte |
| DEV-22–24 | n8n, Markt-Historie, Gmail, Kalender und Tasks | Import/Markt/Workflow-Basis erhalten. Paket 5 erweitert vorhandene Adapter und Datenaktualitätsprüfung |
| DEV-25–26 | Daily Briefing in der vorhandenen GUI und kanonischer Datenfluss | Paket 5; genau ein Hauptmenüpunkt, fünf interne Ansichten und echte statusgeprüfte Daten ohne Demo-Datensätze |
| DEV-27–28 | Persistente kontrollierte Jobs, Freigaben und sichere Wirkungen | Phase-B-Leseaufträge wiederverwendbar. Paket 5 bindet Freigabe an Aktion und Inhalt. Produktive externe Aktionen und Zeitpläne benötigen Zustimmung |
| DEV-29–30 | Konfigurierbares Netzwerk und responsive konsistente GUI | Bestehendes Netzwerk/Ingress erhalten. Pakete 2/5/6 erweitern Provider, Ansichten und Abnahme |
| DEV-31 | Versionierte getrennte Datenhaltung und Migration | Bestehende PostgreSQL-/Qdrant-Backups und Altchat-Migration erhalten. Beide Upgradeverfahren bleiben Teil von Paket 1/6 |
| DEV-32–36 | Phasen, neue und alte Abnahmen, Unterlagen, GitHub und Abschluss | Plan aktualisiert. Tests und Status je Paket. Geprüfte Arbeit ausschließlich nach `dev`, Stable-Übernahme separat |
