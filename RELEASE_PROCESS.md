# Branches, Paketierung und Releases

| Kanal | Status und Regeln |
| --- | --- |
| `main` | Ziel für die stabile Entwicklungslinie. Der geprüfte Remote-Stand entspricht `v0.1.0`. Merge erst nach ausdrücklicher Freigabe |
| `codex/backend-integration` | Bisher dokumentierter App-Store-Kanal, aktuell `v0.7.0`. Bestehende Installations-ID in der späteren Konsolidierung erhalten |
| `dev` | Gemeinsame Entwicklungsbasis ab `v0.7.0`. Künftige Next-Store-URL `https://github.com/firebreakHD/TRC-AI#dev`. Erstes neues Entwicklungsrelease `next-v0.1.0` als Prerelease |

Paketierung generiert die unterschiedlichen Namen, Slugs, Versionsnummern, Logos, Icons, HA-Domains und Manifestdateien. Ein deterministischer Vergleich normalisiert ausschließlich Varianten-Metadaten und prüft identische Geschäftslogik und Integration. Auf dem ausgelieferten Entwicklungskanal darf nur das Entwicklungspaket als App sichtbar sein. Release-Tags und vorhandene Branches bleiben erhalten.

Vor Entwicklungsrelease die Abnahme aus ACCEPTANCE_CRITERIA.md ausführen, Tests nach Umgebung kennzeichnen, Installations- und Rücksicherungspfad verifizieren sowie App, Integration, Quellcode, Migration, Release Notes und SHA256-Prüfsummen vollständig veröffentlichen. Isolierter Docker-/Core-Test und reale HAOS-Abnahme sind unterschiedliche Evidenz.

Vor stabiler Übernahme zusätzlich Upgrade unter vorhandener App-ID, Daten/Rollen, vorhandene HA-Pipelines und n8n-Identität abnehmen. Stabilen Versionssprung auf Basis des dann tatsächlich veröffentlichten Stands festlegen. Danach PR `dev → main` zur ausdrücklichen Freigabe. Bei produktivem Backend-Kanal dessen Bereitstellung aus dem freigegebenen Main-Stand nachvollziehbar fortführen. Korrekturen am stabilen Stand nach `dev` übernehmen. Keine automatische produktive Promotion.

Der öffentliche README-Vorschlag für `main` liegt auf einem separaten, lokalen Dokumentationsbranch. Er wird unabhängig vom Runtime-PR behandelt.
