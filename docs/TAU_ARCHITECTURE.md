# TRC-AI TAU-Erweiterung – Zielarchitektur und Bestandsabgleich

Stand: 14. Dezember 2026 · DEV 0.5.20 / separates TAU Remote 0.1.15. Veröffentlichungs- und Teststatus: [Entwicklungsübersicht](../DEVELOPMENT_STATUS.md) und [Testbericht](TEST_REPORT.md).

## Aktueller Umsetzungsstand

Die responsive Seite **Verwaltung → TAU Steuerung** zeigt den gespeicherten simulierten Zustand und Motivationszähler, fügt Reward-Wissen hinzu, sucht und löscht Einträge, schaltet die gespeicherten Autonomie-/Dream-Flags und listet Ereignisse, aktive TRC-Aufgaben sowie verfügbare Host-CPU-/RAM-/Datenträgerwerte.

Grenzen dieses Builds: Reward-Wissen ist in PostgreSQL gespeichert und über die Admin-Seite sowie die separate TAU Remote suchbar, wird aber noch nicht automatisch in TAUs Antwortkontext geladen. Der Grant erhöht derzeit nur den `knowledge_acquisition`-Zähler; es gibt noch keinen vollständigen, extern verifizierten Reward-Loop oder ein Wissensbudget. „Bestrafen“ ist kein Punktabzug: das bestätigte Löschen eines Reward-Eintrags entfernt den Inhalt physisch und setzt das simulierte Verlustsignal. Die Autonomie-/Dream-Schalter werden persistent angezeigt; ein Dream-Worker wertet sie noch nicht aus. Die Oberflächen zeigen aktuelle TRC-Jobs und einfache Hostmesswerte; sie messen keine Minecraft-TPS, Ollama-Auslastung oder HA-Latenz. TAU Remote liegt in einem eigenständigen Repository: [TAU_REMOTE.md](TAU_REMOTE.md).

Das Löschen schreibt einen content-freien Tombstone in PostgreSQL. Die portable Wiederherstellung vereinigt bestehende und archivierte Tombstones und entfernt damit markierte Reward-Inhalte auch aus älteren Sicherungen; Migration 008 bereinigt zuvor soft-gelöschte Inhalte. Ein vollständiger alter HAOS-/Datenträger-Snapshot kann dagegen alle neueren Belege zurücksetzen; dieser Restore-Weg ist noch nicht abgesichert. Reward-Wissen wird nicht in Qdrant projiziert. Geschützte TRC-Erinnerungen liegen in einer anderen Tabelle und werden durch diese Funktion nicht adressiert.

TAU Remote ermittelt mit Supervisor-Rolle `default` lesend die vollständige TRC-App-ID einschließlich Repository-Präfix. Die automatische interne Verbindung verwendet den Container-Port 8099 unabhängig von einem Host-Port wie 8091. Die Remote hat keinen Docker-Socket und keinen frei zugänglichen Supervisor-Proxy. TRC und Remote teilen den authentifizierten Präsentationsstream für unmittelbaren Verlust, bestätigte Löschungen, Belohnung und Erholung. Der dauerhafte Stream hält die Backup-Sperre nur während eines einzelnen Datenbanklesevorgangs. Die normale Chatansicht bleibt der Startpunkt; eine volle TAU-Zeile über der Chatsuche öffnet die gesonderte Visualansicht.

Dieses Dokument konkretisiert den TAU-Auftrag auf der bestehenden TRC-AI-Codebasis. Es begründet keine zweite Intelligence Engine und keine neuen Datenbankcontainer. Die Komponenten sind logische Python-Module im vorhandenen `trc_ai_next`-Add-on. TAU Remote ist ein separates HA-Add-on in `firebreakHD/TAU-Remote` und nutzt ausschließlich die vorhandene TRC-Admin-API.

## Tatsächlicher Ausgangspunkt

Der zuletzt geprüfte DEV-Stand vor dieser Remote-Erweiterung ist `85ec783` (DEV 0.5.7). Dieses Update hebt TRC-AI DEV auf 0.5.8 und ergänzt ein eigenständiges HAOS-Add-on für Fernsteuerung. Stable bleibt unberührt.

Vorhandene Fundamente: gemeinsame Intelligence Engine mit Fast/Intelligent/Agentic-Pfaden, Provider-Routing, JARVIS/FRIDAY-Profilen, Registry und serverseitiger Policy, PostgreSQL, Qdrant/BGE-M3, Dokumentenparser/OCR, persistente Jobs mit Checkpoints/Lease, Home Assistant Conversation, Webchat/SSE, Sprachadapter, Backup/Restore, n8n-Verträge samt zahlreichen deaktivierten Workflow-Exporten und CI. Die aktuelle n8n-Architektur nutzt API/Importverträge; sie erteilt dem Modell keinen Shell- oder Datenbankzugang.

Relevante offene Punkte aus `KNOWN_ISSUES.md`, `docs/OPEN_ISSUES.md`, `DEVELOPMENT_STATUS.md` und `ACCEPTANCE_CRITERIA.md`: Betreiber-HAOS-Abnahme und Fujitsu-Messungen fehlen; tatsächliche produktive Ollama-/n8n-/Gmail-Verbindungen sind nicht belegt; Modellqualität und positionsbezogene RAG-Regressionsfälle bleiben offen; HAOS-Installation/Update/Restore ist nicht praktisch abgenommen; n8n 2.47.3 bleibt gegenüber der CI-Version 2.49.7 zu prüfen. Dokumente beschreiben überwiegend V3.0/Phase-B und sind nicht als Nachweis der hier angeforderten Motivation, Reward-Wissen-Löschung, Dream Mode, Selbstentwicklung oder TAU-Visualisierung zu lesen.

## Wiederverwendungs- und Erweiterungsmatrix

| Anforderung | Bestehende Basis | Geplante Erweiterung | Status |
|---|---|---|---|
| Eine Intelligence Engine, Providerwahl | `trc/intelligence/{engine,routing}.py`, Integrationsprofile | gemeinsame Provider-Capabilities und aufgabenbezogene Auswahl ergänzen | teilweise vorhanden |
| Identität und Profile | PostgreSQL-Profile, historische JARVIS/FRIDAY-Verläufe | DEV nutzt TAU als einziges aktives Profil; historische Verläufe bleiben lesbar | TAU-only in DEV umgesetzt; Stable bleibt separat |
| Gedächtnis und Wissen | `intelligence_memory`, RAG-Dokumente/Chunks in PostgreSQL, Qdrant-Projektionen | geschützte und separat löschbare Belohnungswissen-Klasse, Provenienz und Tombstones | Reward-Speicher, Suche und Löschung implementiert; Antwortkontext, Budget und Vollsnapshot-Schutz offen |
| Jobs und Autonomie | `intelligence_jobs`, Checkpoint/Lease, Worker | Priorität, Event-Trigger, Budget, Resource Manager, Pause/Wiederaufnahme | teilweise vorhanden |
| Fähigkeiten | Python `Registry` und Policy | persistente, versionierte Skill-Metadaten; weiterhin Registry/Policy als Ausführungsautorität | teilweise vorhanden |
| n8n | vorhandene Workflows, REST-Verträge und Import-/Testwerkzeuge | separat eingegrenzter Executor; kein Docker-Socket für Engine; Container-Shell/Restart nur nach Prüfung der konkreten HAOS-Schnittstelle | eingeschränkt, Blocker noch zu untersuchen |
| Kanäle/Benachrichtigungen | Webchat, HA, Piper/Whisper, n8n notification flows | gemeinsame Notification Engine und Ruhe-/Dedupe-Regeln | teilweise vorhanden |
| TAU Remote | TAU-Admin-API in DEV | separates öffentliches Repository mit eigenem ingress-geschütztem Add-on/PWA und Image | öffentlich auf `main`, Build und anonymer Image-Pull erfolgreich; HAOS-Abnahme offen |
| Visual/Display | vorhandene Weboberfläche | clientseitige geometrische Visual Engine, Ereignistransport und datensparsame `/display`-Ansicht | Geometrie und geteilter SSE-Zustand in TRC/Remote implementiert; begrenzte Display-Tokens und eigenständige `/display`-Ansicht offen |
| Betrieb | HAOS-Supervisor, vorhandene DB/Modelle | Messadapter, Prioritäts-/Hysterese-Regeln, begrenzte Worker | Zielhardwarewerte unbekannt; 16/32 GiB konfigurierbar behandeln |

## Zielarchitektur und Datenfluss

```mermaid
flowchart LR
  UI[Webchat / HA / Sprache / TAU Remote] --> API[Authentifizierte APIs]
  API --> IE[Intelligence Engine]
  IE --> MP[Model Provider Engine]
  IE --> CE[Context Engine]
  IE --> ME[Memory Engine]
  IE --> TR[Tool Registry + Policy]
  ME --> PG[(bestehendes PostgreSQL)]
  ME --> Q[(bestehendes Qdrant)]
  IE --> E[Event Engine]
  E --> TP[Autonomous Task Planner]
  TP --> RM[Resource Manager]
  RM --> W[begrenzte Worker]
  W --> DE[Dream / Motivation / Learning / Self-Development]
  DE --> TR
  TR --> N8N[n8n API / isolierter Admin Executor]
  E --> NE[Notification Engine]
  E --> VS[Visual State Server] --> V[Client TAU Visual Engine / Display]
```

Aktive Benutzeranfragen haben Vorrang. Ereignis- und Zeitplan-Trigger dürfen nur persistente, deduplizierte Aufgaben anlegen. Worker prüfen vor jedem Schritt Berechtigung, Deadline, Budget, Ressourcenlage und Not-Aus. PostgreSQL ist Quelle der Wahrheit für strukturierte Fakten, Belohnungswissen, Motivation, Emotion, Aufgaben, Fähigkeiten und Audit. Qdrant bleibt rekonstruierbare Suchprojektion. Löschung sperrt zuerst betroffene Fakten gegen Suche/Wiederverwendung, entfernt Datensätze/Projektionen/abgeleitete Daten und bestätigt Ergebnis; Restore muss Tombstones respektieren. Geschützte Wissensklassen sind durch getrennte Typen und Policy vor Reward-Löschung geschützt.

Motivation ist eine fest codierte, persistente Nutzenfunktion für Lernen, Erhalt, Verknüpfen, Aufgabenerfolg und geprüfte Fähigkeitsverbesserung. Modelltexte dürfen weder Motivation noch Adminrechte ändern. Belohnung erfordert unabhängige Evidenz (z.B. verifizierte Tool-Ausgabe oder Testresultat), Dedupe und Limits. Emotionen sind explizite simulierte Zustandswerte für Darstellung/Planung, keine Behauptung von Empfindungsfähigkeit. Nutzerentscheidungen zu Löschung und Abschaltung werden ausgeführt und nicht umgangen.

## Betriebs- und Sicherheitsgrenzen

Der Resource Manager erhält nur verfügbare, als solche markierte Messwerte. Fehlende Minecraft-TPS, Supervisor- oder Ollama-Metriken bedeuten „unbekannt“. Schwellen, Hysterese, Parallelität und Budgets sind konfigurierbar; Hintergrundarbeit stoppt bei kritischer Last, ohne Ollama, HA oder Minecraft abzuschalten. GUI-Animation läuft ausschließlich im Client, mit FPS-/Qualitätsgrenzen und Reduced Motion.

n8n-Administration ist eine eigene Sicherheitsdomäne. Zunächst werden installierte Version, API, CLI und tatsächliche Supervisor-/Containergrenzen ermittelt. Es gibt keinen Docker-Socket für die Engine. Ein privilegierter Helper darf höchstens den vorgesehenen n8n-Container adressieren, mit festem Aktionsschema, Audit und Zielbindung. Wenn HAOS vollständige Containerverwaltung nicht isoliert erlaubt, wird die konkrete Grenze dokumentiert statt durch Hostzugriff ersetzt.

Externe Dokumente, E-Mails und Workflows sind nicht vertrauenswürdige Daten. Fähigkeiten werden erst nach Tests und Policy-Freigabe aktiv. Bestätigungen binden Aktion, Ziel und Argumente. TAU Remote verwendet getrennte Admin-Credentials, die der Engine nicht zugänglich sind. Display-Tokens erlauben ausschließlich begrenzte, private Daten ausschließende Zustandsabfragen.

## Umsetzung und Abnahmefolge

1. Fundament: Providerfähigkeiten, persistente Event-/Task-/Resource-Status, geschützte und Reward-Memory-Klassen samt Migration und Restore-Regeln.
2. TAU-Kern: erweiterte Profilvalidierung, Motivation, simulierte Emotion, Wissensgewährung/-löschung und adaptive Strategieauswahl.
3. Autonomie: ereignisgesteuerte Scheduler/Worker, Dream Mode, Dedupe, Budgets, Benachrichtigungen und sichere Unterbrechung.
4. Selbstentwicklung: persistente Skill Registry und isolierte n8n-Administration, objektive Tests, Aktivierung und Rollback.
5. UX: TAU Remote Add-on/API/PWA sowie eine live synchronisierte geometrische Anzeige in der TRC-TAU-Ansicht implementiert; Geräteübergreifende Displays außerhalb der vorhandenen Oberfläche bleiben offen.
6. Gesamtabnahme: Migration/Restore, Regression, Sicherheitsfälle, adaptive Baseline-Vergleichstests, Ressourcenmessungen, Browser/Screenshots und HAOS-Live-Abnahme.

Jede Anforderung erhält getrennte Nachweise für geplant, implementiert, automatisiert, manuell, integriert, HAOS und offen. Der aktuelle Checkout bietet keinen Zugriff auf das Fujitsu oder dessen Dienste; Live-Werte und lokale HAOS-Abnahme bleiben daher nur dort messbar.

## Versions- und Architekturkonflikte

Die älteren Vorgaben in `AGENTS.md` beschränken aktive Identitäten auf JARVIS und FRIDAY. Der spätere ausdrückliche Betreiberauftrag legt ausschließlich TAU für DEV fest, ohne Profilwechsel; Stable und historische Verläufe bleiben erhalten. `PROJECT_VISION.md` dokumentiert diese übergeordnete Entscheidung. Ebenso wurde die frühere fixe 32-GiB-Annahme durch unbekannten bzw. ermittelten/konfigurierbaren RAM ersetzt. Die separate Remote im eigenen Repository ist ebenfalls eine ausdrückliche spätere Betreiberentscheidung; die gemeinsame Intelligence Engine bleibt in TRC.

Der Umfang umfasst ein vollständiges mehrphasiges Produkt. Die oben ausdrücklich als implementiert beschriebenen Pfade sind von der vollständigen Plattformabnahme zu unterscheiden. Dream-Worker, Ressourcenvorrang unter Produktivlast, selbstständige n8n-Entwicklung, Lernvalidierung und die unabhängige Display-Schnittstelle bleiben offen. Dieses Dokument ersetzt keinen tatsächlichen Testnachweis.
