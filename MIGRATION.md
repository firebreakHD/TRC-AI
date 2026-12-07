# Migration

Vorgesehene Verfahren aus Phase A mit Bestandsabgleich für den gemeinsamen Backup- und Migrationsassistenten. Für bestehende Stable-Installationen gilt die [Upgrade-Anleitung für v0.8.0](https://github.com/firebreakHD/TRC-AI/blob/v0.8.0/docs/UPGRADE.md).

## Geprüfte Ausgangsbasis vor Einführung des portablen Backups

| Bereich | Stable im bestehenden Store | DEV im bestehenden Store |
| --- | --- | --- |
| Auslieferung | `v0.7.0`, Revision `875d028`, aus `codex/backend-integration` | `next-v0.2.1`, Revision `c572952`, aus `dev` |
| Laufende Entwicklung | `main` steht auf `v0.1.0`, 45 Commits vor dem veröffentlichten Stand fehlen dort | `dev` enthält auf `da6cfcf` zusätzlich die Veröffentlichungsdokumentation |
| PostgreSQL | Major 18, Migrationen 001–003 | Major 18, Migrationen 001–005. Hinzu kommen Gedächtnis, Beobachtungen, Hintergrundaufträge, Mail-Entwürfe und persönliche Inbox-Markierungen |
| SQLite | `PRAGMA user_version=2`, einschließlich Legacy-Profil `general` | `PRAGMA user_version=4`, Herkunft der Legacy-Chats und alte Profilkonfiguration bleiben gespeichert |
| Identität und Backup | Slug `trc_ai`, Supervisor-Kaltbackup des eigenen `/data` | Slug `trc_ai_next`, Supervisor-Kaltbackup des eigenen `/data` |
| Mounts | `/share` und `/ssl` lesbar | `/share` und `/ssl` lesbar |

Der Katalogcommit `e3971a4` ändert ausschließlich DEV-Metadaten. Die Stable-Dateien im Katalog entsprechen dem Release-Tag. Der bestehende Smoke-Test stellt ein gestopptes Datenverzeichnis in einem neuen Volume wieder her. Ein portabler Backup-Export, selektiver Import, Zeitplan und administrativer Migrationsdialog sind neue Funktionen. [Stable-Release](https://github.com/firebreakHD/TRC-AI/releases/tag/v0.7.0) · [DEV-Release](https://github.com/firebreakHD/TRC-AI/releases/tag/next-v0.2.1)

## Gemeinsames Backup und Migrationsassistent

Der gemeinsame Assistent verwendet das portable Format 1. Die Bedienung und die unterstützten Wege stehen in der [Backup- und Restore-Anleitung](docs/BACKUP_RESTORE.md).

1. **Datenbereiche und Format.** Beide Kanäle verwenden dasselbe versionierte Manifest und deklarative Nutzdaten. Der Katalog ordnet Tabellen, Konfigurationsfelder und Dateiwurzeln versionierten Datenbereichen zu. Dokumente, Indexdaten und ihre Metadaten bilden eine Abhängigkeitsgruppe. Bei Workflow-Importen gehören Idempotenzbelege und die zugehörigen Datensätze zusammen. Der Assistent zeigt automatisch ergänzte Bereiche im Export- und Importplan an. Ein unbekannter persistenter Bereich führt zu einem sichtbaren Abgleichbedarf.
2. **Konsistenz.** Eine TRC-interne Wartungsphase wartet laufende Schreibvorgänge ab und pausiert die betroffenen Schreiber. PostgreSQL-Daten werden unter einer gemeinsamen Transaktionssicht gelesen. SQLite wird über seine Snapshot-Schnittstelle gelesen. Originale, LiveSync-Spiegel und zugehörige Metadaten kommen aus demselben Wartungsfenster. Qdrant kann aus den persistierten Embeddings und Quellen in PostgreSQL wiederaufgebaut werden. Externe Dienste laufen weiter.
3. **Prüfung und Übernahme.** Der Assistent validiert Archivstruktur, Prüfsummen, Tabellen- und Datei-Zuordnungen, Versionen, Konflikte und freien Speicher. Er erstellt ein Sicherheitsbackup vor der abschließenden Bestätigung. Die Bestätigung gilt für die geprüfte Datei, die gewählten Bereiche und den gesicherten Zielstand. Wenn sich der Zielstand inzwischen geändert hat, erstellt der Assistent eine neue Vorschau. Die Übernahme bereitet Änderungen in einem getrennten Bereich vor. Ein persistentes Journal hält die Aktivierungs- und Rückrollschritte fest und wird vor dem Start der betroffenen Schreiber ausgewertet. Das Archiv liefert ausschließlich Daten. Die Zielinstallation erstellt ihr Schema aus den eigenen vertrauenswürdigen Migrationen.
4. **Kanalwechsel.** Stable nach DEV verwendet die vorhandenen SQLite- und PostgreSQL-Migrationen und zeigt Zuordnungen für Legacy-Profile und Eigentümer an. Die getrennten DEV-Tokens werden beibehalten. Importierte Anbindungen, produktive Watcher und ausstehende Aktionen bleiben bis zur gezielten Freigabe gesperrt. Externe Pipelines und n8n-Workflows bleiben außerhalb des Imports. DEV nach Stable prüft die gewählten Bereiche einzeln und blockiert inkompatible Schemata mit Angabe der betroffenen Daten.
5. **Supervisor und GUI.** Die App liest die beim Start bereitgestellten Supervisor-Optionen und exportiert eine für die Ziel-App geprüfte YAML-Datei. Weitere Supervisor-Einstellungen und HA-Core-Einträge liegen außerhalb dieser Leseberechtigung. Sie werden als manuelle Schritte ausgewiesen. Theme und Seitenleistenstatus liegen gegenwärtig im Browser und werden für das Backup des angemeldeten Browsers ausdrücklich erfasst. Eine getrennte Freigabe für ein externes Speicherziel darf die bestehenden lesenden Quellen nicht beschreibbar machen.
6. **Betrieb.** Private Arbeitsverzeichnisse enthalten die Nutzdaten nur für die Dauer des Vorgangs. Verschlüsselte Archive bleiben per Passwort zwischen Installationen portabel. Automatische Sicherungen sind zunächst deaktiviert. Der lokale Zeitplan hat einen gemeinsamen persistenten Vorgangsstatus und dieselbe Sperre wie manuelle Sicherungen und Restores. Lokale Archive liegen außerhalb aller RAG-Quellen und werden bei der Konzeption der Supervisor-Backup-Ausschlüsse berücksichtigt.

Für eine Installation auf dem heutigen Stable 0.7.0 steht zunächst das Supervisor-Kaltbackup zur Verfügung. Der erste portable Export erfolgt nach dem separat freigegebenen Stable-Update. Ein vorhandenes vertrauenswürdiges Supervisor-Backup kann vorab in einer getrennten Testinstallation wiederhergestellt werden. Danach kann diese Kopie den portablen Export erzeugen. Dadurch kann die produktive Quelle während der Übernahme weiterlaufen.

Stable `0.8.0` und DEV `0.3.0` sind im gemeinsamen Store verfügbar. Der Stable-Feature-Branch beginnt bei `v0.7.0`. Der Stable-PR gegen den bestehenden Store-Branch ist die Freigabe für die Backup-Erweiterung. Ein PR gegen das heutige `main` würde zusätzlich 45 bereits veröffentlichte Commits aus dem Store-Kanal enthalten.

| Legacy-Quelle | Ziel und Abgleich |
| --- | --- |
| `/data/options.json` und Supervisor-Optionen | Netzwerk, Zertifikatverweis, RAG-Grenzen, Modelle, Admin-, Workflow- und Chat-Zugang. Dev erzeugt eigene Zugangsdaten. Das stabile Upgrade behält bestehende kompatible Werte |
| `/data/config/control-center.json` | Bestehende validierte GUI-Einstellungen mit Abgleich von Namen, Typ und Wert |
| `/data/config/integrations.json` | Lokale Integrationsprofile, Adressen, TLS-Einstellungen und Geheimnisse. In Dev bleiben produktive Wirkungen gesperrt |
| `/data/config/intelligence.sqlite3`, Konfiguration und Anhänge | Konsistenter SQLite-Export. Chats, Nachrichten, Reihenfolge, Archivstatus, Anhänge, JARVIS/FRIDAY-Konfiguration, Türen- und Haus-Policies soweit vorhanden. Legacy-`general` explizit zuordnen. Chats ohne belegbaren Eigentümer bleiben bis zur administrativen Zuordnung geschützt |
| PostgreSQL `schema_migrations`, `workflow_records`, `workflow_requests` und RAG-Tabellen | Konsistenter Export bzw. versionierte In-place-Migration. Marktzeitenreihen und Idempotenzbelege erhalten. Profile, Kontext, Gedächtnis und generische Jobs bekommen eigene Tabellen, kompatible Altdaten werden ausdrücklich zugeordnet |
| `/data/documents` und lesendes SMB | Originale, Hashes, Quellen, private Anhänge und bekannte Ordner abgleichen. Reine Spiegel nicht als Eingangsordner deuten. Next-Eingangsordner bleibt beim Import deaktiviert |
| `/data/qdrant` | Projektionsversion und Embedding-Metadaten prüfen. Nutzen, falls kompatibel, sonst aus PostgreSQL und den verifizierten Originalen neu aufbauen |
| `/data/obsidian` und LiveSync-Profile | Vault-Zuordnung, Einstellungen, private Zugangsdaten, Spiegel und letzten erfolgreichen Index lokal erhalten. Verifizierten Zustand nach Übernahme prüfen |
| HA-Core Config Entries, Assist-Pipelines und App-Link | Stabile Domain, bestehende Pipeline und App-Adresse behalten. Next separater Config Entry und Test-Pipeline. HA-Geheimnisse bleiben in HA |
| n8n API, Workflows und Data Tables | Workflow-URLs, IDs, Bearer, lokale Änderungen, Warteschlange und letzter belegter Import bleiben erhalten. Dev nutzt gezielte synthetische Testaufrufe und getrennte Zugangsdaten |

Vor Implementierung die Feldzuordnung pro tatsächlich installierter Quellversion aus den jeweiligen Schemata vervollständigen. Unbekannte oder nicht übertragbare Werte im Dry-Run-Bericht aufführen. Geheimnisse erscheinen weder im Bericht noch in GitHub.

## A · Kopie nach Next

1. Installationsquelle, App-ID, Versionsstände, Schema, Platz und Ziel-IDs prüfen. Kaltes TRC-Backup oder konsistenten Export anlegen. Externe Dokumentquellen separat erfassen.
2. Next getrennt installieren. Import lokal im Dry Run ausführen. Profil-, Benutzer- und Quellenzuordnung bestätigen.
3. In das neue `/data` importieren. Datum, Hashes und Datensatzanzahl vergleichen. Originaldownload, Suche, Chat, Profile, Besitzergrenzen und Fehlerverhalten testen.
4. Links zu Diensten gezielt freigeben. Vorhandene produktive Eingangsordner, Assist-Pipelines und n8n-Webhook-Ziele weiter ausschließlich der stabilen Instanz zuordnen.
5. Bei Rücknahme Next stoppen und dessen eigene Sicherung zurückspielen. Die Altinstanz bleibt verfügbar.

## B · Stabiles Upgrade

1. Gleiche HAOS-Store-URL und App-ID verifizieren. Keine Umstellung eines laufenden Installationskanals allein durch Umbenennung. Supervisor-Version und `trc_conversation`-Config Entries erfassen.
2. Kaltes Backup und Restore-Versuch auf separater Instanz. Vor dem Update einen Dry Run mit repräsentativen Exporten, Speicherplatz und Konfigurationsvergleich durchführen.
3. Freigegebenes Upgrade mit höherer Versionsnummer unter derselben App-ID einspielen. Migration abschließen und Daten, Dokumente, Profile, n8n-Importreplay und Assist prüfen. Ein gesicherter Projektionsaufbau kann Suchfunktionen vorübergehend einschränken.
4. Bei Fehlschlag neue Schreiber stoppen, Altversion und passendes Vor-Upgrade-Backup gemeinsam wiederherstellen und Clients prüfen. Seit dem Upgrade entstandene Daten vor einer Rücksicherung separat sichern und abgleichen.

## Feldinventar der Basis v0.7.0

| Tatsächliche Felder | Zielvertrag und Abgleich |
| --- | --- |
| `admin_token`, `workflow_token`, `chat_token` | Rollen und disjunkte Tokens validieren. Stabile Werte im lokalen Upgrade erhalten. Next erzeugt eigene Werte |
| `network_public_url`, `network_internal_url`, `network_proxy_mode`, `network_trusted_proxies`, `network_tls_mode`, `network_ca_file`, `network_timeout_seconds` | Gleichnamige Betriebsoptionen abgleichen. In Next Adressen für die eigene App ersetzen und fehlende CA-Dateien kennzeichnen |
| `rag_pg_buffers_mib`, `rag_embed_model`, `rag_dimensions`, `rag_embed_batch`, `rag_chat_provider`, `rag_chat_model`, `rag_context`, `rag_answer_tokens` | Ressourcen- und Modellparameter übernehmen. Modellrollen aus der vorhandenen Antwort- und Embedding-Konfiguration initialisieren, Fähigkeitstest je Zielmodell dokumentieren |
| `rag_ocr_language`, `rag_docling`, `rag_rerank_candidates`, `rag_poll_seconds`, `rag_upload_mib`, `rag_upload_quota_mib` | Kompatible Wissensoptionen typ- und wertgleich übernehmen |
| `rag_shared_dir` | Bestehende lesende Quellenreferenz übernehmen. Aufnahme als schreibfähigen Eingang ausdrücklich konfigurieren |
| GUI `schema_version`, `refresh_seconds` | Schema jeweils validieren und Aktualisierungsintervall erhalten |
| Dienstprofil `enabled`, `internal_url`, `public_url`, `auth_mode`, `credential_reference`, `timeout_seconds`, `tls_verification` | Alle Profilfelder erhalten. Referenzierte Credentials separat lokal übertragen, Zielwirkungen in Dev sperren |
| Profil `name`, `description`, `instruction`, `model`, `language`, `voice`, `tools`, `preferred` | JARVIS/FRIDAY-Parameter und Herkunft bewahren. Toolrechte normalisieren und reporten, `preferred` auf unterstützte Betriebsarten abbilden. Legacy-`general`-Konfiguration separat im Migrationsbericht erfassen |
| Policy `profiles`, `entities`, `actions`, `protected_home_entities`, `automation_path` | HA bleibt Autorität für Entitäten. Alte Aliase und Entitätenliste als Abgleichhinweis, keine zweite autoritative Liste. Schutz- und Aktionsgrenzen in serverseitige Policy übertragen. Automation nur gegen bestätigtes Ziel aktivieren |
| Policy `turns`, `timeout`, `streaming`, `speech_optimization`, `fast_path`, `speech_length`, `ollama_keep_alive`, `diagnostics` | Verlaufslimit, Zeitbudget, Streaming, Sprache, Fast Path, Modelllebensdauer und Diagnose erhalten. Äquivalenztests bei veränderter Semantik |
| Obsidian `label`, `url`, `database`, `username`, `password`, `ca`, `timeout` | Dieselben LiveSync-Profile und lokale Verschlüsselungs-/Zugangsmechanismen verwenden. Im Dry Run keine Verbindungsdaten ausgeben |
| Obsidian `encrypt`, `passphrase`, `usePathObfuscation`, `useDynamicIterationCount`, `encryptInternalMetadata`, `handleFilenameCaseSensitive`, `doNotUseFixedRevisionForChunks`, `usePluginSyncV2`, `E2EEAlgorithm`, `idDerivationVersion`, `idDerivationKey`, `pathNormalizationVersion`, `enableCompression`, `useEden`, `hashAlg`, `chunkSplitterVersion`, `minimumChunkSize`, `customChunkSize`, `enableChunkSplitterV2`, `readChunksOnline` | Felder unverändert in das bestehende LiveSync-Schema übertragen und in einer synthetischen E2EE-Fixture prüfen |
| Obsidian `enabled`, `automatic`, `on_start`, `interval`, `markdown`, `attachments`, `deletions`, `retry`, `include`, `exclude` | Kompatible Filter- und Zeitparameter erhalten. `deletions` wirkt ausschließlich auf Next-Spiegel und Index nach verifiziertem Export |

Phase B migriert die vorhandene SQLite-Tabelle in einer Transaktion auf Schema 3. Chats des früheren Profils `general` erhalten zunächst JARVIS und bewahren `original_profile=general`, ihre Nachrichten und Anhänge. Die vorherige Profilkonfiguration bleibt in `legacy_general_profile` erhalten. Der HA Config Entry bleibt bestehen und erhält nach Migration auf Version 2 die entsprechende Profil-ID. Eine interaktive Zuordnung und der vollständige Dev-Kopie-/Upgrade-Assistent bleiben Phase D.


SQLite-Schema 4 setzt frühere Hermes-Chatmodi und Profilpräferenzen auf `auto` und entfernt die Hermes-Toolfreigabe. Nachrichten und vorhandene Historie bleiben bestehen. Der alte Dienstkonfigurationseintrag wird aus der aktiven Administration und den Dienstprobes ausgeschlossen. Dieser Quellcode ändert weder bestehende n8n-Instanzen noch fremde HAOS-Apps.
