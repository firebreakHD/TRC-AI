# TRC Intelligence

TRC Intelligence öffnet nach Anmeldung den Chat. Die Seitenleiste enthält frühere Unterhaltungen, Dokumente und die einklappbare Administration. Auf kleineren Bildschirmen öffnet sich die Leiste über das Menü. Hell, Dunkel und Systemdarstellung sind im Profilbereich wählbar. Der Browser merkt sich die Darstellung und die Navigation.

Nachrichten und Einstellungen bleiben in SQLite mit WAL unter `/data/config`. Neue Chats sind an den authentifizierten Home-Assistant-Benutzer oder die jeweilige Bearer-Rolle gebunden. Ein gemeinsames Chat-Token ist ein gemeinsames Konto. Legacy-Chats behalten den bisherigen Zugriff und verwenden keine privaten Phase-B-Werkzeuge. Aufgaben, Erinnerungen und Kontextbeobachtungen liegen in PostgreSQL.

Chats lassen sich erstellen, durchsuchen, umbenennen, archivieren und löschen. Admin-Funktionen sind zusätzlich serverseitig geschützt. Assistent und Wissensmodus stehen nebeneinander in der Eingabeleiste und werden pro Chat gespeichert. Neue Chats starten mit **Alle**. **Nur internes Wissen** verwendet ausschließlich den Wissensindex und zeigt geprüfte Zitate mit Fundstellen. Für Modellanfragen wird eine begrenzte Zahl vorheriger Nachrichten verwendet. Laufende Modellanfragen können abgebrochen werden. Ein Neustart markiert nicht abgeschlossene Anfragen als unterbrochen. Schreibaktionen können nach einer unklaren Ausführung nicht automatisch wiederholt werden.

In **Alle** können Dateien vor dem Absenden über die Büroklammer oder per Drag-and-drop ausgewählt werden. Nach dem Senden zeigt die Oberfläche Upload und Verarbeitung. Ein privater Anhang speichert extrahierte Ausschnitte nur im aktuellen Chat. Beim Löschen des Chats werden diese Ausschnitte mitgelöscht. Rohdateien des privaten Uploads werden nach der Extraktion verworfen. Ungebundene Anhänge werden automatisch nach einem Tag beim nächsten Upload bereinigt. Bis zu vier Anhänge je Nachricht und 30 je Chat sind möglich. Größe und OCR richten sich nach den vorhandenen Grenzen.

Ein dauerhaft gespeicherter Anhang erfordert das Admin-Token und eine bewusste Auswahl. Er nutzt den vorhandenen Dokument-Worker mit Prüfsumme, Quelldatei und globalem Index. Entfernen eines Chats verändert die globale Dokumentbibliothek nicht. Eine Nachfrage zu einem dauerhaften Anhang kann erst nach seiner Indexierung Belege daraus abrufen.

Ollama sendet Text über seine Streaming-API. Die Oberfläche liest Zwischenstände während der Generierung. Wissensantworten und ihre tatsächlich verwendeten Quellen erscheinen nach der Prüfung zusammen.

[Routing](ROUTING.md) · [Strukturierte Antworten](RICH_RESPONSES.md) · [Administration](ADMINISTRATION.md)

### Ereignisstrom für neue Nachrichten

Nach `POST /api/v1/intelligence/chats/{chat}/messages` liefert `GET /api/v1/intelligence/chats/{chat}/messages/{message}/events` mit demselben Zugriff einen SSE-Stream. `update` enthält den jeweils vollständigen Zwischenstand in `text` und bei Assist bereits freigegebene Sprechdaten in `speech`. `done` liefert den gespeicherten Antwortzustand, den finalen Text in `body` und gegebenenfalls die bereinigte Sprachantwort. Der Chat lädt die dazugehörigen Quellen und Rich Responses über den bestehenden Chat-Endpunkt. Standbilder erleichtern eine Wiederverbindung ohne doppelten Text. Mit `POST …/cancel` wird die laufende Aufgabe abgebrochen und der vorhandene Text als Teilantwort gespeichert.

Der Zugriff erfolgt im Browser über Ingress oder den TRC-Token. Home Assistant sendet den chatbeschränkten Bearer-Token, `channel: "voice"`, das konfigurierte Profil und den Wissensmodus. Hat sich das Profil oder der Modus eines zugeordneten Webchats geändert, legt Assist einen neuen Chat für seine ursprüngliche Zuordnung an. Der alte Chat bleibt im Verlauf erhalten.

## Phase B · Intelligence Engine

**Alle** verwendet bei eindeutiger Zeit-, Datums- oder Rechenfrage den modellfreien Fast Path. Der vorhandene native HA-Gerätepfad behandelt erkannte Gerätebefehle mit den vorhandenen Freigaben. Andere Anfragen ohne Anhänge erhalten ein Werkzeugangebot aus der Registry. **Nur internes Wissen** sperrt externe und strukturierte Dienstadapter. Paketierte Altintegrationen werden in Phase C weiter angebunden. Anhänge verwenden bis dahin den vorhandenen separaten Dokumentpfad.

Ollama kann nach einer Prüfung von `/api/show` native Werkzeugaufrufe für die erste Auswahl nutzen. Die Alternative verwendet schema-validiertes JSON. Belege stammen aus Werkzeugergebnissen. Die Engine prüft Quellen-IDs vor der Ausgabe. SSE überträgt den Abschluss der strukturierten Antwort. Zwischenstände für diese Modellaufrufe stehen noch aus.

Die Registry enthält internen Wissensindex, gespeicherte Präferenzen, zeitlich begrenzte Beobachtungen, Marktdaten und zugelassene lokal importierte Daten. Rolle, Profil, Modus, Eingabeschema, Ergebnis und Laufzeit werden serverseitig geprüft. Die neuen Registry-Connectoren sind lesend. Externe Wirkungen bleiben im vorhandenen Bestätigungspfad oder folgen später als freigegebene Adapter.

Längere Leseaufträge erscheinen im Chat als **Hintergrundauftrag**. Aufklappen zeigt den Zustand und nach Abschluss Ergebnis und Quellen. Aktive Aufträge können abgebrochen werden. Ein Job reserviert eine zeitlich begrenzte Lease und speichert erledigte Werkzeugschritte. Nach einem Neustart kann der Worker an diesem Checkpoint fortsetzen.

Alle Pfade beginnen unter `/api/v1`. Für Erinnerung und Job gilt der eigene Chat- oder Admin-Zugriff. Der Workflow-Bearer ist gesperrt.

| Methode und Pfad | Verhalten |
| --- | --- |
| `GET /intelligence/session` | Aktive Profile und verfügbare Chatmodi |
| `GET /intelligence/memory?profile=jarvis` | Bis zu zehn gültige Erinnerungen des eigenen Kontos im gewählten und gemeinsamen Bereich |
| `PUT /intelligence/memory` | Explizit speichern oder aktualisieren mit `name`, `value`, optional `scope` und `ttl_seconds` |
| `POST /intelligence/memory/remove` | Erinnerung im angegebenen `scope` anhand von `name` löschen |
| `PUT /admin/intelligence/observation` | Gültige Kontextbeobachtung im eigenen Admin-Bereich mit `name`, `value` und `ttl_seconds` speichern |
| `GET /intelligence/jobs` | Letzte eigene Hintergrundaufträge auflisten |
| `GET /intelligence/jobs/{id}` | Status und Ergebnis eines eigenen Auftrags lesen |
| `POST /intelligence/jobs/{id}/cancel` | Eigene ausstehende oder laufende Leseaufgabe abbrechen |

Die Entwicklungsumschaltung **Dynamische Intelligence Engine** ist standardmäßig aktiv. Für die isolierte Abnahme des bestehenden Routings kann sie deaktiviert werden. Der Testmodus ist eine Übergangslösung für Phase C.
