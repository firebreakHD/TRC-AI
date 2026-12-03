# Zielarchitektur

Entwurf zur Freigabe. Die Paketpfade sind geplante Implementierungsziele. Der Status steht in DEVELOPMENT_STATUS.md.

## Schichten und Betrieb

~~~mermaid
flowchart TD
    UI[Webchat und Control Center] --> API[API und Kanäle]
    HA[HA Assist, Whisper und Piper] --> API
    API --> ENG[Intelligence Engine]
    ENG --> CTX[Context Engine und strukturiertes Gedächtnis]
    ENG --> TOOLS[Tool Registry und Policy]
    ENG --> JOB[Persistente Aufträge und Ereignisse]
    JOB --> TOOLS
    JOB --> API
    TOOLS --> EXT[Home Assistant, n8n, REST und freigegebene MCP-Server]
    TOOLS --> RAG[Dokumentsuche und strukturierte Daten]
    RAG --> DB[(PostgreSQL)]
    RAG --> VEC[(Qdrant)]
    JOB --> DB
    CTX --> DB
~~~

Die Schichten sind Python-Module innerhalb eines Add-ons. PostgreSQL nur über lokalen Socket, Qdrant nur über Loopback, getrennte Dienstkonten und Datenpfade. API per HA-Ingress. Benutzer ohne Ingress verwenden eine authentifizierte und explizit konfigurierte HTTPS-Verbindung. Home Assistant Core nutzt eine getrennte Integrationskennung und eine konfigurierte Supervisor-interne Adresse mit eigenem Integrationsnachweis. Die Varianten verwenden aus identischem Integrationsquellcode erzeugte, getrennte Conversation-Domains. Stabile Config Entries und Assist-Pipelines werden beim Dev-Test nicht geändert. Die Paketierungsentscheidung und HAOS-Live-Abnahme stehen in ARCHITECTURE_DECISIONS.md. Kein Docker-Socket und kein Docker-in-Docker. Bestehende Dienste und freie Schnittstellen bleiben austauschbare Adapter.

## Verträge

| Grenze | Geplanter Vertrag |
| --- | --- |
| Kanal → Engine | `Request` mit Request-ID, Nutzer, Profil, Kanal, Modus, Zeitzone, Sitzung, Text, Anhangsreferenzen und Deadline. Nutzer und Rollen werden aus authentifizierten Belegen abgeleitet. |
| Antwort und Verlauf | Ereignisse mit ID und monotoner Sequenz pro Lauf, `accepted`, `tool_started`, `tool_finished`, `answer_delta`, `confirmation_required`, `job_queued`, `completed`, `failed`. Wiederverbindung ab bestätigter Sequenz und Abruf des Endstands. Quellen, Tabellen und Diagramme als validierte Komponenten mit Provenienz. |
| Engine → Modell | Rollen für Klassifikation, Auswahl, Antwort, Planung, Embedding und Vision. Native strukturierte Calls bevorzugen. Fallback auf validiertes JSON-Format mit striktem Schema. Fähigkeitstests laufen pro Modell und Endpoint. Modell kann Antwort, Tool-Call, Folgefrage oder Hintergrundauftrag vorschlagen. Ausführung folgt serverseitig. |
| Tool-Artefakt | Versionierter `ToolSpec` mit ID, Name, Beschreibung, Herkunft, Fähigkeiten, Abhängigkeiten, Ein- und Ausgabeschema, Verfügbarkeit, Berechtigungsbereich, Lesen/Schreiben, Risiko, Bestätigung, Timeout, Retry- und Idempotenzvertrag, Ressourcenbedarf. |
| Tool-Aufruf | `ToolCall` mit Tool-Version, Argumenten und Vorgangs-ID. Nutzer, Rechte, Budget und Ursprung werden serverseitig hinzugefügt. `ToolResult` mit Status, schema-geprüften Daten, Quellen, Aktualität und klassifiziertem Fehler. Obergrenzen für Ergebnisgröße und Timeout. |
| Capability Discovery | Bekanntgabe vorhandener Fähigkeiten aus aktiven, qualifizierten Tools. Externe Toolbeschreibungen erst nach Validation und administrativer Freigabe. Live-Verfügbarkeit und spätere Ausführung separat prüfen. Zulässige Kandidaten nach Fähigkeit und Budget begrenzt vorschlagen. |
| Kontext | `Observation` mit Wert, Quelle, Beobachtungs- und Eingangszeit, Ablauf, Nutzer-/Profilbereich, Verlässlichkeit und Ereignis-ID. Aktuelle autorisierte Ausschnitte pro Anfrage. Scheduler und Ereignisabos pflegen den Cache. |
| Gedächtnis | `MemoryFact` mit Herkunft, Eigentümer, Profilbereich, Typ, Revision und Gültigkeit. Erstellen, Lesen, Bearbeiten und Löschen mit Transaktion und Konfliktprüfung. Automatische Vorschläge separat prüfbar. Langfristige Fakten, Chat, Projekte, Ereignisse und Dokumentenkorpus haben eigene Verträge. |
| Policy | `Decision` = erlauben, bestätigen oder ablehnen. Geprüft werden Nutzer, Rolle, Profil, Tool, konkretes Ziel, Aktion, Modus, Ursprung, Freigabezeitraum und Ressourcenlimits. Bestätigungen binden dieselben Angaben und die normalisierten Argumente an eine einmalige, zeitlich begrenzte ID. |
| Job-System | `Task` hält Ziel, Nutzer, Profil, Plan/Abhängigkeiten, Priorität, Status, Journal, Checkpoints, Budget, Fehler und Retry. Einmalig, verteilt über Zeit, wiederkehrend oder ereignisgesteuert. Plan und Status bleiben zwischen API und Worker gleich. |
| Connectoren | Interne Python-Handler, REST, HA, n8n und MCP verwenden denselben Ausführungsvertrag. Integrationsgeheimnisse liegen serverseitig. HTTP-Ziele werden vom Betreiber konfiguriert. Modellargumente bleiben Dateneingaben, keine frei gewählten Endpoints, Shell- oder SQL-Befehle. |

## Verhalten der Engine

1. Identität, Modus, Profil und Budget laden. Gesprächsbezüge und aktuellen autorisierten Kontext abrufen.
2. Eindeutige Fälle über deterministische Funktionen oder freigegebene native HA-Erkennung behandeln. Der Fast Path übergibt unklare Fälle an Intelligent.
3. Im Intelligent Path das Modell über verfügbare passende Tools entscheiden lassen. Schemata und Policy vor dem Aufruf validieren. Unabhängige Leseoperationen innerhalb eines Budgets parallel ausführen. Quellen, Resultate und Fehler prüfen und bei Bedarf nachfassen.
4. Bei komplexen oder zeitlich ausgedehnten Aufgaben im Agentic Path einen persistenten Auftrag anlegen. Mehrstufige Planung und Prüfung nutzen dieselbe Tool-Schicht. Progress-Events gehen an den sichtbaren Auftrag. Zwischenergebnisse und Budgets bleiben über einen Neustart erhalten.
5. Resultate nach Evidenz bewerten, bestätigungspflichtige Aktionen als Vorschlag ausgeben und angemessene proaktive Hinweise ergänzen. Unbestätigte Modelltexte und als Daten markierte externe Inhalte können keine Berechtigungen erzeugen. Antwort und Sprachtext kanalgerecht ausgeben.

Die interne Wissensansicht erlaubt ausschließlich interne Quellen und lokale Auswertung. Externe Recherche und Gerätewirkungen sind auf Registry-, Policy- und Adapterebene gesperrt. Quellen- und Identitätsbereiche werden auch bei semantischer Suche und Dateianhängen vor der Rückgabe geprüft.

## Kontext und Eigeninitiative

HA-Zustandsänderungen, Zeitpläne und synchronisierte Kalender-, Aufgaben-, Nachrichten-, Wetter-, Energie- und Wissensdaten liefern typisierte Ereignisse. Eine Regel prüft Dringlichkeit, Relevanz, TTL, Ruhezeiten, Kanal und Wiederholungssperre. Ihr Ergebnis ist ein Hinweis, ein Vorschlag oder ein autorisierter Auftrag. Grenzwerte pro Profil begrenzen Häufigkeit und Anzahl pro Antwort. Autonomie ist initial aus. Externe Nachrichten, Schlösser, Garagentore, Alarmanlagen, Finanztransaktionen, Löschungen und Systemkonfiguration benötigen eigene Regeln. Autorisierte, ausdrücklich angeforderte Routinebedienung kann direkt erfolgen.

## Persistenz, Wiederanlauf und Fehler

PostgreSQL speichert Chats, Profile, Regeln, Kontext, Gedächtnis, strukturierte Daten, Aufträge, Bestätigungen, Idempotenzbelege und Audit. Die Auftragsübernahme erwirbt Lease und Generation atomar. Ein Checkpoint gilt erst mit dem dauerhaften Ergebnis. Veraltete Worker dürfen keinen neuen Status schreiben. Wiederholungen verwenden denselben stabilen Operationsschlüssel. Bei unklarer externer Wirkung prüft der Worker vor weiteren Versuchen den Beleg oder den Zielzustand. Fehlt ein verlässlicher Abgleich, wartet der Auftrag auf Prüfung.

Ein Qdrant-Ausfall fällt auf PostgreSQL-Volltextsuche zurück. Ein Ollama-Ausfall lässt deterministische Funktionen verfügbar. Bei PostgreSQL-Ausfall werden persistenz- und aktionspflichtige Anfragen verständlich abgelehnt. HA behält seinen nativen Agenten und seine Automatisierungen, n8n und andere Dienste laufen eigenständig. Fehler und unvollständige Synchronisation erhalten den letzten validierten Dokumentstand.

## Home Assistant und Sprache

Die Integration registriert eine eigene Conversation-Entität. HA Core 2026.11.0 stellt `LLMContext`, `APIInstance.async_call_tool` und `ChatLog.async_add_delta_content_stream` bereit. Exponierte Entitäten und Benutzerrechte werden bei Aufruf neu ausgewertet. Webchat benötigt eine überprüfte Identitätsabbildung. Aus nicht zugeordneten Websitzungen und Sprachkontexten ohne Autorisierung erfolgen keine Gerätewirkungen. Native Erkennung und Skill-Aufrufe werden ohne erneuten Aufruf der Next-Conversation-Entität ausgeführt. Harte Grenzen für Systeme ohne eindeutig lesbare Bestätigung und Deduplizierung gelten auch in der Bridge.

Whisper, Piper und Assist-Pipelines bleiben bei HA. Die Pipeline bestimmt die Stimme, TRC bestimmt Profil, Berechtigungen und Fähigkeiten. Web-SSE und HA-Textdeltas verwenden dieselben inhaltlichen Ereignisse. Gesprochene Deltas werden an geeigneten Satzgrenzen bereinigt. Hörbarer Wiedergabebeginn ist eine gesonderte HAOS-Abnahme.

## Daten, Oberfläche und Migration

RAG verwaltet private Anhänge getrennt vom dauerhaften Korpus. PostgreSQL speichert revisionsgebundene Dokumente, Chunks, ACL und Quellen. Qdrant-Projektionen müssen vollständig rekonstruierbar sein. Volltext, BGE-M3 und Reranking arbeiten mit begrenzten Kandidaten, OCR und Office nur bei Bedarf. Obsidian holt verifizierte, gefilterte Spiegel aus der bestehenden CouchDB. Marktdaten bleiben typisierte Zeitreihen samt Provenienz, Aktualität und Einheit. n8n behält bestehende Import-Bearer-Verträge, Warteschlangen, Data Tables und Workflows. Nextcloud, Talk, Google und Recherche werden als registrierte Adapter ergänzt. Beeper bleibt zurückgestellt. Hermes ist als Adapter und Fallback ausgeschlossen.

Der responsive Webchat verwendet genau die Modi **Alle** und **Nur internes Wissen**. Das Control Center liest dieselben freigegebenen Tool-Spezifikationen, Policies und Laufzeitmetriken, die die Engine verwendet. Einstellungen folgen einem validierten Schema mit deutscher Beschreibung, Wirkung und Neustart- oder Neuindex-Hinweis. Konfigurations- und Nutzerdaten verlassen die Serverseite nur in ihrer autorisierten Sicht.

Zwei Migrationspfade verwenden dieselben Schema- und Prüfroutinen. Die Dev-Kopie importiert in getrennte Datenbereiche. Das stabile Upgrade behält dieselbe Supervisor-Identität und die n8n-Verträge. MIGRATION.md dokumentiert Datensätze, Geheimnisse, verifizierbare Zuordnungen und Rücksicherung.

## JARVIS und FRIDAY

Nur die Profil-IDs `jarvis` und `friday` sind für neue Konfiguration und Sitzungen zulässig. Format und Bearer-Verträge bleiben versioniert. Die Migration verlangt eine explizite Zuordnung von Legacy-`general` zu einem der beiden Zielprofile, speichert die historische Profil-ID als Provenienz und zeigt einen Migrationshinweis bei alten API-Clients. Eine technische Direktantwort bleibt in beiden Profilen verfügbar.

## Dokumentenverständnis

| Schnittstelle | Daten und Verhalten |
| --- | --- |
| `documents.find` und `documents.describe` | Autorisierte logische Dokument- und Versions-ID, Titel, Quelle, Umfang, verfügbare Seiten, nachgewiesene Überschriften sowie Tabellenmetadaten |
| `documents.search` und `documents.read` | Semantische oder Volltextsuche, Positionen, Nachbarn, Seiten, Abschnitte und begrenzte Textbereiche einer festen Revision. Unsichere Abschnittsgrenzen bleiben als solche markiert |
| `documents.summarize` | Kurze Dokumente innerhalb des Budgets vollständig auswerten. Große Dokumente nach geordneten Abschnitten bearbeiten und Zusammenfassung mit Abdeckungs- und Quellenmanifest konsolidieren |
| Gesprächsbezug | Persistenter Verweis auf autorisierte Dokumente und Revisionen; erneute Scope-Prüfung bei Folgefragen und gezielte Rückfrage bei Mehrdeutigkeit |
| Antwortprüfung | Beleg-IDs serverseitig gegen tatsächlich gelesene Abschnitte validieren. Strukturierte Aussagen zu Positionen, Zahlen und Tabellen gegen Extrakte prüfen. Behauptungen ohne Beleg, Lücken und Widersprüche kenntlich machen. Wortlaut optional oder bei ausdrücklicher Anfrage |

Der bisherige Weg über drei wörtliche Zitate bleibt nur als Testreferenz für die Regression. Bei „letzter Abschnitt“ hat die geordnete Dokumentstruktur Vorrang. Wo sie nicht zuverlässig extrahierbar ist, kann TRC den letzten lesbaren Seitenbereich mit entsprechendem Hinweis zurückgeben.

## Dokumenteneingang

Eine Eingangskonfiguration ist ein anderer Quelltyp als Upload, lesendes SMB, Obsidian oder Nextcloud. Jede Aufgabe speichert Quell-ID, relativen Pfad, beobachtete Dateimerkmal-Version, Hash, gespeichertes Original, Dokumentrevision, Projektionsbeleg und Bereinigungsstatus. Vorgeschlagene Zustände sind erkannt, wartet, Original gespeichert, in Verarbeitung, Index wird geprüft, Bereinigung ausstehend und abgeschlossen. Wiederholbare und terminale Fehler sind sichtbare Zustände mit Ursachen.

Das Original wird im staging-Bereich unter `/data/documents` kopiert, synchronisiert und erst nach vollständiger Hashprüfung atomar im internen Speicher veröffentlicht. PostgreSQL hält Dokumentversion und Importjournal. Vor der Bereinigung wird dieselbe Revision in PostgreSQL und Qdrant bestätigt. Erst dann darf der eingegrenzte Cleanup-Worker aktiv werden. Er prüft die Quellgeneration erneut. Für konkurrierende SMB-Schreiber benötigt die Bereinigung einen nachvollziehbaren Übergabevertrag oder ein Quarantäneprotokoll, das geänderte Dateien bewahrt. Reines Vergleichen vor `unlink` ergibt keine atomare Identitätsprüfung. Ein erneuter Versuch nach Bereinigungsfehler verwendet den Indexbeleg statt einer Neuindexierung.

Symlinks und Pfadausbrüche werden über relativ zu einem geöffneten Wurzelverzeichnis aufgelöste Dateizugriffe abgewiesen. Originaldownload, Löschung und Neuindexierung prüfen Rollen und Revisionsidentität. Backup enthält Originale und strukturierte Metadaten unter `/data`. Bei Migration nach Next sind produktive Watcher, autonome Schreibaktionen und n8n-Wirkungen zunächst deaktiviert.

## Diagnose

Der API-Vertrag unterscheidet Konfiguration, Deaktivierung und fehlende Rechte von Verbindung, Anmeldung, Timeout, Modell- oder Schemafehler, fehlendem Index, fehlendem Beleg, mehrdeutigem Dokument, Extraktion, Indexierung, Originalkopie, Bereinigung, Speicherplatz und Budget. Request- und Job-ID verbinden die geschützte Diagnose mit angezeigtem Nutzerfehler. Geheimnisse und vollständige sensible Dokumente werden aus der Diagnose entfernt.

## Ressourcenbudget und Messung

Erste Planungsobergrenzen für Messläufe auf 32 GB RAM folgen. Werte werden nach Aufzeichnung des tatsächlichen HA-Leerlaufs angepasst. Sie sind keine gemessenen Verbrauchsangaben.

| Verbraucher | Planungsbudget RAM | CPU-/Betriebsgrenze für den ersten Lastversuch |
| --- | --- | --- |
| HAOS und vorhandene Apps ohne Ollama und Embeddings | 10 GiB | Native Automatisierungen während des Versuchs messen |
| PostgreSQL | 1 GiB | 256 MiB Startwert für shared buffers, maximal 20 Verbindungen |
| Qdrant | 2 GiB | Segment- und Datensatzgröße mit realistischem Index messen |
| Engine und Web | 1 GiB | Kleine Kontext- und Kandidatenbudgets, begrenzte Parallelität |
| Ollama Chat/Planung | 8 GiB | Ein Inferenzslot zunächst, Modellrollen teilen ein qualifiziertes Modell |
| Embeddings | 3 GiB | Batch 4 als Startwert, konkurrierende Modellbelegung überwachen |
| Dokumentenverarbeitung | 2 GiB | Ein Parser-Job gleichzeitig, Prozesslimits und Vorrang für interaktive Arbeit |
| Hintergrund-Worker | 1 GiB | Ein ausführender Worker zunächst, keine freien LLM-Schleifen |
| Reserve | 4 GiB | Host-Caches und Lastspitzen |

Benchmark warm und kalt mit reproduzierbaren synthetischen Fällen. Vergleich des bestehenden Ollama-Modells mit neuen Kandidaten bei gleicher Hardware, Anfrage und Werkzeugauswahl. Ausweisen als Median und p95 mit Stichprobengröße und Fehlerrate. Separat erfassen: Routing, Registry-Auswahl, Inferenz und Laden, Tool-Ausführung, Embedding/RAG/Reranking, erstes sichtbares Delta, erste hörbare Ausgabe, Abschluss, RAM-Spitze und CPU-Verbrauch. Phase B prüft Budgets und Modellaufrufe funktional. Belastbare Zielwerte folgen aus realer Ollama- und HAOS-Messung.

## Implementierter Stand Phase B

Der bestehende Chat- und Assist-API-Einstieg ruft `trc/intelligence/engine.py` auf. Direkte Antworten verwenden bestehende Zeit- und Berechnungslogik. Registrierte Werkzeuge liefern strukturierte Ergebnisse für interaktive und persistente Aufträge. Ein gemeinsamer Modellslot begrenzt parallele Modellinferenz. Bei der Auswahl bevorzugt die Engine für geeignete Ollama-Modelle native Tool Calls, mit strukturiertem JSON als validierter Alternative. Mehrstufige Planung und Abschlussprüfung verwenden dieselbe Registry.

PostgreSQL-Migration 004 erzeugt die Tabellen für explizite Erinnerungen, TTL-Beobachtungen und Aufträge. Phase B bearbeitet höchstens sechs Werkzeugaufrufe in vier Runden. Die globale Warteschlange akzeptiert 32 ausstehende Aufträge. Ein aktiver Worker erhält je Checkpoint eine 60-Sekunden-Lease mit Generation. Ein abgelaufener Auftrag erhält einen Fehlerzustand. Beim Wiederanlauf werden gespeicherte Werkzeugresultate gegen die aktuellen Berechtigungen geprüft.

Chat-Schema 3 speichert den verifizierten Besitzer für neue Chats und die historische Profil-ID für migrierte Chats. Getrennte Bearer-Rollen und Home-Assistant-Identitäten erhalten eigene Bereiche. Bestehende Legacy-Chats werden sichtbar erhalten und nutzen keine privaten Memory- und Kontextadapter. Die zwei HAOS-Paketvarianten und die interaktive Besitzer-/Profilzuordnung folgen in Phase D.
