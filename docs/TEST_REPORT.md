# Testbericht für TRC-AI

## 14. Dezember 2026 · DEV 0.5.20 und TAU Remote 0.1.14

| Prüfung | Tatsächlicher Stand |
| --- | --- |
| HA-Updatekatalog | Ursache gefunden: `codex/backend-integration` meldete noch 0.5.18, während DEV/Image 0.5.19 veröffentlicht waren. Katalog auf 0.5.19 gepusht und über die GitHub-API zurückgelesen; die nächste Veröffentlichung synchronisiert ihn automatisch. |
| Reward-Löschung / SSE | Der vollständige Vorgängerlauf deckte HTTP 500 in der Löschung auf. Zwei falsche Tupelzugriffe auf Dictionary-Datenbankzeilen sind korrigiert. Aktuelle Quellen gegen echte PostgreSQL-API mit tatsächlichem Remote-Proxy geprüft. |
| Gemeinsamer PC-/Handy-Lauf | Unter nachgebildeten HA-Ingress-Präfixen: erste bestätigte Löschung plus PC-Verlustanzeige nach 0,791 s, zweite Bestätigung nach 3,375 s. Nach Loslassen unveränderter Zähler; genau zwei Löschereignisse; geschützte Erinnerung vorhanden. Zwei getrennte Browserkontexte, Desktop 1440×900 und Mobil 390×844; Screenshots erzeugt und angesehen. |
| Remote 0.1.14 | Vier Unit-Tests, JavaScript-/Python-Syntax und Browserregression bestanden: erster Druck, drei Sekunden, progressiver Verlust, Loslassen, Offline/Touch-Abbruch/Seitenwechsel, getrennte Token-/TLS-/Verbindungsfehler. Stream und Belohnung zusätzlich unter einem Ingress-Präfix geprüft. Build/Publikation `49289804654` erfolgreich; GHCR-Manifest und Release v0.1.14 vorhanden. |
| Prüfumgebung | Lokaler Pair-Test bindet aktuelle Quellen in das bereits gebaute Runtime-Image mit unveränderter Dependency-Lockdatei ein. Der neue Komplettimage-Pull scheiterte am verfügbaren VFS-Speicher. Dies ist kein HAOS-Live-Test und kein Nachweis der realen Ollama-/Piper-/Minecraft-Last. |
| CI des Vorgängers | Run `49287693595`, Versuch 2: Upgrade, Migration, API, OCR/RAG, echter Assist-Core, Obsidian/CouchDB, Browser, Neustart, kaltes Backup/Restore und Phase B bestanden; DEV-Reward-Test fand den inzwischen korrigierten HTTP-500-Fehler. |
| CI 0.5.20 / HAOS | Vollständiger Lauf für den korrigierten Stand und anschließende Veröffentlichung folgen. Supervisor-Update, DNS/Token am Fujitsu und Sprachausgabe über das konfigurierte HA-Skript sind Vor-Ort-Abnahmen. |

Die folgenden Abschnitte dokumentieren frühere Versionsstände und ihre jeweiligen Prüfgrenzen.

## Lokal bestanden

| Prüfung | Ergebnis |
| --- | --- |
| Build | Linux/amd64-Docker-Image. Abhängigkeiten aus der Hash-Lockdatei installiert. |
| Metadaten und Vertrag | YAML, JSON, OpenAPI 3.1, n8n-Beispiel und Versionskonsistenz validiert. JavaScript und Shell auf Syntax geprüft. |
| Start und PostgreSQL | PostgreSQL 18.7 erreichbar, SQL-Migration angewendet, automatischer PostgreSQL-Wiederanlauf mit geänderter Prozess-ID beobachtet. |
| Qdrant | Qdrant 1.18.0 erreicht, neue Collection und Vektor geschrieben und ausgelesen. PostgreSQL- und Qdrant-Ports waren über die Container-Netzwerkschnittstelle nicht erreichbar. |
| Workflow-API | Rollen, ungültige Eingaben, HTTP-Inhaltstyp, Größenlimit, Deduplizierung, paralleler Retry, Schlüsselkonflikt und verspätete Updates geprüft. |
| Control Center | Chromium mit Desktop- und Mobil-Viewport, heller und dunkler Systemmodus. Ungültige und gültige Anmeldung, Live-Status, Konfigurationsspeicherung und Abmeldung geprüft. |
| Stopp, Neustart, Wiederherstellung | Geordneter Stopp und Neustart. Kaltes Archiv in ein neues Volume entpackt. PostgreSQL-Daten, Qdrant-Vektor, Konfiguration und Idempotenzbeleg anschließend überprüft. |
| Python-Abhängigkeiten | `pip-audit` meldete für den Lockfile-Stand keine bekannten Schwachstellen. |

Die Inventur führte außerdem 10 Tests des bestehenden JARVIS-Repos, 3 statische Beeper-Tests und 19 Hermes-Talk-Tests lokal aus. Alle waren erfolgreich. Die Tests arbeiteten ausschließlich mit lokalen Fixtures und bestätigen keinen produktiven Betrieb.

## Ausstehende Abnahme

HAOS-Live-Tests stehen aus. Dazu gehören Installation durch Supervisor, Ingress, Upgrade-Migration, Rücksicherung des Supervisor-Backups und die Zielhardware-Messung. Dokumentenindexierung, OCR und Office-Verarbeitung, der unabhängige TRC-Chat und sein Betrieb bei gestopptem Add-on, Ollama, Hermes, MCP, produktive n8n-Workflows, Sprachdienste und Telefonie sind in der Zielumgebung offen.

## Netzwerkeinstellungen und Control Center 0.2.0

| Szenario | Ergebnis im isolierten Test |
| --- | --- |
| LAN ohne öffentliche Domain | Docker-Hostport und direkter Zugriff geprüft. |
| Home Assistant Ingress | Relativer UI-/API-Pfad hinter simuliertem Ingress-Präfix geprüft. Home Assistant Supervisor vor Ort offen. |
| HTTPS hinter Proxy und eigener Hostname | Lokaler HTTPS-Reverse-Proxy mit Test-CA und getrennten Test-Hostnamen geprüft. Öffentliche DNS-/ACME-Validierung offen. |
| Domain, interne Adresse und Port ändern | Geänderte Basisadresse mit Add-on-Neustart und persistente Dienstprofile geprüft. Zwei TCP-Ports in der lokalen Testumgebung geprüft. |
| Daten und Einstellungen nach Neustart und Rücksicherung | PostgreSQL-Belege, Qdrant, Präferenzen sowie maskierte Integrations-Credentials im neuen Docker-Volume geprüft. |
| Fehlerhafte Dienstadresse oder Zertifikat | Authentifizierter lokaler Dienst, nicht erreichbarer Port, Redirect-Abwehr, unbekannte CA und falscher Zertifikatsname geprüft. |
| Nicht vertrauenswürdige Forwarded-Header | Middleware mit vertrauenswürdigem und unberechtigtem Peer geprüft, ebenso Header-Überschreibung im HTTPS-Testproxy. |
| Editor, OAuth, Webhooks, WebSockets und SSE von n8n | Separate n8n-Abnahme in dessen Paket. Freigaben des tatsächlichen Google-Projekts und HAOS-Proxy-Abnahme vor Ort offen. |

Die Docker- und Chromium-Smokes verwenden ausschließlich Testdaten und kurzlebige Volumes. Das Netzwerkprofil wurde auf Desktop- und Mobilansicht getestet.

## Integriertes Backend 0.2.0

| Bereich | Nachweis |
| --- | --- |
| Container und Migration | amd64-Build mit PostgreSQL und Qdrant. Der CI-Smoke baut zusätzlich v0.1.0, schreibt einen synthetischen Bestandsdatensatz und prüft dessen Erhalt nach Migration. |
| Dokumente | Acht synthetische Uploads in Markdown, TXT, Digital-PDF, Scan-PDF, DOCX, XLSX, CSV und PNG. Word-Absatz und Docling-Tabelle, Excel-Tabelle und OCR-Belege werden abgefragt. Ein zusätzlicher Vault-Watcher-Fall prüft die Beibehaltung indexierter Quellen bei fehlendem Ordner. |
| Suche | Dauerhafte Chunks, Qdrant-Vektoren, Quellen und Ersatz einer Version. Lokales Reranking, leere Treffer und Fallback bei Modellfehler. Ollama-Protokoll im Backend-Test mit isolierten 1024-dimensionalen Vektoren und synthetischer Antwort. |
| Kompatibilität | Bestehendes n8n-Status- und Schreibformat, Replay, Konflikt, Admin-Lesen, Pagination und getrennte Rollen im Smoke. Generator und 53 n8n-Exporte werden separat geprüft. |
| Betrieb | Chromium Desktop/Mobil, HTTPS-Proxy mit simulierter Ingress-Route, PostgreSQL-Wiederanlauf, kaltes Archiv mit neuem Volume. Der Smoke fordert nach Entfernen der Testprojektion den Indexabgleich über die API an. |
| Sicherheit | Begrenztes Format und Upload, Ressourcenlimits, Ausschluss ungültiger Namen, TLS-Prüfung, Hashbindung. Python-Abhängigkeitsprüfung ohne bekannte Treffer im geprüften Lockfile. |
| Tatsächliche Modelle | Die WDB-RAG-Referenz v1.1.0 protokolliert echte BGE-M3-Vektoren mit 1024 Dimensionen und einen CPU-ONNX-Reranker. Die Add-on-Prüfung benutzt eine Protokoll-Fixture. OpenAI-kompatible externe Dienste und das installierte Ollama des Zielsystems sind gesondert zu testen. |
| Vor Ort offen | Installation über den echten HAOS-Supervisor, vorhandenes Ollama, Zielhardware unter gleichzeitiger Last und HAOS-Wiederherstellungsdialog. |

Die dokumentierten Befehle unter Installation verwenden ausschließlich synthetische Testdaten. Benachrichtigungen und Produktionszugänge sind dafür nicht erforderlich.

[Abnahmelauf in GitHub Actions](https://github.com/firebreakHD/TRC-AI/actions)

## TRC Intelligence 0.3.0

Die AMD64-Abnahme prüft den veröffentlichten Stand 0.2.0 als Upgrade-Quelle. Sie legt dort zuerst einen Bestandsdatensatz und einen bereits indexierten Beleg an. Der neue Stand prüft deren Erhalt, weiterhin funktionierende RAG-Suche und n8n-Import, Chatrollen, private und globale Anhänge, Streaming-Vertrag, Kontext, Abbruch, Archivierung, Löschung, Routing, kontrollierte Home-Assistant-Aktionen und Persistenz nach Neustart und kalter Rücksicherung. Chromium prüft Desktop und Smartphone, Drag-and-drop, Hell/Dunkel und einklappbare Administration. Der CI-Lauf veröffentlicht die visuellen Prüfaufnahmen.

Ollama, Hermes-Fehlerzustände, Home Assistant und der n8n-Bericht-Webhook werden mit synthetischen Loopback-Fixtures geprüft. Die Live-Abnahme von 0.3.0 auf dem Fujitsu, echte Modellantworten und die installierten Integrationen bleiben separate Prüfungen.

## Zentraler Chat 0.3.2

Die amd64-Abnahme baut 0.3.1 mit einem vorhandenen Chat, Dokument und Workflow-Datensatz als Upgrade-Quelle. Der Integrationstest prüft allgemeine Antworten, automatische Indexsuche, Zitatprüfung, gemischte Kurs- und Wissensquellen, Moduswechsel und blockierte Aktionen im internen Modus. Chromium prüft die dauerhaft sichtbaren Selektoren mit Desktop- und Touch-Viewport. Ollama-Antworten stammen in CI aus einer Protokoll-Fixture. HAOS, das native iPhone und das reale Ollama des Betreibers sind Vor-Ort-Prüfungen.

## Home-Assistant-Sitzung und Desktop-Rahmen 0.3.3

Der Browser-Test verwendet einen Ingress-Proxy als Fixture auf der Supervisor-Adresse eines isolierten Docker-Netzes. Er prüft Anmeldung ohne TRC-Token, Wiederanmeldung nach Laden, Upload, Admin-Rolle, Ablehnung gefälschter Header und getrennte Berechtigungen für n8n. Der Desktop-Chat wird in einem eingebetteten Rahmen mit wechselnder Fensterhöhe gemessen. Der echte Supervisor und die native Home-Assistant-App bleiben Vor-Ort-Tests.

## Strukturierte Antworten 0.4.0

Die isolierte Abnahme prüft Kursdaten und getrennte Spot-/Tagesreihen in PostgreSQL, Fensterwahl, Berechnungen, sichere Zugriffsgrenzen, Sensordaten und Recorder-Fixture, bereinigte Nachrichten, Berichtskomponenten und Wiederherstellung. Chromium prüft Desktop und Touch-Ansicht, deutsche Zahlenformate sowie die Tastaturwahl von Messpunkten. Tests auf dem Fujitsu mit realen Feeds und Geräten stehen aus.

## Home Assistant Assist 0.5.0

Die Abnahme startet Home Assistant Core 2026.11 im offiziellen Container gegen ein isoliertes Add-on. Sie prüft den Config-Flow, die Chat-Token-Rolle, Antworten, Kontext nach Reload, getrennte Nutzerzuordnungen und die Aktionsgrenze. Das Upgrade-Fixture bewahrt Chats, Einstellungen, indexierte Dokumente und Workflow-Daten aus 0.4.0.

## Chat- und Assist-Streaming 0.6.0

Die Pipeline testet den vorherigen Add-on-Stand 0.5.0 und das Update mit demselben Datenvolumen. Sie prüft Einstellungen und bestehende Chatverläufe, gesicherte Dokumente, den n8n-Vertrag und die Wiederherstellung aus einer Sicherung. PostgreSQL, Qdrant, SQLite, die TRC-API, Chromium und der offizielle Core-Container 2026.11.0 sind reale Testkomponenten.

Der reproduzierbare Ollama- und Home-Assistant-Datendienst liefert synthetische Testdaten. Die Tests prüfen frühe Deltas in Browser und Core, Deutsch-Anweisung und bereinigte Sprache, Kontext und Profile, direkte Berechnung, Anwesenheit, gespeicherte Börsenwerte und eine Kursfolgefrage, Rich Responses, Abbruch, Browser-Ingress, Ablehnung eines Workflow-Tokens am Ereignisstrom, simulierten Ollama- und TRC-Ausfall sowie eine einzige Lichtaktion bei wiederholter Bestätigung. Die Budgetfrage zu Stark Alpha nutzt ein ausdrücklich synthetisches Dokument. Die [Messung](PERFORMANCE.md) vergleicht den alten Statuspfad und den neuen Stream.

Auf dem Fujitsu offen sind die reale Ollama-Inferenz, das vorhandene Stark-Alpha-Dokument, gesprochenes Deutsch mit dem installierten Whisper und Piper, frühe hörbare Ausgabe und Abbruch am verwendeten Assist-Gerät sowie CPU und RAM unter gleichzeitiger Last.

## Dynamische Home-Assistant-Geräte

Der Core-Test nutzt die native Erkennung, einen echten authentifizierten HA-View sowie echte Register, Freigaben und Zustände mit Testentitäten. Geräteservices werden auf diesen Testentitäten simuliert. Die Prüfungen zählen die ausgeführten Services und prüfen Hinzufügen, Umbenennen, Entzug der Freigabe und Entfernen im laufenden Core. Der Test schaltet TRC vorübergehend auf die isolierte Core-Instanz und prüft eine Assist-Aktion mit authentifiziertem Benutzer. Ein separater Ingress-Browsertest verwendet synthetische HA-Antworten. Physische Geräte, Geräteverfügbarkeit im Haus und die produktive Ingress-Identität bleiben Vor-Ort-Prüfungen.

## Obsidian LiveSync 0.7.0

Der lokale Protokolltest verwendet CouchDB 3.5.0 und das offizielle CLI-Bundle 1.0.40 samt dessen Node.js 22.23.4 mit synthetischen Daten. Er prüft Setup-URI mit richtiger und falscher Passphrase, unverschlüsselten Export, E2EE mit verschlüsselten Pfaden, getrennte Vaults mit gleichnamigen Dateien, Inhaltsänderungen, neuen Bestand, Umbenennen, Entfernen und erneute Verifikation am unveränderten Stand. Ausgefallene CouchDB und falsche Vault-Passphrase lassen den bisherigen Spiegel bestehen. Die Fingerabdrücke von Version, Notizbestand und lokalen CouchDB-Dokumenten werden vor und nach jedem Export verglichen. Direkte Schreib- und Löschanfragen am Adapter werden abgewiesen. Ein lesender POST wird erfolgreich ausgeführt.

Der Update- und Integrationstest baut das amd64-Paket, startet reale CouchDB, PostgreSQL, Qdrant und die Upstream-CLI und prüft das Upgrade von 0.6.0. Die API-Tests prüfen die Admin- und Chatrollen, Geheimnisschutz, Quellen auf dem bestehenden Chatpfad und das bestätigte lokale Entfernen eines Vaults. Synthetisches Ollama und Testnotizen ersetzen die produktiven Dienste und Inhalte.

Ein lokaler Einzeldatei-Export mit dem gepinnten Node-Binary dauerte 4,237 Sekunden bei 146,9 MiB Spitzen-RSS des Kindprozesses. Diese Messung enthält keine Embeddings und beschreibt keine Laufzeitgarantie.

Auf dem produktiven Fujitsu sind Kompatibilität der bestehenden Vault-Profile, Vertrauen in die verwendete CA, Exportdauer und Speicherbedarf bei realer Vault-Größe separat zu prüfen. TRC wurde in dieser Arbeit nicht auf dem produktiven HAOS-System installiert.

## Portables TRC-Backup

Die Suite `tests/backup.py` prüft die HTTP-Schnittstelle gegen PostgreSQL und Chromium. Die eigene HAOS-Abnahme mit produktiver Installation und externen Diensten bleibt offen.
