# Änderungsverlauf

## 0.5.0

- Nativer Home-Assistant-Assist-Agent für TRC AI mit JARVIS, FRIDAY oder dem allgemeinen Profil.
- Separate Chat-Zugangsdaten, Sitzungszuordnung und getrennte Release-Pakete für Add-on und Custom Integration.

## 0.4.0

- Chat-Antworten mit Kurskarten, lokalen Diagrammen, Statusanzeigen, Nachrichten und typisierten Berichtskomponenten.
- Kursverläufe auf Abruf aus den vorhandenen PostgreSQL-Daten. Vergleich und Veränderung werden aus gespeicherten Werten berechnet.
- Opt-in für importierte Termine und Aufgaben je Assistent. Bisherige Chats und Home-Assistant-Anmeldung bleiben nutzbar.

## 0.3.3

- TRC Intelligence übernimmt die Admin-Sitzung aus Home Assistant Ingress mit Supervisor 2026.11 oder neuer.
- Chat und Seitenleiste nutzen auf dem Desktop die volle Höhe des eingebetteten Rahmens.
- Direkte TRC-Zugänge und n8n verwenden weiterhin ihre separaten Tokens.

## 0.3.2

- Zentraler Chat mit sichtbarer Auswahl zwischen „Alle“ und „Nur internes Wissen“.
- Automatische Suche nach passenden internen Belegen und kombinierte Antworten aus Wissensindex und strukturierten Daten.
- Der interne Modus zeigt ausschließlich serverseitig geprüfte Zitate. Bestehende Chats, Quellen und Anhänge bleiben erhalten.

## 0.3.1

- Überarbeitete Chat-Oberfläche mit einer Werkzeugleiste für Verlauf und neue Chats.
- Mobiler Verlauf mit Wischgeste, abgedunkeltem Hintergrund und kompakter Verwaltung.
- Gemeinsame Auswahl für Assistent und Anfrage-Modus sowie ein klarer Einstieg vom Dokument zum Chat.

## 0.3.0

- Chat, Assistentenprofile, Dokumentanhänge und kontrolliertes Anfrage-Routing.
- Integrierte Administration mit getrenntem Chat-Zugang.
- Kompatible Workflow-API und fortbestehende Wissensdatenbank.

## 0.2.0

- Dokumentverarbeitung mit OCR, Word-Struktur über Docling, Excel-Normalisierung, segmentierten Quellen und persistenter Warteschlange.
- Hybride Wissenssuche, Quellenreferenzen, Qdrant-Abgleich und optionale Antworten mit vorhandenen Modellen.
- Kompatible n8n-Import-API mit zusätzlichem Admin-Lesepfad. Korrekte Wiener ISO-Daten im n8n-Generator.

- Native Optionen für getrennte interne und öffentliche Adressen, Proxy-Vertrauen, CA und Timeout.
- Control Center mit persistenten Dienstprofilen und lesenden Verbindungstests.
- Dokumentierte lokale, VPN-, Ingress- und HTTPS-Proxy-Betriebsarten.

## 0.1.0

- amd64-Entwicklungsgrundlage für HAOS mit Control Center und separaten Administrations- und Workflow-Tokens.
- PostgreSQL 18 über einen lokalen Socket, versionierte Migration und persistentes Datenverzeichnis. Qdrant 1.18.0 ist ausschließlich über Loopback erreichbar.
- Versionierte Status- und Workflow-Import-API mit transaktionaler Deduplizierung, Konflikterkennung und OpenAPI-Vertrag.
- Tests für Build, Start, Neustart, Persistenz und kalte Rücksicherung beider Datenbanken im Docker-Container.
