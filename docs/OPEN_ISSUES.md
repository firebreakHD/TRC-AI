# Offene Punkte

1. HAOS-Abnahme mit Ingress, optionalem freien Host-Port, bestehendem Ollama, Produktivlast und Supervisor-Rücksicherung.
2. Nextcloud/WebDAV-Synchronisation und lokal exportierte Obsidian-Vaults mit freigegebenen Datenquellen erproben. Der lokale Ordner und die Upload-API stehen als Eingänge bereit.
3. Relevanz, Größenlimits und Modellwechsel mit einem größeren Datensatz prüfen. Den optionalen CPU-/ONNX-Cross-Encoder mit realen Anfragen vergleichen.
4. Reale Antwortgenerierung mit dem vorhandenen lokalen Modell und dessen Inferenzbudget prüfen. Assistenzsitzungen, Sprachkanäle und Telefonie folgen anschließend. Beeper ist die letzte Integrationsphase.

TRC Intelligence verwendet einen lokalen Operator und berechtigungsgestufte Tokens. Getrennte Benutzerkonten und Langzeitgedächtnis sind spätere Arbeit. Hermes-Outbound und n8n-Webhooks sind separat freigegebene Routen. Ein vollständiger App-Stopp betrifft die TRC-Oberfläche. Unabhängige Home-Assistant- und Ollama-Oberflächen bleiben weiterhin verfügbar.

## Portables TRC-Backup

Ausstehend bleiben die Vor-Ort-Abnahme am Zielgerät mit großen Archiven, die Dauerprüfung neuer automatischer Sicherungen und zusätzliche Zielkonfigurationen von Supervisor und freigegebenen Speichern.

Die portable Wiederherstellung erhält lokale Lösch-Tombstones und übernimmt die im Archiv enthaltenen Belege. Ein vollständiges Zurücksetzen sämtlicher App-Daten auf einen alten HAOS-/Datenträger-Snapshot kann dagegen auch alle neueren Löschbelege entfernen. Ohne einen davon unabhängigen Löschbeleg kann TRC diese spätere Löschung nicht rekonstruieren. Dafür fehlt noch ein gesondert abgesichertes Journal samt HAOS-Restore-Abnahme. Alte extern exportierte Archive werden durch eine Löschaktion nicht nachträglich umgeschrieben. Eine vollständige Absicherung gegen diese Restore-Wege wird nicht behauptet.

## Abnahme auf der Betreiberinstallation

- Home Assistant in DEV mit den tatsächlichen Assist-Freigaben und Endpunkten prüfen. Der Einrichtungsassistent testet das Dienstprofil, während die Ursache der früher gemeldeten Verbindungsstörung am Betreibergerät noch offen ist.
- Bei Goldkursen und Jahresverläufen den tatsächlichen Importbestand prüfen. Die belegte Tool-Ausgabe fängt fehlende Modell-Quellenmarken im strukturierten Marktpfad ab. Die Testdaten belegen keinen vollständigen Kursverlauf der Betreiberinstallation.
