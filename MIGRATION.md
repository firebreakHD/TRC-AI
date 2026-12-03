# Migration

Vorgesehene Verfahren aus Phase A. Der Migrationsassistent und der reguläre Updatepfad der neuen Architektur sind noch offen. Für den veröffentlichten Bestand gelten die [Installations- und Upgrade-Anleitungen von v0.7.0](docs/UPGRADE.md).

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
