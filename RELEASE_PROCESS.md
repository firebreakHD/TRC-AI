# Branches, Store und Releases

| Aufgabe | Quelle |
| --- | --- |
| Gemeinsame Entwicklung | `dev` in `firebreakHD/TRC-AI`. Fortsetzung von Phase B in Commit `540ae02` |
| Aktuelles Stable-Paket | `trc_ai`. Der bestehende dokumentierte Store-Kanal `#codex/backend-integration` liefert `v0.7.0`, auf GitHub als Prerelease veröffentlicht |
| Neues Store-Angebot im DEV-Stand | `trc_ai_next`, Anzeigename **TRC-AI DEV**, Version `0.3.0`. Eigenes Logo, manueller Start, eigener Ingress |
| Gemeinsamer Store-Katalog | `https://github.com/firebreakHD/TRC-AI#codex/backend-integration` ist für beide Pakete freigegeben. Beide Einträge sind seit Katalogcommit `f7a3a9b` parallel verfügbar |

Der Add-on-Store lädt einen Checkout je Repository-Adresse. Ein Katalog bietet beide Pakete aus demselben Checkout an. Die getrennten Slugs erzeugen dort eigene Supervisor-App-IDs, Daten- und Konfigurationsbereiche, Container und Ingress-Sitzungen. Port 8099 ist in beiden Containern intern, am Host ist keine Portzuordnung vorkonfiguriert. PostgreSQL und Qdrant laufen je Installation lokal. [Supervisor-Katalog](https://github.com/home-assistant/supervisor/blob/2026.11.1/supervisor/store/data.py) · [Datenpfad](https://github.com/home-assistant/supervisor/blob/2026.11.1/supervisor/apps/app.py)

## DEV-Build und gemeinsame Quelle

`trc_ai/` ist die einzige Build-Quelle. `trc_ai_next/` enthält die DEV-Store-Metadaten und Grafiken. CI prüft beide Manifeste und die gemeinsame Konfiguration. Nach erfolgreicher CI kann der explizite DEV-Tag `next-v0.3.0` das Image `ghcr.io/firebreakhd/trc-ai-next-amd64:0.3.0` veröffentlichen. Die Pflege des Image-Tags benötigt eine neue DEV-Version. Vor Freigabe des Store-Eintrags muss der anonyme Pull des Images funktionieren. GitHub Container Registry kann neue Pakete zunächst privat führen. Ein Push auf `dev` allein löst keine Image-Veröffentlichung aus.

Der Store-Eintrag für Stable behält seine eigenen Versions- und Freigabeprozesse. Für ein späteres Stable-Upgrade einen getesteten DEV-Stand nach ausdrücklicher Abnahme in `main` übernehmen, stabile Versionsnummer erhöhen und den bereits verwendeten Store-Kanal entsprechend bedienen. Ein Dev-Release befördert keinen Produktivstand.

## Freigegebener gemeinsamer Store-Kanal

`https://github.com/firebreakHD/TRC-AI#codex/backend-integration` bleibt die Store-Adresse für Stable und DEV. Die Stable-App bleibt `trc_ai`. DEV kommt mit `trc_ai_next` hinzu und erhält seinen eigenen persistenten Speicher. Für die bestehende Stable-Installation ist kein Wechsel der Repository-Adresse erforderlich.

Die Übernahme in den Store-Katalog umfasst nur `trc_ai_next/` aus dem geprüften DEV-Tag. Vor Push müssen `trc_ai/`, `repository.yaml`, die bestehende HA-Integration, Workflow-Verträge und n8n identisch mit der bisherigen Kanalrevision sein. Der Build-Quellcode aus `dev` wird für diesen Katalogschritt nicht in die Stable-Laufzeit übernommen. Bei DEV 0.3.0 war der anonyme Registry-Zugriff vor der Katalogfreigabe erfolgreich. Die erfolgreiche Installation beider Apps auf HAOS bleibt ein separater Abnahmepunkt. [DEV-Release](https://github.com/firebreakHD/TRC-AI/releases/tag/next-v0.3.0)

`#dev` bleibt der Entwicklungsbranch. Die Benutzerinstallation und Updates laufen über den oben genannten gemeinsamen Katalog. [Installations- und Updateanleitung](docs/INSTALLATION.md)
