# TRC AI mit Home Assistant Assist

Voraussetzung für die Custom Integration ist Home Assistant Core 2026.11. Für das Update zuerst TRC-AI und anschließend die Conversation Custom Integration aktualisieren. Der HAOS-App-Store liefert das TRC-AI-Update für amd64 über den bestehenden Repository-Kanal.

## TRC-AI aktualisieren

1. In Home Assistant ein Backup der TRC-AI-App anlegen.
2. Bei einer vorhandenen Installation den Repository-Eintrag behalten. Unter **Einstellungen → Apps → TRC-AI** auf **Aktualisieren** klicken und auf den Start warten.
3. Für eine Neuinstallation im App-Store bei Bedarf `https://github.com/firebreakHD/TRC-AI#codex/backend-integration` als Repository hinzufügen. Das Archiv `trc-ai-haos-amd64.zip` enthält alternativ den Quellordner `trc_ai` für eine lokale Installation.
4. In der App-Konfiguration einen gültigen `chat_token` setzen oder den vorhandenen verwenden. Bei einer Änderung TRC-AI neu starten. Das Workflow-Token bleibt für n8n vorgesehen.

Aktualisieren übernimmt das bestehende Add-on-Datenverzeichnis mit Chatverläufen, PostgreSQL, Qdrant, Dokumenten, Konfiguration und Tokens. Die Home-Assistant-Sitzung für den TRC-Webchat funktioniert weiterhin per Ingress. Assist verwendet seinen Chat-Token für Serveranfragen.

## Custom Integration installieren

1. Das GitHub-Archiv `trc-ai-ha-conversation.zip` entpacken. Den Ordner `custom_components/trc_conversation` in den Home-Assistant-Konfigurationsordner kopieren. Am Ende sollte die Datei `/config/custom_components/trc_conversation/manifest.json` vorhanden sein. Bereits vorhandene andere Custom Integrations bleiben im selben Ordner.
2. Home Assistant Core neu starten. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **TRC AI Conversation** suchen.
3. Die von Core erreichbare HTTP(S)-Basisadresse des Add-ons und den Chat-Token eingeben. Wenn Core den internen Add-on-Hostnamen auflösen und erreichen kann, ist der interne Port `8099` nutzbar. Alternativ unter **Apps → TRC-AI → Netzwerk** einen freien Host-Port zuordnen und die Home-Assistant-Adresse mit diesem Port verwenden. Den Host-Port nur im vertrauenswürdigen Netz freigeben oder eine HTTPS-Proxy-Adresse verwenden. Die Browseradresse des Ingress-Panels ist für die Integration ungeeignet.
4. Das Profil **JARVIS**, **FRIDAY** oder **TRC AI** und den Wissensmodus wählen. Unter **Einstellungen → Sprachassistenten** beim gewünschten Assist-Assistenten den neu registrierten Konversationsagenten auswählen. Spracheingabe und Sprachausgabe können die vorhandene Assist-Pipeline verwenden.
5. In Assist zunächst „Wer bist du?“ fragen. Für einen Kontexttest in derselben Unterhaltung eine Folgefrage stellen. Im TRC-Webchat lässt sich die Unterhaltung ebenfalls öffnen.

Konfiguration und Agentenauswahl liegen in Home Assistant. Eine Aktualisierung ersetzt nur den Integrationsordner und übernimmt den bestehenden Konfigurationseintrag. Assist ordnet identifizierbare Benutzer oder Geräte getrennt ihren TRC-Chats zu. Eine Folgefrage braucht die fortgesetzte Konversations-ID. Die Zuordnung wird bis zu 30 Tage gespeichert. Die Chats selbst bleiben in TRC. Das Entfernen der Custom Integration löscht ihre lokale Zuordnung.

Assist gibt kurze deutsche Antworten aus den von TRC freigegebenen Routen zurück. Bestätigungspflichtige Aktionen können im TRC-Webchat bestätigt werden. Rich Responses sind im Webchat sichtbar.

Unter **Einstellungen → Sprachassistenten** die Sprache auf Deutsch setzen und die vorhandenen lokalen Whisper- und Piper-Entitäten auswählen. Die Stimme bleibt in der jeweiligen Assist-Pipeline konfiguriert. Eine zweite native Pipeline mit dem Home-Assistant-Agenten lässt sich bei einem TRC-Ausfall separat auswählen. Für frühe Audioausgabe müssen Piper, Core und der Wiedergabeclient Streaming unterstützen. [Sprachpipeline und Grenzen](VOICE_STREAMING.md)

## Prüfsummen

`SHA256SUMS` und die Release-Dateien in dasselbe Verzeichnis legen und unter Linux `sha256sum -c SHA256SUMS` ausführen. Unter Windows kann die einzelne Datei mit `Get-FileHash -Algorithm SHA256 <Datei>` geprüft werden.

[Release v0.7.0](https://github.com/firebreakHD/TRC-AI/releases/tag/v0.7.0) · [HAOS-Upgrade](https://github.com/firebreakHD/TRC-AI/blob/v0.7.0/docs/UPGRADE.md)

[Geräte, Assist-Freigaben und geschützte Aktionen](https://github.com/firebreakHD/TRC-AI/blob/v0.7.0/docs/HA_DEVICES.md)
