# Obsidian LiveSync in TRC-AI 0.7.0

TRC holt mehrere Vaults selbstständig von einer bestehenden CouchDB. Ein Rechner oder Smartphone mit Obsidian muss nur für Änderungen synchronisieren. Sobald CouchDB eine Änderung empfangen hat, kann TRC sie unabhängig vom Gerät übernehmen. Uploads und SMB-Dokumente bleiben getrennte Quellen desselben PostgreSQL-/Qdrant-Index.

## Einrichtung

1. Im bestehenden HAOS-App-Store-Kanal auf TRC-AI 0.7.0 aktualisieren.
2. **Verwaltung → Netzwerk und Integrationen → Obsidian** öffnen.
3. In Self-hosted LiveSync eine **Setup-URI** exportieren. URI und die Passphrase für den Export im maskierten Formular eingeben. Die Setup-Passphrase entsperrt die Konfiguration. Die Vault-Passphrase entschlüsselt anschließend die Notizen.
4. Eine intern erreichbare CouchDB-Basisadresse angeben, falls die Adresse aus der URI für HAOS ungeeignet ist. Beispiel für eine LAN-Adresse ist `https://couchdb.intern:6984`. Die Datenbank als separaten Namen konfigurieren. `127.0.0.1` bezeichnet aus dem Add-on seine eigene Laufzeit.
5. **Verbindung testen und Vorschau** zeigt Datenbank und Verschlüsselungsstatus. Anschließend den Vault speichern. Den Vorgang für weitere Vaults wiederholen.

Manuell Vault-Name, CouchDB-Basisadresse, Datenbank und Benutzerinformationen eintragen. Bei verschlüsselten Vaults die tatsächliche Vault-Passphrase sowie dieselbe Einstellung für Pfadverschlüsselung, Metadatenverschlüsselung und dynamische Iterationen wie im Quellprofil verwenden. Für spezielle Synchronisationsparameter empfiehlt sich die Setup-URI. Beim Anlegen mit einer URI werden nur erlaubte Felder des CouchDB-Profils übernommen. TLS verwendet die System-CAs. Eine eigene CA ist als PEM-Datei aus `/ssl` ergänzbar. Nutze HTTPS für Verbindungen, die dein vertrauenswürdiges lokales Netz verlassen.

## Betrieb und Schutz

| Einstellung | Standard und Wirkung |
| --- | --- |
| Aktiv, automatisch, beim Start | Aktiv. Entsprechendes Kontrollkästchen deaktivieren, um lokale Aufträge oder zeitgesteuerte Prüfungen auszusetzen. |
| Prüfintervall | 60 Sekunden. Erlaubt sind 30 bis 86400 Sekunden. Bei unveränderter CouchDB-Sequenz wird der bestehende Export weiterverwendet. |
| Zeitlimit | 15 Sekunden je HTTP-Anfrage, 3 bis 60 möglich. Der gesamte CLI-Auftrag ist auf sieben Minuten beschränkt. |
| Markdown, Anhänge | Markdown aktiv. Anhänge optional für vorhandene TRC-Dateitypen. Versteckte Dateien, Konfigurationsdateien, Symlinks und LiveSync-Datenbanken werden ausgespart. |
| Ein-/Ausschlüsse | Relativ zum Vault, ein Muster je Zeile, zum Beispiel `Projekte/**` oder `Privat/**`. |
| Löschungen | Nur nach vollständig abgeschlossenem Export und stabiler entfernter Sequenz. Der Massenlöschschutz hält den vorherigen Stand bei auffälligem Verlust. |
| Wiederholung | Aktiv. Fehler verlängern den nächsten Versuch bis auf eine Stunde. |
| Ressourcen | Ein Export zur Zeit. Bis zu 4000 freigegebene Dateien und 2 GiB pro Export und 32 MiB pro Datei. Zusätzlich fällt temporärer Platz für einen LiveSync-Download an. TRC behält den letzten Spiegel zur Absicherung. |

Der Add-on-Build enthält das offizielle Linux-amd64-CLI-Bundle 1.0.40 aus dem nach Digest gepinnten LiveSync-Image sowie dessen Node.js-Laufzeit 22.23.4. Quellrevision `73a14d4e4b0b414a1acfe170d01500abb3dca2e9`, MIT. Die CLI nutzt die offizielle Entschlüsselung und den Exportbefehl. Node.js begrenzt die Dateizugriffe des CLI-Prozesses auf den Staging-Pfad und die für die Laufzeit benötigten Dateien. Der CLI-Worker verbindet sich nur mit dem eigenen Loopback-Adapter. Dieser leitet nur eng erlaubte CouchDB-Lesezugriffe weiter, darunter lesende POSTs für Replikation. Die für den offiziellen Ablauf nötigen lokalen Checkpoints und LiveSync-Metadaten bleiben im Adapter. Remote-Schreibzugriffe und Weiterleitungen werden blockiert. Der Produktionsbetrieb verwendet die vorhandene CouchDB ohne weiteren Container.

Bei einer neuen CouchDB-Sequenz setzt der offizielle Fetch einen vollständigen **lokalen** Export in einem Staging-Ordner auf. Erst der verifizierte, gefilterte Spiegel wird veröffentlicht. Die Indexierung arbeitet inkrementell über die vorhandenen Dateihashes. Der vorherige Index bleibt bei Verbindungsfehlern, falscher Passphrase oder einer Änderung mitten im Export verfügbar. Beim Ersetzen einer Datei gilt weiterhin die atomare Indexveröffentlichung des RAG-Workers.

In **Dokumente** nach Obsidian oder einem einzelnen Vault filtern. Nach der Indexierung sind die Notizen in **Alle** und **Nur internes Wissen** verfügbar. Die Quellenangabe nennt Vault, Pfad und, falls vorhanden, Überschrift. **Notizvorschau** zeigt den aktuellen lokal verifizierten Inhalt.

Entschlüsselte Dateien, Konfigurationen und der Suchindex liegen unter `/data`. Sichere die vollständige TRC-App und schütze die Sicherung entsprechend. Die lokalen Spiegel liegen außerhalb von `/share`. **Aus TRC entfernen** entfernt nach Bestätigung das lokale Profil, den Spiegel und den Suchindex dieses Vaults. **Lokalen Spiegel neu erstellen** führt einen neuen Export durch. Beide Aktionen lassen CouchDB unverändert.

## Diagnose

Die Verwaltung zeigt den Zeitpunkt der letzten erfolgreichen Prüfung, Dateien, Indexstatus, belegten Spiegelplatz und die letzten Ereignisse. **Dienste, Datenbanken und Modelle** zeigt den laufenden Vault, Warteschlange, kumulierte CPU-Zeit und Spitzen-RAM des Workers. Ein Dienstneustart erfolgt nach dem laufenden Auftrag. Bei einem Fehler in TLS, CouchDB-Zugang, E2EE oder Versionskompatibilität bleibt der erfolgreiche Vorgänger erhalten.

- Add-on-Logs in der HAOS-SSH-Shell anzeigen: `ha addons logs <trc-addon-slug>`
- Version und Containerstatus in der HAOS-SSH-Shell anzeigen: `ha addons info <trc-addon-slug>`
- In einer Shell innerhalb des Add-ons die gepinnte CLI prüfen: `node /opt/livesync/dist/index.cjs --help`

[Upstream-CLI](https://github.com/vrtmrz/obsidian-livesync/tree/73a14d4e4b0b414a1acfe170d01500abb3dca2e9/src/apps/cli) · [Testbericht](TEST_REPORT.md)

## Workspace-Vertrag

Die Betreiberbeschreibung `TRC-INTEGRATION.md` vom 3. Dezember 2026 definiert einen Markdown-Vault. Sie beschreibt für den Vault direkten Dateizugriff und keinen TRC-Endpunkt, Obsidian-CLI-Dienst oder MCP-Server. Das vorhandene TRC-LiveSync gehört zur Anwendungsebene und wird für diesen konkreten Workspace separat konfiguriert. Lokale Windows-Pfade werden nicht im Adapter vorausgesetzt. Die bestehende read-only LiveSync-Projektion ist die Ausgangsbasis. Der produktive Vault und seine Schreibrechte wurden in dieser Entwicklung nicht geprüft.

| Logischer Bereich | Vorgesehene technische Prüfung |
| --- | --- |
| `Privat/**` | Nur ausdrücklich erlaubte Lesevorgänge. Dauerhafte Indexierung separat freigeben. Änderungen, Umbenennen, Verschieben und Löschen unterbinden. |
| `Gemeinsam/**` | Erlaubte Notizen anlegen und gezielt ergänzen. Bestehende menschliche Inhalte schützen. Löschungen brauchen Freigabe. |
| `Gemeinsam/Vorlagen/**` | Lesen erlaubt. Änderungen nur nach Freigabe, Löschungen gesperrt. `.base`-Ansichten niemals still mitändern. |
| `KI/**` | Arbeitsdateien innerhalb des erlaubten Teilpfads erstellen oder bearbeiten. Relevante Dateien nur nach Freigabe löschen. |
| `.obsidian/**` | An allen Zugangspfaden für Lesen, Schreiben, Index, Tools und Diagnose sperren. |
| `.claude/**` | Lokale Regeln, im Vertrag lesend. Vom Replikations- und Indexadapter ausnehmen. |
| Altdaten vor dem Stichtag | Dauerhaft als Privat behandeln. Eine geprüfte Bestandszuordnung verwenden. Bis dahin unklassifizierte Bestandsdateien lesend belassen. Synchronisierte Änderungszeitstempel sind kein Nachweis der Herkunft. |

Die Bereiche sind konfigurierbar. Ein Workspace-Profil für die bestehende read-only Wissensprojektion braucht eine explizite Include-Liste und nachweisbar wirksame Ausschlüsse. Ein zuvor breit indexierter Vault braucht vor dem Wechsel einen Abgleich von PostgreSQL, Qdrant und lokalen Snapshots. Ein neuer sicherer Filter allein entfernt keine bereits bestehenden Belege.

### Tagesübersicht und Workflow-Inhalte

Die Tagesnotiz liegt unter `Gemeinsam/Heute/YYYY-MM-DD.md` und wird aus `Gemeinsam/Vorlagen/Tagesnotiz.md` abgeleitet. Sie enthält in dieser Reihenfolge `Fokus`, `Aufgaben`, `Termine`, `E-Mail`, `Projekte und Entscheidungen`, `Notizen` und `Aktivität` als H2. Ein autorisierter Kalender- oder Mailadapter verändert nur den eigenen Abschnitt und bewahrt Frontmatter sowie menschliche Abschnitte. Aktivität wird in der zugehörigen Sektion angehängt. Fehlen Daten, bleibt die entsprechende Quelle als nicht verfügbar gekennzeichnet. Die bestehenden YAML-Schlüssel und abschließenden Statuswerte behalten ihre Bedeutung. Fehlende Werte bleiben leer, fehlgeschlagene Messungen heißen `unbekannt`, und neue Kennzahlen benötigen Freigabe.

Die maßgebliche Skill-Definition liegt je Workflow unter `KI/Workflows/<name>/SKILL.md`. `KI/Skills/` ist der Index, die Definitionen werden verlinkt. `FINDINGS.md` bleibt bis zu einem tatsächlichen Durchlauf leer. Collector-Skripte sind ohne Registrierung und Freigabe inaktiv. `KI/Gedaechtnis/LERNEN.md` führt bestätigte Inhalte, Vermutungen und offene Fragen getrennt. Monatsprotokolle unter `KI/Protokolle/YYYY-MM.md` verwenden Referenzen und Dateinamen und vermeiden private Inhalte und Zugangsdaten.

Vor einer späteren Schreiboperation muss der Adapter den aktuellen Revisionsstand prüfen. Bei Abweichung die Änderung blockieren, die Konfliktfassung erhalten und den Betreiber informieren. Schreiboperationen brauchen Pfadgrenzen, Formatprüfung, Freigaben, begrenzte Patch-Größe und Audit. Dieser Vertrag schaltet keine Synchronisation, Collector-Ausführung, externen Schreibaktionen oder Zeitpläne frei.
