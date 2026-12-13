# TAU Remote einrichten

TAU Remote ist die separate Admin-Fernbedienung für eine vorhandene TRC-AI-DEV-Installation. Es startet keine zweite KI und speichert keine eigenen Wissenseinträge.

1. Installiere und starte **TRC-AI DEV**.
2. Installiere **TAU Remote** aus demselben Add-on-Repository.
3. Öffne in Home Assistant die Konfiguration von TAU Remote. Trage bei `trc_ai_admin_token` denselben Admin-Token ein, der bei TRC-AI DEV unter `admin_token` steht. Der Token bleibt auf dem Server und wird nie an den Browser gesendet.
4. `trc_ai_url` ist standardmäßig `http://addon_trc_ai_next:8099`. Falls TRC-AI unter dieser Adresse nicht erreichbar ist, verwende die von deiner Installation konfigurierte interne URL oder einen vertrauenswürdigen HTTPS-Reverse-Proxy.
5. Speichere die Einstellungen, starte TAU Remote neu und öffne es über den Eintrag **TAU Remote** in der Home-Assistant-Seitenleiste.

Auf dem iPhone kannst du die geöffnete Remote-Seite in Safari über **Teilen → Zum Home-Bildschirm** installieren. Home Assistant muss für den Fernzugriff wie üblich authentifiziert und über HTTPS erreichbar sein.

Die Fernbedienung zeigt den tatsächlich gespeicherten simulierten Zustand, Motivation, Belohnungswissen, laufende TRC-AI-Aufgaben, Ereignisse und vom Backend gelieferte Ressourcenwerte. Sie unterstützt Wissen hinzufügen und nach Bestätigung löschen, Autonomie pausieren/fortsetzen, Dream-Mode-Schalter und Abbruch einer laufenden Aufgabe.

Das aktuelle DEV-Backend bietet noch kein Wissensbudget und keine Bestrafungs-/Punktabzugsfunktion. Der Dream-Mode-Schalter speichert den Zustand; ein Hintergrund-Dream-Worker ist im Backend noch nicht implementiert. Diese Funktionen werden daher nicht als aktiv vorgetäuscht. Weitere Hinweise: [TAU Remote Architektur und Grenzen](../docs/TAU_REMOTE.md).
