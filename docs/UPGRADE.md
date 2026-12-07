# Upgrade auf 0.8.0

1. Eine HAOS-Sicherung der laufenden App anlegen und die bestehende Repository-Adresse notieren.
2. Für ein direktes Store-Update dieselbe Repository-Adresse und denselben Branch-Kanal behalten. Ein anderer Repository-Eintrag ergibt eine andere App-ID.
3. Updates übernehmen das bisherige Datenverzeichnis. PostgreSQL, Qdrant, Dokumente und Schlüssel bleiben im bestehenden App-Speicher. Die Chat-Datenbank übernimmt Unterhaltungen, Anhänge, Quellen, Profile und Einstellungen. Die versionierte Migration behält „Nur internes Wissen“ für alte Wissenschats bei und setzt andere alte Spezialmodi auf „Alle“. Für eine Rückkehr auf einen Stand vor 0.3.2 das vorherige HAOS-Backup wiederherstellen.
4. TRC Intelligence über die Home-Assistant-Seitenleiste öffnen. Ab Supervisor 2026.11 gilt die bestehende Admin-Sitzung. Beim direkten Aufruf gilt weiterhin das vorhandene TRC-Token.
5. Im Chat nach einer bekannten Quelle suchen und den n8n-Importstatus kontrollieren. Zum Anlegen einer portablen Sicherung **Verwaltung → Backup & Wiederherstellung** öffnen.

Ist die alte App mitsamt Daten entfernt worden, kann eine passende Sicherung vor dem Löschen den alten Stand wiederherstellen. Ohne Sicherung neuen Admin- und Workflow-Token einrichten, Ollama verbinden und benötigte Dokumente erneut importieren. Bei neuem Workflow-Token den Bearer-Wert im vorhandenen n8n-Credential anpassen. Bereits erfolgreich übertragene n8n-Aufträge werden nicht automatisch erneut gesendet.

[Installation](INSTALLATION.md) · [Backup](BACKUP_RESTORE.md)

0.4.0 ergänzt zwei PostgreSQL-Indizes für Marktserien. Die Chat-Datenbank verwendet weiterhin dasselbe Schema. Neue Antworten können optionale Komponenten enthalten. Für ein Downgrade das Backup von vor dem Update wiederherstellen.

0.5.0 verwendet dieselben Datenbank- und Chat-Schemata wie 0.4.0. Der Assist-Agent wird separat in Home Assistant eingerichtet. [Installationsanleitung](HA_CONVERSATION.md)

0.6.0 verwendet das bestehende Chat- und PostgreSQL-Schema. Zuerst die App über den bestehenden Store-Kanal aktualisieren. Anschließend die Dateien der bestehenden Custom Integration ersetzen und Core neu starten. Die Sitzungseinstellungen, Profile, Tokens und Zuordnungen bleiben im vorhandenen HA-Konfigurationsspeicher. [Assist-Update](HA_CONVERSATION.md)

Obsidian LiveSync ist in 0.7.0 optional. Erst mit einem gespeicherten Profil verbindet sich TRC mit CouchDB. Bestehende Uploads, SMB-Quellen und die Chat-Datenbank bleiben erhalten. [Obsidian einrichten](OBSIDIAN_INTEGRATION.md)

## Portable Sicherungen

Der Menüpunkt **Verwaltung → Backup & Wiederherstellung** führt durch Export, Prüfung, selektiven Restore und die Übernahme zwischen Stable und DEV. [Backup und Wiederherstellung](BACKUP_RESTORE.md)
