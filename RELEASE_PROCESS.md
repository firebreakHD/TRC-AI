# Branches, Store und Releases

| Aufgabe | Quelle |
| --- | --- |
| Gemeinsame Entwicklung | `dev` in `firebreakHD/TRC-AI`. Fortsetzung von Phase B in Commit `540ae02` |
| Aktuelles Stable-Paket | `trc_ai`. Der bestehende dokumentierte Store-Kanal `#codex/backend-integration` liefert `v0.8.0` |
| Neues Store-Angebot im DEV-Stand | `trc_ai_next`, Anzeigename **TRC-AI DEV**, Version `0.5.1`. Eigenes Logo, manueller Start, eigener Ingress |
| Gemeinsamer Store-Katalog | `https://github.com/firebreakHD/TRC-AI#codex/backend-integration` ist für beide Pakete freigegeben. Beide Einträge sind seit Katalogcommit `f7a3a9b` parallel verfügbar |

Der Add-on-Store lädt einen Checkout je Repository-Adresse. Ein Katalog bietet beide Pakete aus demselben Checkout an. Die getrennten Slugs erzeugen dort eigene Supervisor-App-IDs, Daten- und Konfigurationsbereiche, Container und Ingress-Sitzungen. Port 8099 ist in beiden Containern intern, am Host ist keine Portzuordnung vorkonfiguriert. PostgreSQL und Qdrant laufen je Installation lokal. [Supervisor-Katalog](https://github.com/home-assistant/supervisor/blob/2026.11.1/supervisor/store/data.py) · [Datenpfad](https://github.com/home-assistant/supervisor/blob/2026.11.1/supervisor/apps/app.py)

## DEV-Build und gemeinsame Quelle

`trc_ai/` ist die Build-Quelle des Assistenten. `trc_ai_next/` enthält dessen DEV-Store-Metadaten und Grafiken. `tau_remote/` ist ein eigenständiges, nebengeordnetes Home-Assistant-Add-on mit separatem Dockerfile, Store-Manifest und Container-Image. CI validiert alle Store-Einträge, baut beide Images getrennt und veröffentlicht TAU Remote als öffentliches Paket `ghcr.io/firebreakhd/tau-remote-amd64`. Der DEV-Katalogname lautet `TRC-AI DEV`; Stable bleibt unter `TRC-AI`. Nach erfolgreicher CI veröffentlicht ein `dev`-Push die DEV- und Remote-Images. Vor der Installation muss der anonyme Pull beider Images funktionieren.

Normale DEV-Commits führen nur die schnelle Metadaten- und Vertragsprüfung sowie den für die Veröffentlichung nötigen Image-Build aus. Reine Markdown- und Dokumentationsänderungen starten keine CI. Die vollständige Browser-, Integrations-, Backup- und Upgrade-Prüfung läuft nur bei einem Release-Tag oder auf manuellen `workflow_dispatch`-Start.

Ein freigegebenes Stable-Update nutzt den bestehenden Store-Branch `codex/backend-integration`. Der Stable-Tag baut und testet den Stand mit der bisher ausgelieferten Version als Upgrade-Fixture. Nach Veröffentlichung und Prüfsummenabgleich zieht der Store-Kanal auf den geprüften Commit nach. [Stable-Release](https://github.com/firebreakHD/TRC-AI/releases/tag/v0.8.0)

## Freigegebener gemeinsamer Store-Kanal

`https://github.com/firebreakHD/TRC-AI#codex/backend-integration` bleibt die Store-Adresse für Stable und DEV. Die Stable-App bleibt `trc_ai`. DEV kommt mit `trc_ai_next` hinzu und erhält seinen eigenen persistenten Speicher. Für die bestehende Stable-Installation ist kein Wechsel der Repository-Adresse erforderlich.

Bei einer DEV-Veröffentlichung umfasst die Übernahme in den Store-Katalog nur `trc_ai_next/` aus dem geprüften DEV-Tag. Vor Push müssen `trc_ai/`, `repository.yaml`, die bestehende HA-Integration, Workflow-Verträge und n8n identisch mit der bisherigen Kanalrevision sein. Der Build-Quellcode aus `dev` wird für diesen Katalogschritt nicht in die Stable-Laufzeit übernommen. Bei DEV 0.5.1 war der anonyme Registry-Zugriff vor der Katalogfreigabe erfolgreich. Die erfolgreiche Installation beider Apps auf HAOS bleibt ein separater Abnahmepunkt. [DEV-Release](https://github.com/firebreakHD/TRC-AI/releases/tag/next-v0.5.1)

`#dev` bleibt der Entwicklungsbranch. Die Benutzerinstallation und Updates laufen über den oben genannten gemeinsamen Katalog. [Installations- und Updateanleitung](docs/INSTALLATION.md)
