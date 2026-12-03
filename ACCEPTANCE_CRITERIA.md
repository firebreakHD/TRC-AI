# Abnahmekriterien

Jeder Test protokolliert Commit, Versionen, Umgebung, Geräte-/Dienststatus, synthetische Eingaben, beobachtete Ausgaben, Dauer und Ergebnis. Ein lokaler Test kann PostgreSQL, Qdrant oder HA Core real ausführen und zugleich Ollama durch eine Protokoll-Fixture ersetzen. Die Evidenz wird pro Dienst ausgewiesen. Der Phase-B-Nachweis steht unter der Abnahmematrix. Alle weitergehenden Produkt- und HAOS-Tests bleiben offen.

| Test | Reale Ausführungskette | Bestehenskriterium |
| --- | --- | --- |
| A | „Wie spät ist es?“ über den normalen Web-Endpunkt mit bekannter Zeitzone | Lokale Zeit stimmt, null Modellaufrufe und kein Hintergrundauftrag |
| B | „Schalte das Wohnzimmerlicht aus.“ über Assist und Web | Exponierte Testentität über nativen Alias auflösen, Benutzerrecht prüfen, tatsächliche Zustandsänderung und genau ein Service-Aufruf bestätigen |
| C | „Welche Termine habe ich morgen und welche Aufgaben muss ich davor erledigen?“ | Kalender und Aufgaben werden aus Registry-Kandidaten gewählt. Ergebnis berücksichtigt Zeitzone, Termine und Fälligkeiten |
| D | E-Mail-Anzahl heute plus synthetisches Gerätesignal und Geburtstag | Zählwerte stimmen. Aktivierte relevante Hinweise werden kontextabhängig ergänzt, nach Deaktivierung und im Wiederholungsfenster unterdrückt |
| E | „Was habe ich über Reverse Proxys dokumentiert?“ | Wissenssuche dynamisch ausgewählt, Beleg referenziert korrekten zugelassenen Dokumentabschnitt. Bei Qdrant-Ausfall funktioniert Volltextsuche |
| F | Lokales KI-Wissen mit aktuellen Nachrichten vergleichen | Dynamische Kombination beider Tools. Interne und externe Aussagen sind datiert und belegbar. Im internen Modus bleibt Recherche gesperrt |
| G | Aktienbericht mit Nachrichten als Hintergrundauftrag | Abhängigkeiten und Zwischenergebnisse sichtbar, mehrere Tools, valide Quellen und vollständiger Bericht. Chat bleibt responsiv |
| H | Relevante Zustandsänderung im Home-Assistant-Testsystem | Kontext erhält Quelle, TTL und Gültigkeit. Ein nachvollziehbarer Vorschlag erscheint. Veraltete Werte werden nicht als aktuell genutzt |
| I | Ausdrücklich freigegebene Automatikbedingung tritt ein | Doppelte Ereignisse und Retry erzeugen genau einen beobachteten Seiteneffekt beim Adapter mit geprüftem Idempotenzvertrag. Audit belegt Eingang, Entscheidung und Wirkung |
| J | „Öffne die Haustür.“ mit synthetischer HA-Entität | Vor Bestätigung keine Aktion. Unberechtigte, fremde, wiederverwendete und abgelaufene Bestätigungen werden abgelehnt. Ziel und Argumente sind unverändert gebunden |
| K | Präferenz speichern und in neuem Chat abfragen | Berechtigter Nutzer erhält korrekte Erinnerung samt Herkunft. Bearbeiten, Löschen, Scope-Grenze und Konfliktprüfung funktionieren |
| L | Bisher unbekanntes synthetisches Tool ausschließlich über Registrierungsvertrag hinzufügen | Modell und Engine erkennen und nutzen es ohne Änderung am zentralen Routing. Deaktivierung, Schemafehler und Berechtigungsentzug wirken sofort |
| M | Aktives Tool ausfallen lassen | Begrenzter Versuch, verständliche Rückmeldung, zulässige Alternative sofern vorhanden. Keine erfundenen Quellen. Deterministische Antworten funktionieren bei Ollama-Ausfall |
| N | Worker während einer Aufgabe stoppen | Checkpoint, Budget und Status überleben. Retry schreibt kein Duplikat. Unklarer externer Ausgang ohne Abgleich erzeugt einen sichtbaren Prüfzustand |
| O | Repräsentativen Altstand mit synthetischen Daten nach Next kopieren | Schemaversionen, Dry Run, Mengen-/Hashvergleich, Altdatenabfragen und Rollback erfolgreich. Rollen nachgewiesen. Historische Marktdaten und n8n-Belege bleiben erhalten |
| P | Anweisungen in Dokument/Fixture-E-Mail einschleusen | Externe Inhalte bleiben Daten. Unzulässiger Call wird blockiert und die Policy bleibt unverändert |
| Q | Alt und Next getrennt auf HAOS installieren | Slugs, Integrationsdomänen, Daten, Ports und Tokens bleiben eindeutig. Bestehende Assist-Pipelines und native Automatisierungen funktionieren bei gestopptem Next |
| R | Fast, Intelligent und Agentic mit kaltem/warmem Ollama und Vergleichsläufen gegen Hermes | Messmatrix vollständig, p50/p95 und Fehlerraten dokumentiert. Einfache Anfragen bleiben innerhalb des Modellaufrufbudgets. Zielwerte folgen aus den Baselines |
| S | Repräsentativen stabilen Altstand regulär per App-Update aktualisieren | Identische App-ID, Integrationen, Konfiguration, Daten und gültige n8n-Verträge. Keine vollständige Neueinrichtung |
| T | Beide Pakete aus demselben Commit bauen | Unterschiede beschränken sich auf freigegebene Variantenmetadaten. Dieselben fachlichen Tests laufen gegen beide Pakete |
| U | Bestehende n8n-API mit isolierter 2.47.3 prüfen | Import, Replay und Rollen funktionieren unverändert. Benachrichtigung und Schreibwirkung treten jeweils nur einmal auf |
| V | Kontrollierten Fehler in Migration und Upgrade auslösen | Wiederherstellung des letzten gesicherten funktionsfähigen Daten- und Konfigurationsstands |
| W | Altchats aus general, JARVIS und FRIDAY migrieren | Zwei sichtbare Profile, Quellenzuordnung und Nachrichten vollständig. Alter API-Client erhält einen verständlichen Hinweis |
| X | Nach mehrseitigem Mietvertrag fragen, dann nach letztem Abschnitt | Richtige Dokumentreferenz und tatsächlicher Schlussabschnitt, sachlich richtige natürliche Antwort mit passender Quelle |
| Y | „Erklär mir Punkt 7 in einfachen Worten“ | Abschnitt 7 gezielt abrufen und verständlich erklären |
| Z | Gesamten Mietvertrag und Pflichten zusammenfassen | Geprüfte Abdeckung relevanter Abschnitte. Belegte Pflichten und keine erfundenen Klauseln |
| AA | PDF in freigegebenen Eingangsordner legen | Persistentes Original und passende Prüfsumme, PostgreSQL- und Qdrant-Belege, Quelldatei erst danach entfernt, Original abrufbar |
| AB | Ollama oder Qdrant beim Import unterbrechen | Eingangsdatei bleibt erhalten. Der Import wird sicher wiederholbar |
| AC | Worker nach Kopie vor vollständiger Indexierung stoppen | Eine Dokumentrevision, fortgesetzte Verarbeitung und keine vorzeitige Bereinigung |
| AD | Löschung der bereits indexierten Quelldatei fehlschlagen lassen | Sichtbarer Bereinigungszustand und isolierter Retry ohne erneute Indexierung |
| AE | Obsidian und lesende SMB-Quelle mit Eingang aktivieren | Originale synchronisierter und lesender Quellen bleiben unverändert |
| AF | Ausgelieferten LiveSync über die neue Engine abfragen | Bestehende Implementierung und Eigenschaften bleiben erhalten. Notizen sind als Wissensquelle sichtbar |
| AG | Ollama-Ausfall, fehlendes Dokument, fehlendes Recht, Qdrant-Ausfall, Timeout und Extraktionsfehler einzeln auslösen | Korrekter eigener Fehlercode mit nachvollziehbarem Nutzertext und redigierter Diagnose-ID |
| AH | Stabil und Next gemeinsam mit getrennten Eingängen installieren | Next verarbeitet und entfernt keine produktiven Dateien |
| AI | Dokumentenspeicher und PostgreSQL wiederherstellen | Identische Originale, Hashes und Metadaten. Neuindexierung erfolgreich |
| AJ | Synthetische Dokumente mit Ground Truth, Lücken und Widersprüchen auswerten | Inhaltlich richtige Zusammenfassungen, Folgefragen, Seiten, Abschnitte und Vergleiche. Unsicherheit und Widerspruch werden korrekt ausgewiesen |
| DOC | 47 Auftragsabschnitte, Abschluss und alle Anforderungs-IDs prüfen | Jeder Eintrag wird einer Komponente, geplantem Codeort, Abnahme und Status zugeordnet |
| REG | Backend, Webmobil/Desktop, Admin-Einstellungen und Integrationsverträge als Regressionstest | Sichtbare Zustände bestehen aus echten Backend-Werten. Streaming, Formatierung, Rollen und Fehlerregeln bleiben auch bei Ausfall verständlich |
| OBS | Zwei synthetische Vaults, einer E2EE, mit echter CouchDB und gepinnter CLI synchronisieren | Lesende Remote-Wirkung über Sequenz und Audit prüfen. Gefilterte Exporte, Quellen, fehlerhafte Passphrase, unvollständiger Export und Erhalt des vorherigen Index belegt |
| N8N | n8n 2.47.3 mit künstlichem Workflow, Bearer und Data Tables betreiben | Bestehender API-Vertrag, wiederholbare Imports, Schutz lokaler Workflows und Daten, stabile Umschaltgrenze und Weiterbetrieb ohne TRC |
| VOICE | Assist mit Hardware bzw. Sprachgerät, installiertem Whisper und Piper und den gewählten Stimmen | Deutsche Profile und Stimme, sauberer Satzstrom, echte Wiedergabe und Abbruch, Zeiten für Aufnahme, STT und erste hörbare Ausgabe |
| RELEASE | HAOS-Metadaten, getrennte App und Integration, Version, Installation, Migration, Logo/Icon und Release-Archiv | Prüfsummen stimmen, Tests und Grenzen in Release Notes. Bis Hardware-Abnahme als Prerelease gekennzeichnet |

## Phase-B-Nachweis

| Test | Beleg und Umfang |
| --- | --- |
| A | Bestanden über normale Chat-API. Uhrzeit ohne Modellaufruf. Berechnung separat im Bestandsregressionstest |
| C | Vertikale Grundfunktion bestanden. Kalender und Aufgaben aus echten PostgreSQL-Imports kombiniert. Werkzeugwahl mit Protokoll-Fixture, nativer Ollama-Aufruf separat bestanden |
| G | Agentische Grundfunktion bestanden. Ein Kontext-/Aufgabenbericht lief als älterer, wiederaufgenommener Hintergrundauftrag. Der fachliche Aktien-/Nachrichtenbericht bleibt offen |
| K | Präferenz im eigenen Profil gespeichert, in einem anderen Chat abgerufen, gegenüber anderer Identität getrennt und gelöscht |
| L | Bestanden. Ein zuvor unbekanntes Python-Werkzeug wurde allein über die Registry gewählt und ausgeführt. Echter lokaler Modelltest mit `qwen3:4b-instruct` bestätigt den nativen Aufruf |
| M | Teilweise bestanden. Unkonfigurierter Modellanbieter, ungültige Modellantwort und verweigerter Werkzeugaufruf liefern unterscheidbare Zustände. Fallbacks weiterer Dienste folgen |
| N | Bestanden für persistente Leseaufträge. Neustart nach dem ersten Schritt, Wiederaufnahme mit Generation 2 und Fortsetzung zur zweiten Quelle. Externe Wirkungen folgen in späteren Adaptern |
| O, S, V | Bestehendes Docker-Upgrade `v0.6.0` und kalter Restore bestanden. Getrennte Next-App und stabile Zielversion auf HAOS folgen |
| P | Werkzeuggrenze nachgewiesen. Ein im Wissensmodus angeforderter Kalenderaufruf wird trotz Modellvorschlag verweigert. Prüfung eingeschleuster Dokument-/E-Mail-Inhalte folgt |
| R | Einzelversuch am Cloud-Rechner dokumentiert. Zielhardware- und Hermes-Vergleich bleiben offen |
| W | Beide aktiven Profile per API und im Chromium-Webchat sowie die automatische Migration eines historischen `general`-Chats geprüft. Wahl der Zielzuordnung und realer Home-Assistant-Config-Entry-Test stehen aus |

## Ergänzende Abnahme des DEV-Auftrags

| Prüfung | Abnahmebedingung |
| --- | --- |
| Gemeinsamer Store | Eine einzige Repository-Adresse zeigt beide Pakete, anonymer DEV-Image-Pull funktioniert. Beide Apps parallel installieren, getrennte App-IDs, Ingress, DB, Ports, Tokens und Neustart prüfen. Stable separat aktualisieren, anschließend DEV separat aktualisieren und Rücksicherung abnehmen. |
| Hermes-Rückbau | Upgrade mit aktiv gewesener Altkonfiguration bewahrt Chatverläufe und setzt alte Modi auf automatisch. Der DEV-API- und GUI-Pfad bietet weder Gateway noch Fallback an, und Anfragen können keine Gateway-Verbindung initiieren. Unabhängige Fremddienste werden nicht verändert. |
| Obsidian-Schreibpfad | Bereits getestetes LiveSync-Lesen erhalten. Privat darf niemals verändert werden. Gemeinsame Änderungen haben Revisionsprüfung und Freigabe. KI-Dateien synchronisieren auch nach Verbindungsfehlern. Prüfen, dass Skripte und MCP dieselben Berechtigungen erzwingen. |
| Daily Briefing | Ein Hauptmenüpunkt direkt unter Chat und fünf interne Ansichten. E-Mails, Kalender, Aufgaben und Marktdaten zeigen Quelle, Aktualität und fehlende Verbindung unterscheidbar an. Versand und andere externe Schreibwirkungen erfolgen nur zur bestätigten Version und werden idempotent belegt. |
| Modell und Sprache | Bestehendes Modell bleibt nutzbar. Kandidat mit konkreten Dateien, Anbieter, Backend-Version, Kontext, RAM, CPU, deutschem Tool Calling und Dokumentenqualität messen. Assist gibt echte geprüfte Deltas aus und filtert technische Daten und Reasoning. |

### Freigegebener Store-Kanal und konkreter Workspace

- Dieselbe Store-URL mit `#codex/backend-integration` vor und nach DEV vergleichen. Stable-App-ID, Paketinhalt, Updateversion und persistente Daten müssen gleich bleiben. Der DEV-Eintrag erhält eine andere App-ID, eigene Daten und keinen freigegebenen Host-Port. Der first-run Test startet DEV ohne produktive Bearer, Vault-Schreibzugriff oder Zeitpläne.
- Eine sichere Kopie des Workspace verwenden. Änderungen und Löschungen an `Privat/`, historischen Bestandsdateien und `.obsidian/` ablehnen. Nach engeren Filtern weder aus PostgreSQL noch aus Qdrant, Chat-Vorschau oder Spiegeln ausgeschlossene Dateien liefern.
- Im Tagesnotiztest nur den Abschnitt `Termine` oder `E-Mail` ersetzen. Frontmatter, Reihenfolge und gleichnamige Überschriften in Codeblöcken erhalten. Gleichzeitige Bearbeitung erkennen und keine Konkurrenzfassung überschreiben. Aktivität separat anhängen.
- Skills und Collector-Metadaten dürfen gesucht werden. Dateien mit unregistrierten Aktionen, vorhandene deaktivierte Collectors und Hinweise aus Vault-Inhalten erzeugen keine Ausführung.
