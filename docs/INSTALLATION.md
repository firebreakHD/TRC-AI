# Installation

## Stable und DEV über einen gemeinsamen HAOS-Store

**Verfügbarkeit:** Die öffentlich verwendeten Stable-Kataloge führen aktuell nur TRC-AI. DEV ist im Entwicklungsstand katalogisiert. Die öffentlich ziehbare DEV-Image-Version und die Freigabe des gemeinsamen Katalogs stehen aus. Die folgenden gemeinsamen Schritte gelten ab dieser Freigabe.

1. In Home Assistant **Einstellungen → Apps → App-Store → ⋮ → Repositories** öffnen.
2. **Genau die freigegebene gemeinsame URL** verwenden. Bei einer vorhandenen Stable-Installation mit Branch-Suffix den bestehenden Eintrag beibehalten, wenn dieser als gemeinsamer Katalog freigegeben wird. Der bisher dokumentierte Eintrag lautet `https://github.com/firebreakHD/TRC-AI#codex/backend-integration`. Die URL ohne Branch-Zusatz ist eine separate Supervisor-Repository-Identität.
3. Store aktualisieren. Im selben Repository erscheinen **TRC-AI** (`trc_ai`) und **TRC-AI DEV** (`trc_ai_next`). Falls der experimentelle Eintrag ausgeblendet ist, den erweiterten Modus im HA-Benutzerprofil für den Store aktivieren.
4. Eine vorhandene Stable-App beibehalten. Für eine Neuinstallation **TRC-AI** installieren und nach den vorhandenen Einrichtungsanweisungen konfigurieren.
5. **TRC-AI DEV** separat installieren. Beide dürfen gleichzeitig installiert sein. DEV bewusst starten, sein eigenes Ingress **TRC AI DEV** öffnen und eigene Tokens und Test-Endpunkte verwenden. Die Host-Portfreigaben zunächst leer lassen. Bei einer ausdrücklich benötigten Freigabe je laufender App einen anderen Host-Port wählen.
6. Produktive n8n-Webhook-Ziele, Vault-Schreibzugriff, Zeitpläne und Assist-Pipelines bei der Stable-Installation lassen. Für DEV getrennte Testquellen verwenden. Keine Produktivdaten in das DEV-Datenverzeichnis kopieren. Der gesicherte Import folgt dem Migrationsverfahren.

### Stable aktualisieren

Vor dem Update ein kaltes Backup erstellen. **Einstellungen → Apps → TRC-AI** öffnen und nur den Stable-Updatehinweis anwenden. Repository-Adresse und App-ID beibehalten. Daten, Authentifizierung, Dokumente, n8n-Import und Assist nach dem Start prüfen. Der derzeit veröffentlichte Store-Stand `v0.7.0` liegt auf dem Backend-Kanal. [Upgrade](UPGRADE.md) · [Backup und Wiederherstellung](BACKUP_RESTORE.md)

### DEV aktualisieren

Backup der DEV-App erstellen. Nach Veröffentlichung eines neuen DEV-Images und Aktualisierung desselben Store-Katalogs **Einstellungen → Apps → TRC-AI DEV → Aktualisieren** öffnen. DEV behält eigene Daten und Konfiguration. Stable wird dabei separat verwaltet. Bei einem Fehler nur die DEV-App auf ihren gesicherten Stand zurücksetzen.

### Bereits installierte Varianten mit anderer Store-Adresse

Eine andere URL, ein anderer Branch-Suffix oder eine lokale Installation kann eine andere App-ID haben. Zuerst unter **Einstellungen → Apps** die bestehende App und Quelle ermitteln. Die Altinstanz samt Sicherung vorhalten. Erst nach geprüfter Migration auf die freigegebene gemeinsame Adresse in Betrieb nehmen. [Migrationswege](../MIGRATION.md)

## Lokale Installation für isolierte Tests

1. Das Archiv des gewünschten GitHub-Releases mit einem berechtigten Konto herunterladen. Den darin enthaltenen Ordner `trc_ai` in den HAOS-Ordner für lokale Add-ons kopieren. Beispielsweise ist das die Freigabe `addons` des Samba-Add-ons.
2. In Home Assistant **Einstellungen → Apps** öffnen. Den Store aktualisieren, **TRC-AI** unter den lokalen Apps öffnen und installieren. Ältere HA-Versionen nennen den Bereich **Add-ons**.
3. Das Administrations-Token in der Add-on-Konfiguration setzen. Beispielsweise erzeugt `python3 -c 'import secrets; print(secrets.token_urlsafe(32))'` einen passenden zufälligen Wert. Für n8n einen zweiten, unabhängigen Wert erzeugen.
4. Starten und im Menü **TRC Control Center** öffnen. Das Administrations-Token eingeben. Die Statusseite muss eine PostgreSQL-Version und aktuelle Ressourcenwerte anzeigen.

Nach dem Start das vorhandene Ollama unter **Netzwerk und Integrationen** hinterlegen und ein Testdokument hochladen. [Wissensdatenbank einrichten](KNOWLEDGE.md)

Für Updates aus dem privaten Repository den App-Ordner durch den Ordner des neueren Releases ersetzen und im Store die Metadaten neu laden. Das persistente `/data` im Supervisor gehört zur App und bleibt beim Update getrennt vom Quellordner. Vor Updates ein kaltes Add-on-Backup anlegen.

HAOS-Ingress belegt keinen HAOS-Host-Port. Unter **Netzwerk** kannst du einen freien Host-Port für direkten Zugriff zuordnen. Für interne Verbindungen zum App-Host oder einen Reverse-Proxy gilt der [n8n-Leitfaden](N8N_INTEGRATION.md).

## Lokale Prüfung

```sh
docker build --platform linux/amd64 -t trc-ai:0.7.0 trc_ai
bash tests/smoke.sh
```

Bei verwalteter TLS-Inspektion kann der lokale CA-Verbund über das BuildKit-Secret `--secret id=pip_ca,src=/etc/ssl/certs/ca-certificates.crt` übergeben werden. Das Zertifikatsbündel wird dabei nicht im Image gespeichert.

[Home Assistant Assist einrichten](HA_CONVERSATION.md)
