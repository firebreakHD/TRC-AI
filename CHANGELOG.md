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

- TRC Intelligence mit Chatverlauf, Bedienung auf Mobilgeräten, Quellen und integrierter Administration.
- Auswahl von JARVIS, FRIDAY und allgemeinem Assistenten. Getrenntes Chat-Token.
- Kontrolliertes Routing für Ollama, Wissensdatenbank, strukturierte Importdaten, Home Assistant und optionale n8n-/Hermes-Aufrufe.
- Private Chat-Anhänge und gezielt dauerhaft indexierte Dokumente.
- Native Bearer-Authentifizierung für neue n8n-Workflow-Vorlagen.

[Frühere Add-on-Stände](trc_ai/CHANGELOG.md)
