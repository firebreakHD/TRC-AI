# Branches, Store und Releases

| Aufgabe | Quelle |
| --- | --- |
| Gemeinsame Entwicklung | `dev` in `firebreakHD/TRC-AI`. Fortsetzung von Phase B in Commit `540ae02` |
| Aktuelles Stable-Paket | `trc_ai`. Der bestehende dokumentierte Store-Kanal `#codex/backend-integration` liefert `v0.7.0`, auf GitHub als Prerelease veröffentlicht |
| Neues Store-Angebot im DEV-Stand | `trc_ai_next`, Anzeigename **TRC-AI DEV**, Version `0.1.0`. Eigenes Logo, manueller Start, eigener Ingress |
| Gemeinsamer Store-Katalog | Enthält beide App-Verzeichnisse. Die konkrete öffentlich genutzte Git-Referenz und ihre Freigabe müssen vor der Bereitstellung geklärt sein |

Der Add-on-Store lädt einen Checkout je Repository-Adresse. Ein Katalog bietet beide Pakete aus demselben Checkout an. Die getrennten Slugs erzeugen dort eigene Supervisor-App-IDs, Daten- und Konfigurationsbereiche, Container und Ingress-Sitzungen. Port 8099 ist in beiden Containern intern, am Host ist keine Portzuordnung vorkonfiguriert. PostgreSQL und Qdrant laufen je Installation lokal. [Supervisor-Katalog](https://github.com/home-assistant/supervisor/blob/2026.11.1/supervisor/store/data.py) · [Datenpfad](https://github.com/home-assistant/supervisor/blob/2026.11.1/supervisor/apps/app.py)

## DEV-Build und gemeinsame Quelle

`trc_ai/` ist die einzige Build-Quelle. `trc_ai_next/` enthält die DEV-Store-Metadaten und Grafiken. CI prüft beide Manifeste und die gemeinsame Konfiguration. Nach erfolgreicher CI kann der explizite DEV-Tag `next-v0.1.0` das Image `ghcr.io/firebreakhd/trc-ai-next-amd64:0.1.0` veröffentlichen. Die Pflege des Image-Tags benötigt eine neue DEV-Version. Vor Freigabe des Store-Eintrags muss der anonyme Pull des Images funktionieren. GitHub Container Registry kann neue Pakete zunächst privat führen. Ein Push auf `dev` allein löst keine Image-Veröffentlichung aus.

Der Store-Eintrag für Stable behält seine eigenen Versions- und Freigabeprozesse. Für ein späteres Stable-Upgrade einen getesteten DEV-Stand nach ausdrücklicher Abnahme in `main` übernehmen, stabile Versionsnummer erhöhen und den bereits verwendeten Store-Kanal entsprechend bedienen. Ein Dev-Release befördert keinen Produktivstand.

## Entscheidung zur gemeinsamen Adresse

- **Bestehender Backend-Kanal** `https://github.com/firebreakHD/TRC-AI#codex/backend-integration`. Empfohlen, wenn dort Stable bereits installiert ist. Nur den geprüften DEV-Katalogeintrag in den Produktionskatalog übernehmen. Die Stable-Paketdateien und ihre App-ID können dabei erhalten bleiben.
- **Standardadresse** `https://github.com/firebreakHD/TRC-AI`. Der Katalog stammt vom Default-Branch `main`. Aktuell liegt dort der ältere Stand `v0.1.0`. Eine gemeinsame Bereitstellung erfordert eine separat freigegebene Katalogänderung. Bei zuvor verwendeter Branch-Adresse ändert sich die Repository-ID und damit die App-ID beider Slugs. Stable dann über einen geprüften, gesicherten Wechsel migrieren.

Bis zur Freigabe bleiben die Produktionsreferenzen unverändert. `#dev` dient der Softwareentwicklung und ist keine zweite empfohlene Store-Adresse für den Parallelbetrieb. Die vollständigen Schritte stehen in [Installation](docs/INSTALLATION.md).
