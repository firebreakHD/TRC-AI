# TRC-AI 0.3.3

Öffne TRC Intelligence über die Home-Assistant-Seitenleiste. Mit Home Assistant Supervisor 2026.11 oder neuer übernimmt TRC-AI die bestehende Admin-Anmeldung automatisch.

Für n8n bleibt das getrennte `workflow_token` erforderlich. Für den direkten Zugriff per LAN oder Reverse Proxy kannst du `admin_token` oder `chat_token` setzen. Verwende je einen eigenen zufälligen Wert mit 32–128 Zeichen aus Buchstaben, Ziffern, Unterstrich und Bindestrich. Änderungen an Tokens werden beim Neustart übernommen. Der direkte Netzwerkport ist standardmäßig deaktiviert. Für einen externen n8n-Zugriff den Port nur in einem vertrauenswürdigen Dienstnetz oder hinter einem HTTPS-Reverse-Proxy aktivieren.

Home Assistant erstellt ein kaltes Add-on-Backup und stoppt TRC-AI während der Sicherung. PostgreSQL und Qdrant liegen unter `/data/postgresql` und `/data/qdrant`. Die Chat-Datenbank liegt unter `/data/config/intelligence.sqlite3`.

Konfiguration von LAN, VPN, Ingress, Reverse Proxy und Dienstprofilen siehe [Netzwerk und Integrationen](https://github.com/firebreakHD/TRC-AI/blob/v0.3.3/docs/NETWORK.md).

Im Control Center das vorhandene Ollama unter **Netzwerk und Integrationen** hinterlegen. Das Modell bge-m3 muss für die Indexierung erreichbar sein. Eine Datei unter **Dokumente** hochladen und nach der Indexierung im zentralen Chat mit **Nur internes Wissen** abfragen. 8099 ist der interne Port. Für LAN-Zugriff optional einen freien HAOS-Host-Port wählen.
