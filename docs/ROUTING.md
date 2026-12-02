# Anfrage-Routing

## Aktueller Entwicklungsstand

Phase B verwendet bei **Alle** und **Nur internes Wissen** standardmäßig die gemeinsame Intelligence Engine. Anfragen ohne Anhänge erhalten nur die für Profil, Identität und Modus verfügbaren Werkzeugdefinitionen. Einfache deterministische Antworten und vorhandene native HA-Intents behalten den schnellen Pfad. Der Modellpfad kann voneinander unabhängige Lesewerkzeuge kombinieren oder einen persistenten Leseauftrag starten. Bei Bedarf werden weitere Werkzeuge anhand geprüfter Resultate ausgewählt. [Umsetzung und API](CHAT_SYSTEM.md#phase-b--intelligence-engine)

Die folgenden Abschnitte dokumentieren das bisherige Routing als Grundlage für die Übernahme der übrigen Adapter.

## Ausgangspunkt in 0.3.1

TRC Intelligence hatte sieben sichtbare Modi. Daneben bot **Wissensdatenbank** eine eigene Seite mit Frage, Profil und optionaler Modellantwort. Im automatischen Modus wählte `choose()` genau eine Route anhand von Schlüsselwörtern, Anhängen und kurzem Gesprächskontext. Allgemeine Modellfragen hatten keinen Zugriff auf den Index. Ein Profil konnte die automatische Wahl durch seinen bevorzugten Modus ersetzen. Markt-, Home-Assistant- und RAG-Daten wurden jeweils separat abgefragt.

## Zentraler Chat ab 0.3.2

- **Alle** ist der Standard. Der Server verwendet direkte Routen für erkennbare Kurs-, Home-Assistant- und andere Dienstanfragen. Identitätsfragen und kurze Begrüßungen gehen direkt ans Profilmodell. Für übrige Fragen prüft er auch ohne internes Schlüsselwort kurz den Wissensindex. Ohne passenden Treffer oder bei einem Indexausfall beantwortet Ollama die allgemeine Frage. Ausdrückliche interne Fragen melden fehlende Belege oder einen Ausfall.
- **Nur internes Wissen** fragt den vorhandenen Index lexikalisch und semantisch ab. Ollama wählt kurze wörtliche Aussagen aus den zurückgegebenen Fundstellen. Der Server prüft jedes Zitat gegen den tatsächlich übermittelten Ausschnitt und zeigt nur belegte Aussagen an. Fehlende oder nicht überprüfbare Belege werden gemeldet. Der Modus ruft keine Markt-, Home-Assistant-, n8n- oder Hermes-Route auf.
- **Kombinierte Anfragen** können in „Alle“ interne Belege und eine passende lesende Route zusammenführen, etwa NVIDIA im internen Index neben dem letzten importierten Kurs. Quellen und Fehlerzustände erscheinen für beide Teile. Aktionen bleiben separate, bestätigungspflichtige Wege.

Die technische Route bleibt Bestandteil der Antwort, die Auswahl im Chat besteht aus den API-Werten `auto` und `knowledge`. Bestehende API-Pfade und explizite alte Routenwerte bleiben für externe Clients verfügbar. Die Migration setzt vorhandene alte Spezialmodi auf `auto`. Der von einer Dokumentkarte gestartete Chat verwendet anfangs `knowledge` und behält den Dokumentpfad als Suchbereich.

| Route | Daten und Freigabe |
| --- | --- |
| Allgemeine KI | Modell aus dem Profil oder den Add-on-Optionen, sonst qwen3:4b-instruct über Ollama. |
| Wissensdatenbank | Vorhandene Hybridabfrage in PostgreSQL und Qdrant mit Quellen. Ein Chat aus der Dokumentbibliothek begrenzt die Suche auf den ausgewählten Pfad. |
| Dokumente | Anhänge desselben Chats oder bewusst dauerhaft veröffentlichte, eindeutig versionierte Dokumente. |
| Märkte | Kontrollierte SQL-Abfragen, Zeitstempel, Quelle, Währung, Einheit und Hinweis zur Aktualität. Historische Vergleiche erfordern dieselbe Quelle und Kursart. |
| Nachrichten, Forschung, Berichte und System | Letzte importierte Datensätze aus dem entsprechenden Workflow-Bereich. |
| Home Assistant | Native Intents und aktuelle Assist-Freigaben. Geschützte Ziele brauchen eine zusätzliche Freigabe und Bestätigung. |
| n8n | Optionaler, ausdrücklich konfigurierter Bericht-Webhook. Ausführung braucht Bestätigung und meldet die Annahme durch n8n. |
| Hermes | Vorhandener Gateway-Endpunkt mit OpenAI-kompatiblem Chat-Vertrag. Aktivierung separat je Assistentenprofil. |

Regeln verwenden den Wissensmodus, die Frage, einfache Schlüsselbegriffe, aktuelle Anhänge und den begrenzten Chatkontext. Dokumente und Modellantworten können keine neuen Aufrufe freigeben. Die App sendet keine Werkzeugdefinitionen mit Modellanfragen. Nur serverseitig validierte Aktionen werden ausgeführt. Die unterstützten Gerätefunktionen und ihre Zugriffsregeln stehen unter [Home Assistant im TRC-Chat](HA_DEVICES.md).

Fehlende Daten, fehlende Freigaben und nicht erreichbare Dienste ergeben einen nachvollziehbaren Status. Allgemeine Ollama- und Home-Assistant-Anfragen innerhalb der laufenden App brauchen keine laufende Wissensdatenbank. Bei einem vollständigen TRC-Stopp stehen die separat eingerichteten Home-Assistant- und Ollama-Schnittstellen weiter bereit. Ein zusätzliches TRC-Add-on ist für diesen Entwicklungsstand nicht erforderlich.

Codex bleibt eine spätere Integration. Die vorhandene Hermes-Konfiguration wird ausschließlich über das bestehende Gateway eingebunden.

[API-Vertrag](../contracts/openapi.yaml)
