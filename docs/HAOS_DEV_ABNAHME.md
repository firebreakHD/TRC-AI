# HAOS-Abnahme für DEV 0.5.2

1. In Home Assistant unter **Einstellungen → System → Backups** ein Sicherungsbackup erstellen, das **TRC-AI DEV** einschließt. Optional zusätzlich in TRC über **Verwaltung → Backup & Wiederherstellung** exportieren. Passwort und Datei sicher verwahren.
2. Unter **Einstellungen → Apps → TRC-AI DEV** den Store bei Bedarf neu laden und DEV aktualisieren. Der bisherige Katalog und die vorhandene App-ID dienen weiter als Updatepfad.
3. In **TRC AI DEV → Verwaltung → Routing und Assistenten → Kontext und Zeitbudgets** die Werte prüfen. **Ollama · Zeit pro Generierung** hat standardmäßig 180 Sekunden und **Webchat · Gesamtbudget** 300. Der konfigurierte Ollama-Host steht unter **Verwaltung → Netzwerk und Integrationen → Ollama**. Für diese Prüfung sind keine Änderungen am Ollama-Dienst vorgesehen.
4. Unter **Verwaltung → Netzwerk und Integrationen → Obsidian** zuerst erfolgreichen Abgleich und Indexanzahl prüfen. Die bestehende Auswahl zugelassener Notizen kontrollieren. Danach im Chat zuerst eine persönliche Frage mit Allgemeinem Wissen und anschließend eine ausdrückliche Obsidian-Suche stellen. Erwartet werden Beleg und Dateiname. Einen synthetischen Testwert in einer freigegebenen Notiz ändern. Nach Abgleich und Indexierung im vorhandenen und in einem neuen Chat erneut fragen.
5. Die Integrationsliste bei kurzer Fensterhöhe unabhängig von der Detailansicht bis **TRC-AI** scrollen. Am Smartphone links **FRIDAY**, mittig **Allgemeines Wissen** und rechts **Internes Wissen** prüfen. Eine längere Webchat-Anfrage starten und abbrechen.
6. Bei einem Fehler Zeitpunkt, angezeigte Fehlerklasse, Vault-Status und den jeweiligen Testschritt festhalten. Keine privaten Notizen, Zugangsdaten oder Setup-URIs mit Logs weitergeben.

## Advanced SSH

Installierte Apps und ihre tatsächlichen Slugs anzeigen. In der Ausgabe ist `trc_ai_next` Teil des DEV-Slugs.

```sh
ha apps
```

Versionsstand und Zustand der installierten DEV-App ausgeben.

```sh
ha apps info "$(ha apps --raw-json | jq -er '.data.addons[] | select(.slug | endswith("_trc_ai_next")) | .slug')"
```

DEV-Log öffnen. Achte beim Test auf den Zeitpunkt und den Fehlercode.

```sh
ha apps logs "$(ha apps --raw-json | jq -er '.data.addons[] | select(.slug | endswith("_trc_ai_next")) | .slug')"
```

Falls deine CLI einen älteren Supervisor verwendet, zeigt `ha --help` die verfügbaren Befehle. Die UI bietet dieselben App-Informationen und Logs.

## Rückweg

Über **Einstellungen → System → Backups** die vor dem Update erstellte Sicherung öffnen und ausschließlich **TRC-AI DEV** zur Wiederherstellung auswählen. Danach DEV starten und im eigenen Ingress prüfen. Ist die alte Version verfügbar, muss der portable Export nur bei Bedarf in der passenden DEV-Version importiert werden. Die App vor dem Rückweg nicht deinstallieren.
