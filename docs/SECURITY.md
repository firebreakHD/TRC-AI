# Sicherheit

## TAU Remote und DEV 0.5.20

TAU Remote 0.1.15 nutzt eine fest begrenzte Proxy-Routenliste und hält den TRC-Admin-Token serverseitig. Der separate Supervisor-Token wird ausschließlich für den festen lesenden Endpunkt `/supervisor/info` zur App-Erkennung verwendet. Die Supervisor-Rolle ist `default`; die Remote erhält weder eine Manager-/Adminrolle noch einen Docker-Socket. Konfigurationsfehler, fehlende Autorisierung, TLS-Probleme und tatsächliche Verbindungsfehler werden getrennt gemeldet. Die normalen KI-Werkzeuge erhalten über diese Erweiterung keinen Remote-Administrationszugang.

Reward-Löschung und content-freier Auditbeleg werden gemeinsam in einer PostgreSQL-Transaktion geschrieben. Die API adressiert ausschließlich `tau_reward_memory`; normale persönliche Erinnerungen bleiben getrennt. Wiederholte Requests mit derselben Request-ID löschen keinen weiteren Eintrag. Portable Restores vereinigen lokale und archivierte Löschbelege. Der vollständige Rücksprung sämtlicher App-Daten auf einen alten HAOS-/Datenträger-Snapshot ist noch nicht abgesichert: [Restore-Grenze](OPEN_ISSUES.md).

Der permanente TAU-Ereignisstream liest unter kurzen Wartungssperren. Während Backup/Restore bleiben seine Datenbanklesevorgänge ausgesetzt; aus einem importierten Archiv wird keine alte Haltegeste fortgesetzt. Die tatsächlichen Prüfungen und die noch fehlende HAOS-Live-Abnahme stehen im [Testbericht](TEST_REPORT.md). Eine vollständige Sicherheitsabnahme der autonomen Zielplattform ist damit nicht erfolgt.

## Bestehendes Fundament

Das API-Paket läuft als eigener, unprivilegierter Benutzer. PostgreSQL lauscht nur am lokalen Unix-Socket und akzeptiert die zugeordnete lokale Rolle über Peer-Authentifizierung. Qdrant läuft unter einer eigenen Systemkennung, bindet nur an IPv4-Loopback und deaktiviert gRPC, Clusterbetrieb und Telemetrie. Der Supervisor besitzt die für den lokalen Benutzerwechsel nötigen Rechte. Privilegierte Add-on-Optionen, Host-Netzwerk und Zugriff auf den Docker-Socket sind nicht erforderlich.

Jede geschützte API prüft ein Rollen-Token. Das Workflow-Token kann Workflow-Daten einliefern und Status lesen. Das Administrations-Token verwaltet Einstellungen und liest Status. HAOS speichert die Token als Add-on-Optionen. Zur Laufzeit liegt die Kopie nur in einer Datei mit Lesezugriff für die Anwendung. Die Oberfläche hält das eingegebene Token im Arbeitsspeicher der Seite.

Begrenzte JSON-Requests, parametrisierte SQL-Abfragen, eine Content Security Policy und die Verwendung von Textknoten für UI-Werte reduzieren die Angriffsfläche. Reine Status- und Fehlercodes werden ohne ungeprüfte Payloads an Clients ausgegeben. Workflow-Inhalte werden als Daten gespeichert. Automatische Kommunikation und die Ausführung externer Aktionen sind in dieser Version nicht implementiert.

Den Direktport ausschließlich in einem isolierten Dienstnetz oder hinter HTTPS bereitstellen. Sicherungen enthalten private Daten und möglicherweise Token. Speicher und Zugriff entsprechend absichern.
