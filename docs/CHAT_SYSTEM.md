# TRC Intelligence

TRC Intelligence öffnet nach Anmeldung den Chat. Die Seitenleiste enthält frühere Unterhaltungen, Dokumente und die einklappbare Administration. Auf kleineren Bildschirmen öffnet sich die Leiste über das Menü. Hell, Dunkel und Systemdarstellung sind im Profilbereich wählbar. Der Browser merkt sich die Darstellung und die Navigation.

Nachrichten und Chateinstellungen liegen in einer lokalen SQLite-Datei mit WAL unter /data/config. Die Datei wächst unabhängig von PostgreSQL und Qdrant. Der Zugang gilt für einen lokalen Operator je Installation. Admin- und Chat-Token sind getrennte Berechtigungen desselben Operators. Das Admin-Token verwaltet Dienste und Profile. Das Chat-Token kann Unterhaltungen und freigegebene Werkzeuge verwenden. Den Workflow-Token verwendet allein die Integrations-API.

Chats lassen sich erstellen, durchsuchen, umbenennen, archivieren und löschen. Admin-Funktionen sind zusätzlich serverseitig geschützt. Assistent und Wissensmodus stehen nebeneinander in der Eingabeleiste und werden pro Chat gespeichert. Neue Chats starten mit **Alle**. **Nur internes Wissen** verwendet ausschließlich den Wissensindex und zeigt geprüfte Zitate mit Fundstellen. Für Modellanfragen wird eine begrenzte Zahl vorheriger Nachrichten verwendet. Laufende Modellanfragen können abgebrochen werden. Ein Neustart markiert nicht abgeschlossene Anfragen als unterbrochen. Schreibaktionen können nach einer unklaren Ausführung nicht automatisch wiederholt werden.

In **Alle** können Dateien vor dem Absenden über die Büroklammer oder per Drag-and-drop ausgewählt werden. Nach dem Senden zeigt die Oberfläche Upload und Verarbeitung. Ein privater Anhang speichert extrahierte Ausschnitte nur im aktuellen Chat. Beim Löschen des Chats werden diese Ausschnitte mitgelöscht. Rohdateien des privaten Uploads werden nach der Extraktion verworfen. Ungebundene Anhänge werden automatisch nach einem Tag beim nächsten Upload bereinigt. Bis zu vier Anhänge je Nachricht und 30 je Chat sind möglich. Größe und OCR richten sich nach den vorhandenen Grenzen.

Ein dauerhaft gespeicherter Anhang erfordert das Admin-Token und eine bewusste Auswahl. Er nutzt den vorhandenen Dokument-Worker mit Prüfsumme, Quelldatei und globalem Index. Entfernen eines Chats verändert die globale Dokumentbibliothek nicht. Eine Nachfrage zu einem dauerhaften Anhang kann erst nach seiner Indexierung Belege daraus abrufen.

Ollama sendet Text über seine Streaming-API. Die Oberfläche liest Zwischenstände während der Generierung. Wissensantworten und ihre tatsächlich verwendeten Quellen erscheinen nach der Prüfung zusammen.

[Routing](ROUTING.md) · [Strukturierte Antworten](RICH_RESPONSES.md) · [Administration](ADMINISTRATION.md)

### Ereignisstrom für neue Nachrichten

Nach `POST /api/v1/intelligence/chats/{chat}/messages` liefert `GET /api/v1/intelligence/chats/{chat}/messages/{message}/events` mit demselben Zugriff einen SSE-Stream. `update` enthält den jeweils vollständigen Zwischenstand in `text` und bei Assist bereits freigegebene Sprechdaten in `speech`. `done` liefert den gespeicherten Antwortzustand, den finalen Text in `body` und gegebenenfalls die bereinigte Sprachantwort. Der Chat lädt die dazugehörigen Quellen und Rich Responses über den bestehenden Chat-Endpunkt. Standbilder erleichtern eine Wiederverbindung ohne doppelten Text. Mit `POST …/cancel` wird die laufende Aufgabe abgebrochen und der vorhandene Text als Teilantwort gespeichert.

Der Zugriff erfolgt im Browser über Ingress oder den TRC-Token. Home Assistant sendet den chatbeschränkten Bearer-Token, `channel: "voice"`, das konfigurierte Profil und den Wissensmodus. Hat sich das Profil oder der Modus eines zugeordneten Webchats geändert, legt Assist einen neuen Chat für seine ursprüngliche Zuordnung an. Der alte Chat bleibt im Verlauf erhalten.
