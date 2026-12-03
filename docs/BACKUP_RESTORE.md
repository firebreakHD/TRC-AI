# Backup und Wiederherstellung

In **Verwaltung → Backup & Wiederherstellung** kann ein Administrator lokal gesicherte TRC-Daten exportieren, prüfen und selektiv wiederherstellen. Dieselbe Seite führt durch den Umzug von Stable nach DEV. Ein kaltes Supervisor-Backup bleibt zusätzlich der Weg für eine vollständige Wiederherstellung der passenden HAOS-App und ihrer Supervisor-Konfiguration.

## Sicherung erstellen

Wähle die Vorlage **Einstellungen**, **Benutzerdaten** oder **Vollständig** und passe die Datenbereiche an. Die Wissenssicherung umfasst PostgreSQL-Embeddings, Originaldokumente, lokale Obsidian-Spiegel und ihre Konfiguration. TRC baut Qdrant aus PostgreSQL wieder auf. Die Auswahl **Nur historische Marktdaten** ersetzt bei einer Wiederherstellung ausschließlich den Bereich `market-prices`. Die Vorlage **Vollständig** sichert auch den gesamten Workflow-Importbestand und die Idempotenzbelege.

Für Chats, Profile, Vaults und weitere vertrauliche Daten ist ein Backup-Passwort erforderlich. Mit **Zugangsdaten ausdrücklich einschließen** werden auch vorhandene Integrationszugänge und App-Tokens gesichert. Diese Auswahl erfordert ebenfalls ein Passwort. Der Download ist über einen einmalig verwendbaren Link autorisiert. Lege Sicherungen und das Passwort getrennt ab.

Dateien aus einer externen, lesend eingebundenen Freigabe und Zertifikate aus `/ssl` werden separat gesichert. Die Darstellungseinstellungen gehören jeweils zum angemeldeten Browser. Der manuelle Export kann sie einbeziehen. Ein serverseitiger Zeitplan hat keinen Browserzustand.

## Wiederherstellen und migrieren

1. Lade das Archiv hoch oder öffne eine lokale Sicherung und wähle **Backup prüfen**. Bei einem verschlüsselten Backup gib das zugehörige Passwort ein.
2. Prüfe Inhalt, Datensatzanzahlen und die Kompatibilität zum Ziel. Wähle die Datenbereiche. Vergib ein Passwort für das automatisch erstellte Sicherheitsbackup.
3. **Wiederherstellung vorbereiten** prüft die gewählten Nutzdaten gegen das Zielschema und sichert den aktuellen Zielstand. Die Vorschau zeigt die Bereiche, deren Inhalte ersetzt werden.
4. Bestätige den Restore. TRC pausiert eigene Schreiber, legt einen aktuellen Rückfallstand an und übernimmt die validierten Daten. Bei einer Unterbrechung prüft TRC das persistente Rückrolljournal vor dem Start der betroffenen Schreiber.
5. Prüfe die Meldung zu Qdrant, den Chatverlauf und Originale. Bei Auswahl der Supervisor-Optionen kannst du die YAML aus der geprüften Quelle herunterladen und gezielt in der Ziel-App anwenden. Die YAML kann bei einem gleichkanaligen Stable-Import ausdrücklich aufgenommene Zugangsdaten enthalten.

Für den Umzug von Stable nach DEV verwende getrennte App-Identitäten und Tokens. Die DEV-YAML enthält keine Quelltokens und aktiviert keinen gemeinsamen Watcher-Ordner. Importierte DEV-Integrationen außer Ollama, Vault-Automatik und Sicherungszeitpläne bleiben deaktiviert. Ausstehende Agentenaufträge werden als abgebrochen gekennzeichnet und bleiben nachvollziehbar. Die bestehende Quellinstallation und externe n8n- und Assist-Konfigurationen werden vom Import nicht verändert.

Ein Backup aus einer neueren Version desselben Kanals ist blockiert. Bei DEV nach Stable sind nur Bereiche mit kompatiblen Schemata auswählbar. DEV-Chats und DEV-Profile sind wegen neuer SQLite-Felder ausgeschlossen. Der Dialog nennt inkompatible Bereiche. Eine neue TRC-Version muss die eigene Zielmigration kennen, bevor eine Übernahme möglich ist.

## Automatische Sicherungen

Zeitpläne sind standardmäßig deaktiviert. Täglich, wöchentlich, monatlich oder ein Stundenintervall sind verfügbar. Die Aufbewahrung gilt für automatische Sicherungen und kann sowohl nach Alter als auch nach Anzahl begrenzt werden. Der lokale Archivordner liegt außerhalb der RAG-Quellen. Der optionale Speicherort kopiert automatische Sicherungen in den jeweils eigenen App-Konfigurationsordner unter `/config/trc-backups`. Stable und DEV haben getrennte App-Konfigurationsordner. Die lesende RAG-Freigabe bleibt unverändert.

Für geplante verschlüsselte Sicherungen speichert TRC das dafür eingegebene Backup-Passwort lokal in einer nur für das App-Konto lesbaren Datei. Eine Passwortänderung gilt für neue Archive. Das Passwort älterer Sicherungen bleibt für deren Restore erforderlich.

## Format 1

Das Format verwendet ein ZIP-Archiv oder dessen passwortverschlüsselte Hülle. Das Manifest enthält Kanal, TRC-Version, Erstellungszeit, Bereiche, PostgreSQL-Migrationsprüfsummen, SQLite-Schema, Datensatzanzahlen und SHA-256 je Nutzdatei. Bei einer verschlüsselten Sicherung liegt auch das Manifest in der Hülle. Diese beginnt mit `TRCBAK01`, 16 Byte zufälligem Scrypt-Salt und 4 Byte Nonce-Präfix. Scrypt verwendet N=65536, r=8, p=1 und einen 32-Byte-Schlüssel. AES-256-GCM authentifiziert Blöcke von bis zu 1 MiB und einen abschließenden Leerblock. Der Zähler ist 8 Byte lang. Header und unverschlüsselte Blocklänge sind Teil der authentifizierten Zusatzdaten.

PostgreSQL wird als CSV unter einer gemeinsamen Datenbanksicht exportiert. Chats stammen aus einem SQLite-Snapshot und werden als JSON-Zeilen gesichert. Das Restore verwendet nur die bekannte Tabellen- und Datei-Zuordnung. Es führt keine SQL-Dateien, Programme oder Startskripte aus dem Archiv aus. Der maximale Nutzdatenumfang beträgt 64 GiB und wird zusätzlich durch den freien Speicher begrenzt.
