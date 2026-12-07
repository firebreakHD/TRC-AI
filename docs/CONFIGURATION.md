# Konfiguration

| Einstellung | Ort | Format |
| --- | --- | --- |
| `admin_token` | HAOS-Optionen | Zufallswert mit 32–128 Zeichen aus `A–Z a–z 0–9 _ -`, Neustart erforderlich |
| `workflow_token` | HAOS-Optionen | Separater Zufallswert im selben Format, leer deaktiviert den Import, Neustart erforderlich |
| Port | HAOS-Netzwerk | Optionaler Host-Port zu Container-Port 8099 |
| Aktualisierungsintervall | Control Center → System | 5 bis 120 Sekunden, Standard 15 |

Das Backend liefert das versionierte Einstellungsschema an die Oberfläche. Bei Speicherung wird eine validierte Datei atomar ausgetauscht. Bei einer bereits beschädigten Datei liefert das Control Center validierte Standardwerte. Die Datei bleibt bis zur nächsten gültigen Speicherung für die Diagnose erhalten.

Ressourcenstatus und eigentliche Limits sind getrennt. PostgreSQL läuft mit 64 MiB Shared Buffers und maximal 20 Verbindungen. Linux-Systemspeicher, Systemlast und sichtbare logische CPUs stellen keine zugesicherte Container-Kapazität dar.

Native Netzwerkoptionen, Dienstprofile und Proxy-Konfiguration siehe [Netzwerk und Integrationen](NETWORK.md).

## Modellkandidat in der DEV-Planung

In Phase B prüfte die gemeinsame Engine `qwen3:4b-instruct` mit einem nativen Tool Call auf einem lokalen Ollama-Dienst. Die belegte Testantwort dauerte 22,048 Sekunden auf dem Cloud-Rechner. Der Ollama-Modellblob dieser Variante hat rund 2,50 GB. Für den Fujitsu und komplexe Dokumente gibt es noch keinen Vergleichswert.

**PrismML Ternary Bonsai 2.5 27B** basiert laut Modellkarte auf Qwen3.8-27B, hat 27,36 Milliarden Parameter, Hybrid Attention und Apache-2.0-Lizenz. Der Hersteller nennt 5,93 GB für die dichte ternäre Packung. Der veröffentlichte PTQ1_0-GGUF-Download hat rund **5,99 GB**, PQ2_0 **7,25 GB** und Q2_0 **7,67 GB** (jeweils dezimal, ohne MTP). Es gibt getrennte MTP- und Vision-Dateien sowie ein MLX-Format für Apple. Modellgewichte sind nur ein Teil des RAM-Bedarfs. Kontext, KV-Cache, Laufzeitpuffer, Parallelität und andere HAOS-Dienste kommen hinzu. [Modellkarte](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF) · [Dateigrößen](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/tree/main)

Für die Intel-CPU ist **Q2_0 mit llama.cpp ab b11556** der dokumentierte Kandidat. PTQ1_0 und PQ2_0 benötigen laut PrismML den passenden Fork. Älteres llama.cpp kann Q2_0 laden und falsche Ausgaben erzeugen. Das Laden allein ist daher kein Kompatibilitätsnachweis für Ollama. Laufzeitrevision, deutsche Antwortqualität, dokumentbezogene Fragen, Tool Calling, mehrstufige Planung und Coding müssen praktisch geprüft werden. PrismML berichtet eigene Tool-Calling- und Coding-Benchmarks. Diese sind keine Messungen auf dem Fujitsu. [PrismML-Demo](https://github.com/PrismML-Eng/Bonsai-demo) · [llama.cpp b11556](https://github.com/ggml-org/llama.cpp/releases/tag/b11556)

Ollama bleibt der funktionierende Pfad. Der Entwicklungsplan sieht einen gemeinsamen Providervertrag für Ollama und lokale OpenAI-kompatible Endpunkte vor. Für die spätere Gegenprobe dieselben deutschen Aufgaben und Tools verwenden, zuerst 4.096 Kontext und einen Slot. Getrennt messen: Kaltstart, Zeit bis zur ersten Ausgabe, Gesamtzeit, CPU, Spitzen-RSS und KV-Cache. Die Build-Umgebung hatte für die kleinste passende GGUF-Datei keinen ausreichenden freien Speicher. Bonsai wurde in diesem Schritt anhand der Herstellerdaten untersucht und noch nicht ausgeführt.

## Daily Briefing in TRC-AI DEV 0.2.1

Öffne **TRC AI DEV → Daily Briefing** als Home-Assistant-Administrator oder mit dem DEV-Admin-Token. Die Ansichten verwenden die Uhrzeit des Browsers. Kalender, Aufgaben, Mail-Metadaten, Nachrichten, Berichte und Kurse kommen aus den vorhandenen n8n-Importen in die Datenbank der DEV-App. Richte dafür die bereits vorgesehenen Import-Workflows einer Testquelle auf die DEV-API mit eigenem Workflow-Token aus. **Aktualisieren** liest den aktuellen Datenbankstand. Der Knopf startet keine n8n-Synchronisation. Obsidian-Projektdateien kommen aus dem bestehenden Index des gemeinsamen Ordners `Gemeinsam/Projekte`. Für Zusammenfassung und Antwortvorschläge ist ein funktionsfähiges Ollama-Profil erforderlich. Antwortvorschläge verwenden den importierten Auszug.

„Stand“ und „Veraltet“ beziehen sich auf den letzten gespeicherten Datensatz des Bereichs. Fehlen Datensätze, unterscheidet die Oberfläche nach Einrichtung der n8n-Verbindung zwischen „Quelle nicht verbunden“ und „Import noch ausstehend“. Leere Trefferlisten und Fehler beim Abruf werden getrennt angezeigt. Die vorhandene Importschnittstelle liefert keine vollständigen Zustandsmeldungen einzelner Anbieter über leere oder fehlgeschlagene Läufe.

### Optionaler Gmail-Volltext und bestätigter Versand

Die Inbox funktioniert mit importierten Metadaten ohne externen Lese- oder Versanddienst. Volltextabruf und Versand bleiben bis zur gesonderten Einrichtung deaktiviert. Richte in n8n zwei getrennte POST-Webhooks mit Header-Authentifizierung ein und hinterlege ihre vollständigen internen URLs unter **Verwaltung → Netzwerk und Integrationen** in der DEV-App. Wähle **Bearer** und verwende für jeden Webhook ein eigenes Geheimnis. Verwende HTTPS für netzübergreifende Verbindungen und bei Bedarf die konfigurierte CA.

| Dienst | Anfrage von TRC an n8n | Antwort des n8n-Webhooks mit HTTP 200 |
| --- | --- | --- |
| Gmail-Volltext (`briefing-mail-read`) | `{source,messageId,confirm:true}`. Prüfe, dass `source` zur explizit konfigurierten Test-Mailbox gehört. Rufe den vorhandenen `gmail-message`-Workflow mit `messageId` und `confirm` auf. | `{source,messageId,text}`. Gib `source` aus dem geprüften Routing, `messageId` aus `id` und `text` aus dem Ergebnis von `gmail-message` zurück. |
| Gmail-Versand (`briefing-mail`) | `{action:"send",confirm:true,requestId,to,subject,text}`. Übergib diese Werte unverändert an den vorhandenen `gmail-write`-Workflow und verwende dessen freigegebene Empfänger und separate Schreibberechtigung. | `{requestId,status}`. Übernimm die ID des authentifizierten Aufrufs. Verwende `sent` oder `rejected` nur bei eindeutig protokolliertem Ergebnis des Workflows. Verwende bei einem mehrdeutigen Ergebnis `uncertain`. |

Ein Entwurf wird vor der Freigabe mit Empfänger, Betreff und Text angezeigt. TRC sperrt die bestätigte Revision für weitere Versandversuche, protokolliert den Rückgabestatus und wiederholt unklare Aktionen nicht automatisch. **Erledigt** in der Inbox ist eine persönliche Markierung in TRC. Teste Gmail-Versand zuerst mit einer getrennten Test-Mailbox und einer eigenen freigegebenen Empfängeradresse. Bestehende Workspace-Freigaben für mögliche Obsidian-Schreibpfade gelten separat. [n8n-Workflows](N8N_INTEGRATION.md) · [Installation und Ingress](INSTALLATION.md)

## Geführte Einrichtung in DEV 0.4.0

- Unter **Verwaltung → Netzwerk und Integrationen** wählst du einen Dienst und öffnest **Einrichtung starten**. Teste Adressen und Zugangsdaten vor dem Speichern. Bei Home Assistant verwende die von TRC erreichbare Basisadresse und die freigegebenen Zugangsdaten. Assist-Freigaben und Pipelines werden weiterhin in Home Assistant verwaltet.
- Unter **Obsidian LiveSync → Vault einrichten** wählst du Setup-URI oder manuelle Verbindung. Eine erfolgreiche Verbindung bestätigt CouchDB, Anmeldung und Datenbank. Die Entschlüsselung, der Abgleich und die Indexierung haben eigene Statusanzeigen.
- Im Obsidian-Dialog legst du Ein- und Ausschlussmuster, Dokumentarten, Indexierung und Sync-Verhalten vor der ersten Übernahme fest. Für Ordner namens `Privat` gilt eine eigene Freigabe. Ausschlussmuster haben auch nach dieser Freigabe Vorrang.
- **Verwaltung → Backup & Wiederherstellung** verwendet denselben Dialog für Export, Zeitplan, Prüfung und Übernahme zwischen Kanälen. [Backup und Wiederherstellung](BACKUP_RESTORE.md)

## Integrationskatalog in DEV 0.5.0

Öffne **Verwaltung → Netzwerk und Integrationen** und wähle den Dienst aus der Liste. Verbindungsstatus und Aktivierung werden getrennt angezeigt. Ein noch ungetestetes Profil erhält erst nach erfolgreicher Prüfung den Status „Verbunden“.

**Obsidian** bündelt Vaults, Verbindungsassistent, Synchronisation und Diagnose. Falls vorher ein allgemeines CouchDB- oder Obsidian-Profil gespeichert war, findest du es unter **Diagnose und erweiterte Einstellungen → Gespeicherte Serverprofile**. Der Test eines Serverprofils ändert den Vault-Status nicht. Nextcloud und Talk verwenden eigene Profile innerhalb von Nextcloud. Die Lese- und Versand-Webhooks erscheinen gemeinsam unter Daily Briefing.
