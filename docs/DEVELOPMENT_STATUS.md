# Entwicklungsstand und Fortsetzung

Der aktuelle Stand für DEV 0.5.20 und TAU Remote 0.1.15 wird in der [zentralen Entwicklungsübersicht](../DEVELOPMENT_STATUS.md) gepflegt. Die folgenden Abschnitte halten frühere Entwicklungsschritte fest.

Version 0.2.0 führt das 0.1.0-Fundament, die Netzwerk-Erweiterung aus PR #3 und das n8n-Paket aus PR #4 in einem Backend-Entwicklungsbranch zusammen. Ein amd64-Add-on enthält Gateway, PostgreSQL, den Qdrant-Index und den lokalen Worker mit OCR und Docling. Status- und Schreibvertrag für n8n bleiben kompatibel. Lokale Dokumente und Uploads können indexiert und mit Quellen durchsucht werden.

Nächster Schritt ist ein Test auf einer separaten HAOS-Instanz oder in einem vorab gesicherten Testfenster am Fujitsu. Admin-Ingress, die interne Ollama-Route mit BGE-M3 und einem bestehenden Antwortmodell sowie die Rücksicherung über den Supervisor prüfen. Die n8n-Installation des Betreibers umfasst nach dessen Bericht Version 2.47.3, 53 Workflows, sechs Data Tables und 21 manuelle Fachtests. Die Generator-Korrektur für ISO-Daten lässt sich bei einem späteren Paketupdate gezielt übernehmen.

Danach Nextcloud-Dateiquellen und lokal synchronisierte Obsidian-Vaults mit eigenen Zugangsregeln anbinden. JARVIS und FRIDAY sind als spätere Assistentenprofile vorbereitet. Beeper folgt nach der Abnahme der übrigen Integrationen.

[Testbericht](TEST_REPORT.md) · [Offene Punkte](OPEN_ISSUES.md)

0.3.0 erweitert das veröffentlichte Backend um Chat, Assistenten, Chat-Anhänge, Routing und die gemeinsame Oberfläche. Der nächste Integrationsschritt ist die Abnahme mit dem vorhandenen Ollama und Home Assistant auf dem Fujitsu. Danach folgen die geplanten externen Dokumentquellen und Sprachkanäle.

0.3.1 bündelt die Chat-Navigation in einer Kopfzeile. Auf Smartphones öffnet eine Wischgeste nach rechts am linken Rand den Verlauf. Eine Wischgeste im Verlauf nach links schließt ihn. Nächster Schritt ist die Kontrolle der Gesten und der Bildschirmtastatur in der Home-Assistant-App am iPhone.

0.3.2 führt Wissensabfragen im zentralen Chat zusammen. Der nächste Vor-Ort-Test ist eine kombinierte Frage zu einem bekannten Dokument und einem vorhandenen n8n-Datensatz auf dem Fujitsu.

0.3.3 übernimmt die Home-Assistant-Admin-Sitzung über Ingress und füllt den Desktop-Rahmen. Der nächste Vor-Ort-Test prüft automatisches Öffnen, erneutes Laden und die Rahmenhöhe in Home Assistant am PC und am iPhone.

0.4.0 speichert und rendert strukturierte Antworten. Nächster Vor-Ort-Test sind vorhandene Kursfeeds, freigegebene Sensoren und tatsächlich aufgezeichnete Home-Assistant-Historie.

0.5.0 bietet einen optionalen nativen Assist-Agenten. Nächster Vor-Ort-Test ist eine Unterhaltung über die laufende HAOS-Installation und die vorhandene Sprachpipeline.

0.6.0 ergänzt Ollama-Streaming im Chat, native Assist-Deltas und deutsche Sprachaufbereitung. Nächster Vor-Ort-Test ist der Zeitpunkt der ersten hörbaren Antwort mit den installierten Whisper- und Piper-Diensten auf dem Fujitsu.

0.7.0 bindet mehrere CouchDB-LiveSync-Vaults an den vorhandenen RAG-Index an. Der nächste Vor-Ort-Test verwendet einen echten Obsidian-Vault auf dem Fujitsu und prüft dessen Verschlüsselungsprofil sowie den Speicherbedarf.

## Phase B im Entwicklungsbranch

Der aktuelle Entwicklungsstand, die implementierten Ausführungspfade, Tests und die nächste Phase werden in der [V3-Übersicht](../DEVELOPMENT_STATUS.md) gepflegt.

## Portables TRC-Backup

Format 1, Admin-Oberfläche und wiederaufnehmbare Wiederherstellung liegen auf den getrennten Kanälen. Die Stable-Auslieferung benötigt die PR-Freigabe.
