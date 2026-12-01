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
