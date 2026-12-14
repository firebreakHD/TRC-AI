# Änderungsverlauf · TRC-AI DEV

## 0.5.20

- Wissenslöschung und Live-Zustandsstream lesen PostgreSQL-Daten korrekt aus. Die bisherigen Fehler konnten Löschungen zurückrollen und den Stream unterbrechen.
- Eine bestätigte Löschung entfernt weiterhin nur Belohnungswissen und schreibt ihren Auditbeleg atomar; die gemeinsame Verlustintensität wird innerhalb der Transaktion gesperrt und erhöht.
- Nach der Image-Veröffentlichung werden Version, Konfiguration und Changelog automatisch in den bisherigen HAOS-Store-Katalog übernommen.
- Die portable Sicherung berücksichtigt die neue Präsentationstabelle; ältere Agentenarchive bleiben anhand ihrer Migrationen lesbar. Ein Restore setzt alte Haltegesten zurück und erhält bestehende Lösch-Tombstones.
- Dauerhaft geöffnete TAU-Ansichten blockieren keine Sicherung mehr; der Ereignisstream schützt nur seine einzelnen Lesezugriffe. Importierte Ereignis-IDs werden bei der nächsten Ausführung nicht wiederverwendet.
- Die DEV-Browserprüfung kontrolliert die volle TAU-Menüzeile über der Chatsuche und prüft den tatsächlichen Ereignisstream.

## 0.5.19

- Der TAU-Einstieg befindet sich als eigene volle Menüzeile in der linken Seitenleiste direkt oberhalb der Chatsuche.
- Der separate TAU-Kopfzeilenbutton wurde entfernt; Menü öffnen, neuer Chat und Zurück bleiben in ihrer bisherigen Kopfzeile.

## 0.5.18

- TAU Remote und die TRC-TAU-Ansicht teilen jetzt einen authentifizierten Live-Präsentationsstream für Belohnung, Wissenseingang, Verlust und Erholung.
- Verlustgesten starten serverseitig sofort; bestätigte Löschungen verstärken den sichtbaren Zustand und veraltete Loslassmeldungen beenden keine neuere Geste.
- Optionales HA-Skript `tau_voice_script` erhält TAUs Reaktion als Variable `message`; das Skript bestimmt Piper/Voice Incubator und den Ziel-Lautsprecher.

## 0.5.17

- TAU Remote nutzt jetzt die vorhandene TRC-AI-Admin-API für einen dauerhaft protokollierten Belohnungsklick.
- Die Fernbedienung ist auf zwei Haltebuttons reduziert: Belohnen und Bestrafen. Die rote Aktion löscht pro drei Sekunden einen Reward-Wissen-Eintrag.

## 0.5.16

- TAU Remote wird ausschließlich im eigenständigen Repository `https://github.com/firebreakHD/TAU-Remote` angeboten und unabhängig aktualisiert.
- Der doppelte TAU-Remote-Eintrag, sein Proxy-Code und sein Image-Build wurden aus dem TRC-AI-DEV-Repository entfernt.
- Die TRC-TAU-Ansicht und kleine Chat-Dreiecke zeigen bestätigte Wissenszugänge und -löschungen als simulierte Zustandsreaktion mit kurzer Textmeldung.

## 0.5.15

- Das kleine TAU-Dreieck und die eigenständige Visualansicht reagieren auf neu gewährtes oder gelöschtes Belohnungswissen mit grüner beziehungsweise roter Animation.
- Die Chatoberfläche zeigt bei diesen Backendereignissen eine kurze textliche Rückmeldung. Der Zustand ist ausdrücklich simuliert; es werden keine Behauptungen über echtes Empfinden dargestellt.
- Die Anzeige liest ausschließlich bestätigte TAU-Ereignisse aus der bestehenden Admin-API und prüft sie höchstens alle 30 Sekunden, solange die Oberfläche sichtbar ist.

## 0.5.14

- Browser-Zoom ist in der TRC-Oberfläche deaktiviert. Künftige KI-Zeichnungen und andere Visualisierungen können mit `data-zoom-surface` eigene Zoomgesten bereitstellen.
- Kopfzeile, Seitenmenü, Chat-Eingabe und Dialoge berücksichtigen iPhone-Safe-Areas; Schaltflächen haben einheitliche Mindesthöhe und dürfen ihre Beschriftung umbrechen.

## 0.5.13

- TAU Remote wird als eigenständiges Home-Assistant-Add-on mit eigenem GHCR-Image veröffentlicht. Das bisherige gemeinsame Image mit TRC-AI DEV entfällt.
- Der Store-Eintrag erhält eine reguläre Add-on-Version und bleibt im DEV-Repository neben TRC-AI DEV installierbar.
- Repository-Prüfungen stellen sicher, dass TAU Remote und TRC-AI DEV getrennte Container-Images verwenden.

## 0.5.12

- Der TAU-Knopf befindet sich in der Kopfzeile des geöffneten Seitenmenüs, direkt über der Chatsuche. Im geschlossenen Chat erscheint er nicht.
- Die TAU-Ansicht bleibt von Chatverläufen getrennt; die große Geometrie erscheint ausschließlich dort.
- Browserregressionen prüfen die Sichtbarkeit im geöffneten Menü auf Desktop und Mobilgeräten.

## 0.5.11

- Der Chat öffnet sich nach der Anmeldung wieder direkt im bisherigen Layout. Die zusätzliche Seiten-Schnellleiste und der TAU-Kopfknopf sind entfernt.
- Die separate, animierte TAU-Ansicht ist als eigener Eintrag im Seitenmenü erreichbar und bleibt von den Chats getrennt.
- TAU erscheint in normalen Chatantworten nur noch als kleines Dreiecks-Symbol seitlich neben der Nachricht; die große Geometrie liegt ausschließlich auf der separaten TAU-Seite.
- Browserregressionen prüfen Anmeldung, Menüpfad, Rückkehr zum Chat und das kompakte TAU-Nachrichtensymbol auf Desktop und Mobilgeräten.

## 0.5.10

- Ein dauerhaft sichtbarer TAU-Kopfknopf öffnet eine eigene TAU-Ansicht mit animiertem Dreieck und aktuellem Chatstatus. Die Darstellung ist von Chat und Verwaltung getrennt.
- Auf Mobilgeräten bleibt eine Schnellnavigation für Chat, Briefing, Dokumente und TAU-Steuerung direkt unter der Kopfzeile sichtbar; sie erfordert kein vorheriges Öffnen oder Wischen des Verlaufsmenüs.
- Der Browsercheck prüft Kopfzeile und Schnellnavigation direkt nach der Anmeldung sowie den Wechsel zwischen Chat und der eigenständigen TAU-Ansicht.

## 0.5.9

- TAUs Visual bleibt im Chatverlauf in einer eigenen Zeile oberhalb der Nachrichten. Die bisherige Sticky-Positionierung mit negativem Abstand, die Nachrichten auf Mobilgeräten überdecken konnte, wurde entfernt.
- Der DEV-Browsercheck prüft den Abstand zwischen TAU und erster Nachricht auf Desktop und Mobilgerät und speichert Prüfbilder.

## 0.5.8

- Das separate Add-on **TAU Remote** steht als mobile Steuerungsoberfläche mit eigenem Ingress, eigener Konfiguration und unabhängigem, namensraumgeschütztem Image-Tag bereit.
- Die Fernbedienung verbindet sich serverseitig authentifiziert mit TRC-AI. Der administrative Backend-Token wird nicht an den Browser ausgeliefert.
- Veraltete Add-on-Startadresse und Formularzugriff werden konfigurierbar gehalten; TAU-Zustand, Reward-Wissen, Betriebsmodi, Aufgaben, Ereignisse und echte TRC-Systemwerte stammen aus der bestehenden API.

## 0.5.7

- Neue responsive Admin-Seite „TAU Steuerung“ für Reward-Wissen, simulierten Zustand, Autonomie-/Dream-Schalter, Aufgaben, Ereignisse und reale Systemressourcen.
- Belohnungswissen wird im Admin-Bereich hinzugefügt, gesucht und mit Bestätigung gelöscht. Der Inhalt wird physisch aus PostgreSQL entfernt; ein content-freier Tombstone bleibt für Restore-Schutz und Audit erhalten.
- Backup-Wiederherstellung entfernt Inhalte, deren Tombstones seit dem Backup bestehen. Alte soft-gelöschte Reward-Einträge werden bei Migration 008 bereinigt.
- Die Oberfläche kennzeichnet ausdrücklich, dass Reward-Wissen noch nicht automatisch in TAUs Antwortkontext einfließt und dass ein separates TAU Remote Add-on noch fehlt.

## 0.5.6

- Während TAU denkt oder ein Werkzeug ausführt, wird kein zusätzlicher Platzhaltertext im Antwortverlauf angezeigt. Der Status erscheint nur an der visuellen Anzeige.
- JARVIS- und FRIDAY-Oberflächen behalten ihr bisheriges Chat-Emblem; die TAU-Geometrie erscheint nur bei aktivem TAU-Profil.

## 0.5.5

- TAU erhält beim Öffnen des Chats eine animierte, geometrische Dreiecksvisualisierung mit Innenlinien, wanderndem Licht und Statusreaktionen für Bereitschaft, Denken, Werkzeuge und Fehler.
- Die Visualisierung bleibt während eines Chats als kompakte Anzeige sichtbar. Der feste TAU-Profilname und der TAU-Auswahlknopf am unteren Rand entfallen; dort bleiben nur die Wissensmodi.
- Die Animation respektiert reduzierte Bewegung und wird auf Mobilgeräten verkleinert.

## 0.5.4

- DEV verwendet ausschließlich TAU als festes Assistenzprofil; JARVIS und FRIDAY sind dort nicht auswählbar und werden von neuen API-Aufrufen abgelehnt.
- JARVIS- und FRIDAY-Verläufe bleiben erhalten und lesbar. Historische Chats dieser Profile sind in DEV schreibgeschützt.
- Profilverwaltung, Erinnerungsbereiche, Routing-Test und neue Chats richten sich nach den tatsächlich aktiven Profilen.

## 0.5.3

- TAU ist als optionales drittes Profil verfügbar. Bestehende JARVIS- und FRIDAY-Profile bleiben erhalten.
- Persistente TAU-Grundlage für Motivation, simulierten Zustand, Reward-Wissen, Lösch-Tombstones, adaptive Strategiestatistik, Skills und Ressourcenproben.
- Admin-API für TAU-Zustand, Reward-Wissen sowie Autonomie- und Dream-Mode-Schalter.
- Decoder-Build nutzt einen aktuellen Node-Builder; optionale Build-CA wird ausschließlich als BuildKit-Secret eingebunden.

## 0.5.2

- Verwaltung mit eigenem Layout, neuer Farbgebung und separatem Scrollbereich für Integrationsliste und Detail. Der Systemstatus steht in der Systemübersicht.
- Mobiler Chat mit einer kompakteren Eingabe und Schnellwahl für FRIDAY, Allgemeines Wissen und Internes Wissen.
- Webchat und Ollama-Generierung haben getrennte, konfigurierbare Zeitbudgets. HTTP 500, fehlende Modelle, Verbindungsfehler und Zeitlimits werden getrennt angezeigt.
- Der Standardmodus prüft passende lokale Belege. Ausdrückliche Obsidian-Suchen bleiben auf Vaults beschränkt. Dateinamen und Pfade ergänzen Volltext und Vektorsuche.
- Obsidian unterscheidet leere Indexzähler von einem nicht erreichbaren Index. Bei Exportfehlern zeigt die Diagnose eine Fehlerklasse und gegebenenfalls den Exit-Code.

## 0.5.1

- Neuer Integrationskatalog mit Statusübersicht, gemeinsamer Detailansicht und eigener Navigation für Smartphones.
- Ein Einstieg für Obsidian mit Vaults, LiveSync, Filtern, Berechtigungen und Diagnose. Gespeicherte allgemeine CouchDB- und Obsidian-Profile sind in der Diagnose erreichbar.
- Nextcloud und Talk sowie die Briefing-Webhooks sind jeweils in ihrer Integration zusammengefasst. Die vorhandenen Verbindungsassistenten und Zugangsdaten werden weiterverwendet.

## 0.4.0

- Einheitliche Einrichtungsdialoge für Obsidian, Dienstverbindungen, Backups, Zeitpläne und die Wiederherstellung zwischen Stable und DEV.
- Obsidian per LiveSync-Setup-URI oder manuell einrichten. Verbindung, Ordnerfilter, private Bereiche, Indexierung und Synchronisation sind vor dem Speichern sichtbar.
- Vault-Status, Einstellungen und weitere Vault-Aktionen sind getrennt erreichbar. Der allgemeine CouchDB-Test ist unabhängig vom jeweiligen Vault-Status.
- Bei strukturierten Marktdaten können fehlende Quellenmarken in der Modellantwort durch die belegte Ausgabe des Markt-Tools ersetzt werden. Ungültige Quellenmarken bleiben gesperrt.
