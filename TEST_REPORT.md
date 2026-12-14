# Testbericht V3.0 · Phase A

Die folgenden Abschnitte halten historische Nachweise fest. Der aktuelle Bericht zu DEV 0.5.20, TAU Remote 0.1.15, tatsächlich gefundenen Fehlern und offenen HAOS-Abnahmen steht unter [docs/TEST_REPORT.md](docs/TEST_REPORT.md).

Getestete Quellrevision `875d02836672e0d34e787378c04fbc4f1a477ecb` (`v0.7.0`). Phase A ändert die Produktlaufzeit nicht. Tests des geerbten Codes sind Bestandsnachweise. Der Next-Teststatus A bis AJ steht in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).

| Prüfung | Ergebnis | Umgebung |
| --- | --- | --- |
| Versionskonsistenz, YAML/JSON, OpenAPI und Vertragsbeispiel | Bestanden | Lokaler v0.7.0-Checkout |
| Netzwerktests, Browser-JavaScript- und Shell-Syntax | Vier Netzwerktests und Syntax bestanden | Lokal, ohne echte Supervisor-Instanz |
| n8n-Exporte und Unit-Tests | 53 Exporte validiert, 11 Unit-Tests bestanden | Lokales Node |
| SHA256 von v0.7.0 | Vier Release-Dateien stimmen mit SHA256SUMS überein | Lokal heruntergeladene öffentliche Release-Assets |
| Supervisor Repository- und App-Identität | Parser akzeptiert `#dev` und `#codex/backend-integration`. Die berechneten App-IDs unterscheiden sich von der Basis-URL | Extrahierte Originalfunktionen aus Supervisor 2026.11.1, kein Geräteversuch |
| Originaler AMD64-Build am Tag | GitHub-CI bestanden | Offizieller Workflow und unveränderte Hash-Locks |
| Lokal wiederholter AMD64-Build | Bestanden mit Cloud-CA als BuildKit-Secret in beiden Paketmanagern | Temporärer lokaler Dockerfile, keine Repository-Änderung |
| Funktion, Upgrade, Restore und LiveSync | GitHub-CI bestanden | Isolierte Instanzen mit realem PostgreSQL, Qdrant, Core, Chromium, CouchDB und CLI. Synthetische Inhalte und Modell-Protokoll-Fixture |
| Lokaler Upgrade- und Obsidian-Smoke | Bestanden nach Wiederholung, Exit 0. v0.6.0 → v0.7.0, reale Datenbanken, E2EE, Rollen, RAG, Worker-Neustart, kaltes Backup und Restore | Docker mit synthetischen Testdaten und Ollama-Fixture. Core und Chromium stammen aus der separaten Tag-CI |
| n8n-Laufzeit | GitHub-CI bestanden | Isoliertes n8n 2.49.7. Die Betreiber-Version 2.47.3 bleibt offen |

Quellen für die CI-Kennzeichnung. [v0.7.0 AMD64-CI](https://github.com/firebreakHD/TRC-AI/actions/runs/46632566845) · [v0.7.0 n8n-CI](https://github.com/firebreakHD/TRC-AI/actions/runs/46632566864) · [Vorherige Testberichte](docs/TEST_REPORT.md)

## Fehlgeschlagene Versuche und Abgrenzung

- Der erste lokale v0.7.0-Build brach in `npm ci` ab. Der erneute Build mit lokalem CA-Secret für npm und pip lief durch. TLS-Überprüfung blieb aktiv.
- Der erste lokale v0.7.0-Smoke erreichte den Obsidian-Teil, brach jedoch beim Start des Tests aufgrund der im Cloud-Checkout restriktiven Dateirechte ab. Die Testdateien wurden lokal auf lesbare Fixture-Rechte gesetzt.
- Der frühere v0.6.0-Smoke kam lokal bis zur Assist-Option. Der Core-Image-Pull scheiterte beim Entpacken an verfügbarem Speicherplatz. Die GitHub-CI des ausgelieferten Tags deckt die Core-Abnahme ab.
- Die älteren Obsidian-PR-Revisionen hatten rote CI-Läufe. Der tatsächlich veröffentlichte Commit und seine Workflows waren grün.
- Eine eigene Next-Hardwareabnahme, reale Ollama-Tool-Aufrufe, produktive CouchDB-/n8n-Anbindungen und eine Messreihe auf dem Fujitsu stehen aus.

## Bestandsbeobachtungen und Performance

V3.0 berichtet eine auf HAOS verarbeitete PDF mit 18 PostgreSQL-Segmenten, bestätigten Qdrant- und Ollama-Aufrufen und Auftrag `done`. Die darauf folgende Anfrage nach dem letzten Abschnitt erhielt laut Benutzer eine unpassende Stelle von Seite 1. Das trennt technische Indexierung von semantischer Qualität. Tests X, Y, Z und AJ prüfen den Unterschied ausdrücklich.

V3.0 nennt für `qwen3:4b-instruct` eine einzelne Inferenz von ca. 12,9 s mit ca. 7,9 s Prompt-Verarbeitung und 2,6 s Generierung. Das ist eine Betreiberbeobachtung. Der lokale synthetische Lauf lieferte beim Bestands-Upgrade einen 0.6.0-REST-Abschluss von 2,544 s und für 0.7.0 ein erstes SSE-Textdelta bei 0,015 s sowie Abschluss bei 2,419 s. Die Werte erfassen Transport und Fixture-Zeiten. Sie belegen weder echte Modellgeschwindigkeit noch Sprachlatenz. Zielhardware-Benchmarks folgen in Test R. [Frühere Bestandsmessungen](docs/PERFORMANCE.md)

## Phase B · ausführbare Grundfunktion

| Prüfung | Ergebnis | Umgebung |
| --- | --- | --- |
| `tests/phase_b.py` | Fast Path, zwei Profile, Bearer-Rollen, dynamische Kalender-/Aufgaben-Kombination, Schemafehler, Wissensmodus-Sperre, Gedächtnis und Hintergrundcheckpoint geprüft | Normale HTTP-API mit PostgreSQL 18, realen Testimporten und Ollama-Fixture |
| Neuer Registry-Adapter | Nur durch Registrierung verfügbar und von der Engine ausgewählt. Keine Änderung der Orchestrierung für das neue Werkzeug | Separater Python-Lauf im selben Container |
| Neustart | Container nach dem ersten Werkzeugschritt neu gestartet. Gespeicherter Schritt erhalten und Job mit Lease-Generation 2 abgeschlossen | Echter Neustart, PostgreSQL-Volume und Modellprotokoll-Fixture |
| `tests/phase_b_model.py` | **Bestanden** mit `qwen3:4b-instruct`. Nativer Tool Call, tatsächliche Ausführung eines synthetischen Lesewerkzeugs und belegte Ausgabe. Gesamt 22,048 s | Ollama 0.40.19, lokaler CPU-Dienst auf dem Cloud-Rechner mit vier CPU-Quota-Kernen, kalter Einzelversuch |
| Vergleich `qwen3:0.6b` | Zwei Versuche fehlgeschlagen. Die Antwort nannte den Wert nicht oder verletzte das Antwortschema | Reales kleines Ollama-Modell, kein Beleg für Eignung |
| Bestandsregression | Docker-Upgrade `v0.6.0` auf den Entwicklungsstand, Altchat-Provenienz, Obsidian/E2EE, Berechtigungsgrenzen, Neustart und kalter Restore bestanden | Lokaler v0.7.0-Container mit eingebundenem Entwicklungsquellcode und neuer SQL-Migration, Qdrant/CouchDB real, Modell-Fixture |
| Chromium-Mobilansicht | Bestanden. Genau zwei Profile, Speichern einer FRIDAY-Erinnerung über das Formular und Abruf im Webchat | Chromium im 390 × 844 Test-Viewport mit synthetischen Testdaten |
| Statische Prüfungen | Python-Kompilierung, YAML/OpenAPI, Netzwerktests, JavaScript- und Shell-Syntax | Lokal |

Der erste Phase-B-Lauf brauchte explizite Kalender- und Aufgabenfreigaben für die Testfixture. Der erste Bestandsregressionslauf versuchte einen Admin-Upload in einen Chat eines anderen Bearer-Kontos. HTTP 404 entspricht der neuen Besitzergrenze. Der Wiederholungstest prüft zusätzlich den erfolgreichen Upload im eigenen Admin-Chat.

Fixture-Laufzeiten und die reale Einzelmessung dienen der Nachvollziehbarkeit. Der Zielhardware-Benchmark, Browserkompatibilität außerhalb der geprüften Ansicht, echtes HAOS und die produktiven Dienste werden gesondert abgenommen.

## DEV-Auftrag vom 3. Dezember 2026

- Store-Metadaten statisch geprüft. Der gemeinsame Katalog enthält genau die beiden Slugs `trc_ai` und `trc_ai_next`. Die Konfigurationsschemata sind konsistent, beide nutzen Ingress ohne vorkonfigurierten Host-Port und DEV hat manuelles Booten. Separate Logos und Icons sind vorhanden. Der DEV-Image-Veröffentlichungsjob wurde auf YAML- und Shell-Syntax geprüft.
- Upgrade und Bestandsregression bestanden. Im isolierten Docker-Lauf mit eingebundenem Entwicklungsquellcode wurden ein vorhandener Hermes-Modus und ältere Profilfreigaben migriert, und die alte Verbindung lässt sich in DEV nicht mehr aktivieren. Vorhandene Chats, Workflow-Belege, RAG, Obsidian mit E2EE sowie kaltes Backup und Restore wurden geprüft. PostgreSQL, Qdrant und CouchDB liefen tatsächlich. Ollama war in dieser Regression ein Protokoll-Fixture.
- Vier Netzwerktests, YAML-/OpenAPI-/JavaScript-Prüfungen und 53 n8n-Exports mit 11 n8n-Unit-Tests bestanden. Die exportierten Workflows sind deaktiviert. Bestehende produktive n8n-Flows und deren Anmeldedaten wurden nicht verändert.
- Offen bleiben der öffentliche GHCR-Pull eines DEV-Releases, der gemeinsame freigegebene Store-Kanal, die Installation und Aktualisierung beider Apps auf HAOS sowie der Bonsai-Lauf. Die Modellkarte ersetzt keine praktische Modellqualifikation.

## Gemeinsamer Store-Katalog und DEV 0.1.0

- Die DEV-Tag-CI bestand AMD64-Build, Upgrade-Fixture, Chromium, Home Assistant Core, CouchDB/LiveSync, Backup, Restore und Phase-B-Neustart. Der isolierte n8n-Workflow-Lauf war ebenfalls grün. [DEV-CI](https://github.com/firebreakHD/TRC-AI/actions/runs/47067130233) · [n8n-CI](https://github.com/firebreakHD/TRC-AI/actions/runs/47067130412)
- Das veröffentlichte DEV-Image ist anonym abrufbar. Manifest und Konfigurationsblob belegen Linux/AMD64, Version 0.1.0 und die zugehörige TRC-AI-Quelle. [DEV-Prerelease](https://github.com/firebreakHD/TRC-AI/releases/tag/next-v0.1.0)
- Der Store-Katalog unter der freigegebenen bestehenden URL enthält `trc_ai` und `trc_ai_next`. Die fünf DEV-Dateien sind die einzige Änderung des Katalogcommits, der Stable-Paketbaum ist bytegleich. Die praktische Parallel- und Update-Abnahme auf HAOS steht aus. [Katalogcommit](https://github.com/firebreakHD/TRC-AI/commit/f7a3a9b8b03a4fdb6cd98d91ae44d07a137ea4f7)

## DEV 0.2.1 · Daily Briefing

| Prüfung | Ergebnis | Umgebung |
| --- | --- | --- |
| Daten und Rollen | Tageskalender, Aufgaben, Gmail-Metadaten, Inbox-Filter, Erledigt-Markierung und gesperrte Chat-/Workflow-Zugänge geprüft | HTTP, PostgreSQL, synthetische Importdaten |
| Text und Versand | Antwortvorschlag, Volltext, exakte Entwurfsrevision, Pflichtbestätigung, zwei parallele Freigaben mit einem Versandaufruf sowie unklarer Versand ohne erneuten Aufruf geprüft | Isolierte Modell- und Maildienste |
| Darstellung | Mobile Navigation, Inbox-Detail, Versanddialog und Datumswechsel geprüft. Desktop-Posteingang und Nachricht stehen nebeneinander | Chromium mit 390 × 844 und 1440 × 900 |
| Regression und Build | Bestehende Chat-, Upgrade-, Assist-, Obsidian- und Restore-Prüfungen im AMD64-Workflow | [CI des ausgelieferten Tags](https://github.com/firebreakHD/TRC-AI/actions/runs/47073589420) |

Im ersten Lauf des Release-Tags blieb das Assistentenfeld des bestehenden Chat-Tests leer. Der identische Quellstand bestand den Test im DEV-Branch und im Wiederholungslauf des Release-Tags. Die Prüfung mit der privaten HAOS-, Gmail-, n8n- und Obsidian-Installation steht aus. Die bewusste Aktivierung der Gmail-Tests benötigt getrennte Test-Zugänge. [Konfiguration](docs/CONFIGURATION.md#daily-briefing-in-trc-ai-dev-021)

## Portables Backup · DEV 0.3.0 und Stable-Kandidat

| Prüfung | Testverhalten |
| --- | --- |
| Rollen und Archiv | Workflow-Rolle gesperrt. Passwortverschlüsselung, einmaliger Download, Upload, falsches Passwort, beschädigtes Archiv und neuere Version geprüft |
| Selektiver Restore | GUI-Intervall wiederhergestellt und Ziel-Integration erhalten |
| Vollständiger Restore | PostgreSQL-Import, Originaldokument, Chat-Anhang und Qdrant-Projektion geprüft |
| Rollback und Neustart | Injizierter Fehler beim Austausch einer Datei hat den Zielstand wiederhergestellt. Eine beim Neustart unterbrochene Sicherung behält den Vorgangsstatus |
| Zeitplan und Aufbewahrung | Zwei lokale Sicherungen über den Zeitplanschritt ausgeführt. Die konfigurierte Maximalanzahl ist eingehalten |
| Stable nach DEV | Archiv aus dem Stable-Kandidaten in eine getrennte DEV-Instanz übernommen. Chats, Anhänge, Vektoren und Marktdaten geprüft. Importierte n8n-Verbindung bleibt deaktiviert |
| Browser | Chromium bei 1440 × 900 und 390 × 844. Anlage und Passwortvalidierung über die Oberfläche geprüft |

Verwendet wurden isolierte PostgreSQL-, SQLite- und Qdrant-Instanzen mit synthetischen Testdaten. Die Übernahme einer privaten Installation auf HAOS, die Freigabe im echten Supervisor und Langzeittests mit großen Datenbeständen wurden nicht ausgeführt. [DEV-CI](https://github.com/firebreakHD/TRC-AI/actions/runs/47164372241) · [Stable-PR](https://github.com/firebreakHD/TRC-AI/pull/14)

## DEV 0.4.0 · Einrichtungsassistenten

Chromium durchlief die manuelle Vault-Einrichtung und den Setup-URI-Import gegen eine isolierte CouchDB-Verbindungsfixture. Geprüft wurden Fehlermeldungen, Zurück und Abbrechen, gespeicherte Filter, der Vault-Status vor dem ersten Sync, Pause und Fortsetzen, Dienstprofile, einen wöchentlichen Sicherungszeitplan und die Wiederherstellung eines portablen Backups. Die Screenshots des hellen Desktopdialogs und des dunklen Smartphone-Dialogs wurden visuell geprüft.

Der Goldpreis-Fallback wurde mit einem strukturierten Markt-Tool-Ergebnis getestet. Bei fehlenden Marken verwirft der Test die unbelegte Modellantwort und verwendet belegte Tool-Daten. Eine ungültige Quellenmarke bleibt ein Fehler.

Die tatsächlichen CouchDB- und Home-Assistant-Zugangsdaten, das Vault-Inventar, die produktive Assist-Pipeline sowie der Kursimport der Betreiberinstallation wurden nicht verwendet.

Der Release-Workflow prüft außerdem bestehende Chat-, Backup-, Obsidian- und Ingress-Pfade. Die Desktop- und Smartphone-Aufnahmen liegen im Artefakt der CI. [CI und Screenshots](https://github.com/firebreakHD/TRC-AI/actions/runs/47778188702)

## DEV 0.5.1 · Integrationskatalog

| Prüfung | Ergebnis |
| --- | --- |
| Aufbau und Navigation | Chromium öffnete genau einen Obsidian-Einstieg. CouchDB erscheint bei erhaltenem Profil unter Diagnose. Die Smartphoneansicht wechselt zwischen Liste und Detail. Keine JavaScript-Fehler oder horizontalen Überläufe in den geprüften Ansichten. |
| Vaults und bestehende Profile | Manuelle Anlage und Setup-URI-Import ergaben zwei persistente Vaults. Mit gespeicherten Zugangsdaten ließen sich die Vault- und CouchDB-Verbindungen prüfen. Filter, deaktivierte Automatik, ausgeschlossene Privatpfade und fehlende Privatfreigabe wurden geprüft. |
| Verbindungsassistenten | Home Assistant, Ollama, die LLM-Fassade, n8n und Nextcloud ließen sich gegen Testdienste einrichten und speichern. Falsche Zugangsdaten, Zurück und Abbrechen wurden geprüft. |
| Weitere Regressionen | Browserprüfungen für den portablen Restore und Sicherungszeitplan sowie vier Netzwerktests bestanden. |
| Visuelle Abnahme | Die alte Oberfläche wurde aus den Originaldateien des Tags `next-v0.4.0` gerendert. Übersichten, Details für Obsidian, Home Assistant und Ollama, zwei Vaults und der Dialog wurden auf Desktop (1440 × 900, hell) oder Smartphone (390 × 844, dunkel) visuell verglichen. |

Die erste Release-CI für 0.5.0 fand eine deaktivierte Prüfschaltfläche nach dem direkten Speichern. Der korrigierte Stand 0.5.1 prüft die Aktion im Katalogtest und in der bestehenden Browser-Regression. 0.5.0 erschien weder in der Registry noch im Store. [Erster CI-Lauf](https://github.com/firebreakHD/TRC-AI/actions/runs/47783886576)

Die lokalen Browserprüfungen liefen in Chromium gegen die isolierte App mit Testdaten. Die AMD64-Release-CI bestand auch die bestehenden Prüfungen für Chat, Home Assistant Core, nachgebildeten Supervisor-Ingress, CouchDB/LiveSync, Migration, Backup und Wiederherstellung. Ein lokaler Wiederholungslauf des vollständigen Assistententests brach beim Backup wegen des verfügbaren Docker-Speichers ab. Der direkte Profiltest bestand lokal, der vollständige Assistententest im GitHub-Runner. Ein Update auf dem privaten HAOS wurde nicht ausgeführt. [Release-CI](https://github.com/firebreakHD/TRC-AI/actions/runs/47784928145) · [Vorher-Nachher-Screenshots](https://github.com/firebreakHD/TRC-AI/actions/runs/47784928145/artifacts/16044623444)
