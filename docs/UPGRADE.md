# Upgrade auf 0.3.2

1. Eine HAOS-Sicherung der laufenden App anlegen und die bestehende Repository-Adresse notieren.
2. Für ein direktes Store-Update dieselbe Repository-Adresse und denselben Branch-Kanal behalten. Ein anderer Repository-Eintrag ergibt eine andere App-ID.
3. Updates übernehmen das bisherige Datenverzeichnis. PostgreSQL, Qdrant, Dokumente und Schlüssel bleiben im bestehenden App-Speicher. Die Chat-Datenbank übernimmt Unterhaltungen, Anhänge, Quellen, Profile und Einstellungen. Die versionierte Migration behält „Nur internes Wissen“ für alte Wissenschats bei und setzt andere alte Spezialmodi auf „Alle“. Für eine Rückkehr auf einen Stand vor 0.3.2 das vorherige HAOS-Backup wiederherstellen.
4. Mit dem vorhandenen Admin-Token anmelden. Bei Bedarf in der HAOS-Konfiguration ein separates Chat-Token setzen und die App neu starten.
5. Im Chat nach einer bekannten Quelle suchen, den Wissensmodus wechseln und den bestehenden n8n-Importstatus kontrollieren.

Ist die alte App mitsamt Daten entfernt worden, kann eine passende Sicherung vor dem Löschen den alten Stand wiederherstellen. Ohne Sicherung neuen Admin- und Workflow-Token einrichten, Ollama verbinden und benötigte Dokumente erneut importieren. Bei neuem Workflow-Token den Bearer-Wert im vorhandenen n8n-Credential anpassen. Bereits erfolgreich übertragene n8n-Aufträge werden nicht automatisch erneut gesendet.

[Installation](INSTALLATION.md) · [Backup](BACKUP_RESTORE.md)
