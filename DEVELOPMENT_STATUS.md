# Entwicklungsstand und aktualisierter Plan

## 14. Dezember 2026 · DEV 0.5.20 / Remote 0.1.15

Die Quellcodeentwicklung bleibt auf `dev`. `main` ist unverändert und enthält weiterhin den alten Stand 0.1.0; der bisherige gemeinsame Katalog `https://github.com/firebreakHD/TRC-AI#codex/backend-integration` enthält Stable 0.8.0 und DEV. Für neue DEV-Installationen existiert `https://github.com/firebreakHD/TRC-AI#dev`. Im alten gemeinsamen Katalog war das DEV-Manifest noch 0.5.18, während DEV/Image bereits 0.5.19 waren. Commit `85d5cfa` synchronisierte zunächst 0.5.19. Welche Adresse die konkrete Betreiberinstallation verwendet, wurde nicht bestätigt. Die bestehende App-ID wird durch einen Katalogwechsel nicht automatisch übernommen.

Nach erfolgreicher Image-Veröffentlichung synchronisiert der Workflow die DEV-Metadaten auch in den alten gemeinsamen Katalog. Fehlgeschlagene manuelle Volltests blockieren die Veröffentlichung. Die doppelten alten Remote-Einträge wurden aus dem gemeinsamen Katalog (`c03e8d3`) und dem Branch `tau-remote` (`d195371`) entfernt; der alte Remote-Branch verweist auf das eigenständige Repository. Bestehende installierte Apps werden dadurch nicht deinstalliert.

DEV 0.5.20 korrigiert die tatsächlich gefundenen HTTP-500-Fehler in Reward-Löschung und Visual-Snapshot: Dictionary-Zeilen wurden fälschlich als Tupel gelesen. Löschen und Tombstone sind atomar; die gemeinsame Verlustintensität wird innerhalb der Transaktion gesperrt und erhöht. Die portable Sicherung kennt jetzt `tau_presentation`, berücksichtigt die Tabellen aus der jeweiligen Archiv-Migrationsliste und führt lokale sowie archivierte Löschbelege zusammen. Wiederherstellung startet keine alte Haltegeste und setzt Ereignissequenzen mindestens auf den importierten Höchststand. Die Regression prüft beide Ledger-Richtungen und den Schutz betriebsnotwendiger Erinnerungen. Der permanente TAU-Stream blockierte die exklusive Sicherungssperre; er sperrt jetzt nur einzelne Lesevorgänge und bleibt während der Sicherung mit Wartungskommentaren verbunden.

Remote 0.1.15 (`501556d`, erfolgreicher Build `49292608392`) ist im eigenständigen Repository veröffentlicht. 0.1.14 korrigierte den am Ingress-Präfix vorbeigehenden Ereignisstream. 0.1.15 findet über den lesenden Supervisor-Endpunkt `/supervisor/info` die vollständige Add-on-Kennung samt Repository-Präfix; die früher genannte Kurz-DNS-Adresse war falsch. `trc_ai_url: auto` ist der Standard. Mehrere passende DEV-Installationen werden als Konfigurationskonflikt gemeldet, benutzerdefinierte URLs bleiben erhalten. Die Remote nutzt die Supervisor-Rolle `default`, ohne Manager-/Adminrolle oder Docker-Socket. Supervisor- und TRC-Token bleiben getrennt auf dem Server.

Lokal bestanden: fünf URL-/Fehlertests, neun Supervisor-Protokolltests sowie Remote-Browserchecks für Antippen, 3-Sekunden-Wiederholung, Abbruch, Ingress und Fehleranzeige. Der gemeinsame Lauf mit tatsächlicher PostgreSQL-API und tatsächlichem Remote-Proxy unter nachgebildeten Ingress-Pfaden bestätigte die erste Löschung plus PC-Anzeige nach 0,791 s und die zweite Bestätigung nach 3,375 s; nach Loslassen keine weitere Löschung, geschützte Erinnerung erhalten. Aktuelle Quellen wurden in das unveränderte Lockfile-Runtime-Image eingebunden, da der lokale VFS-Treiber das zusätzliche Komplettimage nicht entpacken konnte. Die DEV-API-/Desktop-/Mobilprüfung bestand ebenfalls lokal.

Die ersten Wiederholungen fanden zusätzlich veraltete Browserselektoren, einen nicht isolierten Zustand zwischen zwei Viewports und eine fehlende Chromium-Installation im fortgesetzten CI-Pfad. Diese Prüfpfade sind korrigiert. `tests/ci_resume.py` erlaubt Wiederverwendung bestandener Smoke-/Phase-B-Schritte ausschließlich bei identischen Runtime-, Versions-, Integrations-, Vertrags- und zugehörigen Testdateien; positive und negative Guard-Prüfung bestanden. Nach Änderung des Backup-Codes wurde bewusst wieder ein vollständiger Lauf gestartet.

**Aktuelle Freigabe:** Lauf `49295238467` bestand die Daten-/Restore-Prüfungen, fand aber die durch den TAU-Stream blockierte Sicherung im Browser. Der vollständige Lauf [49298621459](https://github.com/firebreakHD/TRC-AI/actions/runs/49298621459) für den korrigierten Quellstand `eb9024e` besteht alle automatisierten Prüfungen; der AMD64-Prüfjob dauerte 9 min 42 s. Image, [DEV-Prerelease 0.5.20](https://github.com/firebreakHD/TRC-AI/releases/tag/next-v0.5.20) und Store-Synchronisierung wurden anschließend erfolgreich veröffentlicht. Das gemeinsame Katalogmanifest wurde mit Version 0.5.20 zurückgelesen. HAOS-Vor-Ort-Update, tatsächliches Supervisor-DNS am Fujitsu, Sprachskript, Produktivlast und Vollsnapshot-Restore sind offen. Die weitergehenden TAU-Anforderungen (Dream-Worker, Wissenskontext, Self-Development und Ressourcenadapter) bleiben offen; diese Fehlerkorrektur ist keine Gesamtabnahme der Plattform.

## Stand 14. Dezember 2026 · TAU Remote eigenständig

- Das öffentliche HAOS-Repository `https://github.com/firebreakHD/TAU-Remote` enthält jetzt den vollständigen TAU-Remote-Stand `0.1.3` auf `main` (Commit `adbac18`). Der Build lief erfolgreich als GitHub Actions Run `49231069257`; der anonyme Pull von `ghcr.io/firebreakhd/tau-remote-addon-amd64:0.1.3` wurde bestätigt.
- Die TRC-AI-DEV-Arbeitsfassung entfernt den doppelten Add-on-Eintrag, Proxy-Code und Image-Build. Sie verweist auf das eigenständige Repository. Diese Änderung ist noch nicht veröffentlicht; der nächste Push soll nur die schnelle Metadaten-/Vertragsprüfung und das notwendige DEV-Image ausführen.
- In DEV 0.5.15 reagieren Chat-Dreieck und TAU-Ansicht mit kurzer Textmeldung auf bestätigte Wissensgewährung und -löschung. Die Zustände sind simulierte Rückmeldungen. Der Stand ist lokal in Commit `161612b`; der Katalogbereinigung folgt als DEV 0.5.16.
- HAOS-Store-Installation, Ingress, TRC-API-Verbindung und Bedienung am Fujitsu bleiben Vor-Ort-Abnahmen.

# DEV 0.5.12 – TAU-Knopf im Menü-Kopf

- Der Chat öffnet sich nach der Anmeldung direkt im bisherigen Layout. Eine zusätzliche Seitenleiste im normalen Chat wird nicht angezeigt.
- Der TAU-Knopf erscheint in der Kopfzeile des geöffneten Seitenmenüs direkt oberhalb der Chatsuche und führt zur eigenständigen TAU-Ansicht.
- Im normalen Chat bleibt TAU als kleine Dreiecksmarke seitlich an Assistentenantworten erkennbar.
- Regression: Browserprüfung kontrolliert die Position und Sichtbarkeit des Menüknopfs auf Desktop und Mobilgerät. HAOS-Vor-Ort-Ansicht bleibt durch den Benutzer zu bestätigen.

## DEV 0.5.4 – TAU als einziges DEV-Profil (13. Dezember 2026)

Der aktuell geprüfte `dev`-Branch ist `46927aa` (Release `next-v0.5.3`). In DEV wird künftig nur `tau` als Profil angeboten und von der API akzeptiert. Neue Chats starten mit TAU; JARVIS-/FRIDAY-Verläufe bleiben gespeichert und lesbar, sind in DEV schreibgeschützt. Stable-Profile bleiben von dieser DEV-Regel getrennt. Die Migration 007 erweitert nur die zulässigen Job-IDs und ändert keine Chat- oder Memory-Datensätze.

Lokale statische Prüfungen für den Arbeitsstand bestanden: `tests/validate.py`, `tests/network.py`, JavaScript-Syntax, Python-Kompilierung, Shell-Syntax und `git diff --check`. Der lokale Add-on-Neubau konnte wegen erschöpften Docker-Speichers in der Arbeitsumgebung nicht abgeschlossen werden; deshalb wurde kein lokaler Laufzeit-Smoke behauptet. Als Nächstes folgen DEV-API-/Browserprüfung sowie CI auf dem sauberen GitHub-Runner. Erst nach bestandener CI wird `next-v0.5.4` mit zugehörigem Image veröffentlicht. Vor-Ort-HAOS-Update und Fujitsu-Abnahme bleiben beim Benutzer.


## TAU-Auftrag – Bestandsaufnahme (13. Dezember 2026)

Der neueste Checkout von `dev` ist `a414437` (nach `next-v0.5.1`); Stable-Tags reichen bis `v0.7.0`. Die im älteren Status beschriebene 0.5.2-Fassung ist Kandidat, kein getaggtes Release. Die vollständige Zielarchitektur, Wiederverwendungsmatrix, Konflikte, Reihenfolge und Abnahmegrenzen stehen in [TAU_ARCHITECTURE.md](docs/TAU_ARCHITECTURE.md). Der Auftrag ist mehrphasig; Motivation/Reward-Wissen, sichere Löschung, Resource Manager, Dream Mode, Self-Development, TAU Remote und Visual/Display sind im aktuellen Stand nicht implementiert und dürfen nicht als fertig gelten.

**Nächster konkreter Schritt:** Datenmodell und Migration für klassifiziertes Memory, persistente Motivation/Emotion und Audit entwerfen, einschließlich Tombstone-/Backup-Semantik; anschließend vorhandene RAG- und Memory-Pfade mit Regressionen anbinden. Vor dem n8n-Containerzugriff sind Version, HAOS/Supervisor-Mechanismen und Privilegien real zu inventarisieren. Hardware-RAM und Live-Ressourcen bleiben unbekannt bis zur Fujitsu-Abnahme.

**Fortschritt am selben Auftrag:** Migration `006_autonomy.sql` ergänzt persistente neutrale TAU-Zustände, getrennte Reward-Einträge, Tombstones, Events, adaptive Strategiestatistik, Skill-Metadaten und Ressourcenproben. `repository.py` bietet grundlegende Zustands-, Reward-Such-, Gewährungs- und Löschfunktionen; Restore erhält bestehende Tombstones, damit ältere Archive keine bereits gelöschten Einträge reaktivieren. `autonomy.py` enthält fail-closed Hintergrundlastprüfung, evidenzgebundene Motivation und UCB1-Strategieauswahl. Diese Grundlagen sind noch nicht in API, Qdrant-Projektion, Scheduler oder UI verdrahtet und gelten ausdrücklich nicht als fertige Nutzerfunktion.

**Prüfungen:** `PYTHONPATH=trc_ai python tests/autonomy_policy.py` und `python -m compileall -q trc_ai/trc/intelligence trc_ai/trc/backup` bestanden. `python tests/validate.py` konnte nicht starten, da `openapi_spec_validator` in der Umgebung fehlt. PostgreSQL-Migrationslauf und Restore-Integration benötigen den Projekt-Teststack und folgen als Nächstes.

**Aktualisierung:** TAU ist jetzt optionales drittes Profil im Backend und in der mobilen Profilauswahl. Bestehende gespeicherte JARVIS/FRIDAY-Profile erhalten beim Lesen ein TAU-Default, ohne ihre Einstellungen zu überschreiben. Die Intelligence-API stellt Admin-Routen für TAU-Zustand, Reward-Wissen anzeigen/gewähren/löschen sowie Dream-/Autonomie-Schalter bereit; Profile, geschützte Memory-Einträge und Reward-Wissen bleiben getrennt. Das Memory-Schema erlaubt `tau` als Profil-Scope. Die Migration 006 wurde gegen PostgreSQL 18 mit `ON_ERROR_STOP` erfolgreich angewendet (8 TAU-Tabellen). Policy-Checks für JARVIS, FRIDAY und TAU, CI-Validierung, vier Netzwerktests, Python-Kompilierung, JS-Syntax und `git diff --check` bestanden.

Der vollständige Add-on-Build wurde zweimal versucht und scheiterte beide Male vor App-Packaging im unveränderten `npm ci` des eingebetteten LiveSync Setup-Decoders mit `npm error Exit handler never called!`; die PostgreSQL-Migration lief separat erfolgreich. Die neuen Reward-/Autonomie-Endpunkte sind noch nicht mit UI-Tests oder Ende-zu-Ende-API/Restore-Tests abgedeckt. TAU-Auswahl/Grundlage ist damit implementiert; echter Dream Scheduler, Ressourcenadapter, Qdrant-Reward-Projektion und Löschankündigung mit separatem Bestätigungsdialog fehlen noch. TAU Remote Add-on, Display-API, Animationsengine und Self-Development-Ausführung sind nicht umgesetzt. Keine DEV-Version wurde veröffentlicht.

## DEV 0.5.3 – Releasekandidat

Der lokale Buildfehler wurde auf die fehlende Umgebungs-CA in npm/PyPI-Downloads zurückgeführt. Der isolierte Decoder-Build verwendet jetzt `node:24-bookworm-slim` und akzeptiert CA-Dateien ausschließlich als optionale BuildKit-Secrets. Mit npm- und pip-Secrets bestand der vollständige AMD64-Docker-Build für `0.5.3`. Kein Zertifikat wird in die Image-Schichten kopiert.

**Lokal bestanden:** TAU-Policy-Checks, Python-Kompilierung, YAML/JSON/OpenAPI/Versionsvalidierung, vier Netzwerktests, JS-Syntax und `git diff --check`; `tests/smoke.sh trc-ai:0.5.3` einschließlich Persistenz, Wiederanlauf, Migration 006, RAG, Rollen und kaltem Backup/Restore; `tests/phase_b.py` (Profilset JARVIS/FRIDAY/TAU, Registry, Neustart und Briefing); `tests/backup.py` (verschlüsseltes und selektives Backup/Restore). Der erste Smoke-Lauf deckte einen fehlenden `Confirm`-Modellnamen auf; korrigiert und beim Wiederholungslauf bestanden. Der Docker-Workspace lief beim ersten Versuch voll; nach Freigabe ausschließlich eigener Buildartefakte bestand der Wiederholungslauf.

Die portable Backup-Prüfung meldet Vollrestore, Anhänge, Qdrant-Projektion und Marktdaten erfolgreich. Browser-/HA-Core-/Obsidian-CI und GHCR-Publikation stehen noch aus. Version `0.5.3` ist ein DEV-Prerelease-Kandidat; keine Aussage zur HAOS-Vor-Ort-Abnahme.

Stand 3. Dezember 2026. Dieser Plan ergänzt V3.0. Der geprüfte Phase-B-Commit `540ae02` bleibt die Entwicklungsbasis. Die neue Nummerierung bezeichnet Arbeitspakete im selben `dev`-Branch.

## Bestand und Fortsetzung

| Bestandteil | Tatsächlicher Stand |
| --- | --- |
| Repo-Basis | `v0.7.0` (`875d028`) enthält Obsidian PR #13. `codex/obsidian-livesync` geht auf diesen Stand zurück. Der gemeinsame Store-Kanal enthält zusätzlich die DEV-Metadaten. Offene Alt-PRs #3, #4 und #5 sind in dieser Quellbasis enthalten. `main` entspricht `v0.1.0`. |
| Phase B | Fast, Intelligent und Agentic Path, JARVIS und FRIDAY, Registry, Policy, explizite Erinnerungen, TTL-Kontext und Wiederanlauf. Getestet mit PostgreSQL, Chromium, Ollama-Fixture sowie einem echten nativen Tool Call mit `qwen3:4b-instruct`. |
| Wissenssystem | PostgreSQL, Qdrant, BGE-M3, OCR, Dokumentparser und lesender Obsidian-LiveSync sind vorhanden. Positionsbezogenes Verständnis und sichere Inbox-Bereinigung bleiben offen. |
| Daten und externe Dienste | n8n-Import, Deduplizierung, Märkte und lokale Kalender-/Aufgaben-Lesetools vorhanden. Produktive Integrationen und schreibende Adapter haben eigene Abnahmen und Freigaben. |
| DEV-Katalog | `trc_ai_next` neben `trc_ai` katalogisiert, mit getrennter Identität und gemeinsamer Build-Quelle. Der gemeinsame Store-Katalog und das öffentlich abrufbare AMD64-Image für DEV 0.2.1 sind veröffentlicht. Die reale HAOS-Abnahme steht aus. |
| Hermes | Aktive Route, Auswahl und Dienstprüfung aus dem DEV-Backend und der Oberfläche entfernt. Versionierte SQLite-Migration setzt alte Modi auf `auto` und bewahrt Verläufe. Das vorhandene inaktive n8n-Archiv bleibt eigenständig. |

## Entwicklungspakete und Abnahme

| Neues Paket | Bisherige Phase | Vorhandenes Fundament | Nächster Umfang und Abnahme |
| --- | --- | --- | --- |
| 1 · DEV-Fundament | A und Installationsanteile aus D | Bestandsanalyse, getrennter Slug, Katalogmetadaten, CI | Gemeinsamen Store-Kanal freigeben, DEV-Image bereitstellen, in HAOS beide Apps parallel installieren und separat aktualisieren. Trennung für Daten, Ingress, Dienste, Ports und Konfiguration prüfen. Stabilen Updatepfad erhalten. |
| 2 · Engine, Modelle und Registry | B sowie Erweiterungen aus C/E | Zwei Profile, native Ollama-Tool-Aufrufe und validierter JSON-Pfad, Registry, persistente Jobs | Lokalen Providervertrag um OpenAI-kompatible Endpunkte ergänzen. Gemeinsame Settings für Modell, Endpoint, Kontext, Temperatur, Timeout und Streaming. Capability-Probes, Tool-Audit und Wiederholungstests. Bonsai mit Aufgaben, Dokumenten, deutscher Sprachqualität, Coding und echten CPU/RAM-Messungen vergleichen. |
| 3 · Wissen und Dokumente | C sowie Teile aus D | Vorhandener RAG-/OCR-/Watcher-Stack | Zuerst Mietvertrag-Regressionsfall, Seiten-/Abschnittsabruf, Folgefragen und inhaltliche Qualität. Danach Inbox mit Originalablage, Hash, Deduplizierung, atomarem Abschluss, Backup und Wiederanlauf. Schreibzugriff nur auf die konfigurierte Inbox. |
| 4 · Obsidian Workspace | C/E | Lesender LiveSync-Spiegel aus v0.7.0 | Konfigurierbare Zuordnung der Bereiche Privat/Gemeinsam/KI. Bestehende Replikation um einen getrennt autorisierten Schreibpfad ergänzen. Tests für E2EE, Konflikte, Offline-Wiederanlauf, Herkunft, Versionen und Ausschluss von privater Indexierung ohne Freigabe. Lesender Betrieb bleibt bis zu dieser Freigabe nutzbar. |
| 5 · Daily Briefing | C/E und spätere proaktive Arbeit | Bestehende GUI, n8n, PostgreSQL, Märkte, vorhandene Mail-/Kalender-/Tasks-Workflows | DEV 0.2.1 enthält Heute, Inbox, Wartet auf dich, Planung und Übersicht. Datiert importierte Daten, manuelle oder modellgestützte Entwürfe und konkrete Versandfreigabe. Live-Gmail, HAOS-Ingress am Fujitsu, weitere Freigabetypen und Obsidian-Export bleiben eigene Abnahmen. |
| 6 · Sprache und Zusammenspiel | C, F und stabiler Freigabeschritt G | HA Assist, bestehender SSE-Transport und Phase-B-Engine | Tatsächliche Deltas von vollständigen Antworten unterscheiden. Whisper/Piper, deutsche Stimmen und sicheres Filtern von Reasoning prüfen. Durchgängige Tests und Fujitsu-Benchmark unter realistischer Last. Stabiler Release- und Migrationsweg erst nach Abnahme. |

Die übergreifenden V3-Phasen für Migration, Backup und stabile Übernahme bleiben erhalten. Während der Pakete weiterhin n8n-Verträge und externe IDs testen. Produktspezifische Zugangsdaten, das tatsächliche HAOS-System und Rohdaten bleiben beim Betreiber.

## Entscheidungen und fehlende Referenzen

- Der gemeinsame Store-Kanal `#codex/backend-integration` ist bestätigt. Die Stable-App-ID bleibt grundsätzlich durch denselben Kanal und Slug erhalten. DEV 0.2.1 wurde nach erfolgreicher anonymer Image-Prüfung in diesem Katalog veröffentlicht. [Release-Prozess](RELEASE_PROCESS.md)
- Die Vault-Schnittstellenbeschreibung vom 3. Dezember liegt vor. Erlaubte Bereiche und Tagesnotiz-Vertrag sind abgeleitet. Das Mapping bleibt konfigurierbar. Die zwei Daily-Briefing-Screenshots bilden die Referenz für die kompakte Tagesübersicht und die Inbox. Die praktische Schreibabnahme des Vaults steht aus. [Workspace-Vertrag](docs/OBSIDIAN_INTEGRATION.md#workspace-vertrag)
- Der Supervisor-Share-Mount gewährt beim Umschalten auf RW den ganzen Share. Für die Inbox die enger begrenzte Variante verifizieren, ehe Rechte geändert werden.
- Bonsai läuft noch nicht auf dem Fujitsu. Ollama und `qwen3:4b-instruct` bleiben der getestete Funktionspfad. [Modellbefund](docs/CONFIGURATION.md#modellkandidat-in-der-dev-planung)

## Backup und Migration

Stable 0.8.0 und DEV 0.3.0 integrieren das portable Format 1. Die Migration Stable nach DEV wurde in isolierten Laufzeiten durchgeführt. Nächster Vor-Ort-Test ist ein Export aus Stable mit Restore in einer getrennten HAOS-Testinstanz. [Backup-Anleitung](docs/BACKUP_RESTORE.md) · [Stable-PR](https://github.com/firebreakHD/TRC-AI/pull/14)

## Administration und Einrichtung

DEV 0.4.0 bündelt Einrichtung, Prüfung und Bestätigung in einem gemeinsamen Dialog. Vault-Profile verwenden ihre eigene Verbindung. In der Testumgebung sind Setup-URI, manueller Vault und Administration abnehmbar. Die tatsächliche Home-Assistant-Verbindung, der CouchDB-Abgleich und der Goldpreis-Datenbestand der Betreiberinstallation benötigen eine Vor-Ort-Prüfung. Das Modell und seine Ressourcenparameter sind Teil der bestehenden Konfiguration.

## Integrationsverwaltung in DEV 0.5.1

Der gemeinsame Katalog ersetzt die bisherige Dropdown-Seite. Obsidian hat einen Einstieg für Vaults, Konfiguration und Diagnose. Bereits vorhandene allgemeine Serverprofile bleiben über die Diagnose erreichbar. Die nächste Vor-Ort-Abnahme verwendet vorhandene Vaults und die Home-Assistant-Verbindung der Betreiberinstallation.

## DEV-Stabilisierung nach 0.5.1

Die Bestandsaufnahme trennt Betreiberbefunde von reproduzierten Codepfaden. Der Kandidat 0.5.2 verbindet Providerdiagnose, Webchat-Zeitbudgets, automatische Quellenauswahl, lesende Obsidian-Diagnose und die Überarbeitung der Verwaltung. Nächste Abnahme sind die Update- und Suchkette mit synthetischen Testdaten in der Release-CI sowie die anschließende Prüfung auf dem Fujitsu. [Audit und Plan](docs/DEV_STABILISIERUNG.md) · [HAOS-Abnahme](docs/HAOS_DEV_ABNAHME.md)
# DEV 0.5.9 – Chat-Layout TAU

- Behoben: Das TAU-Visual lag im Gespräch durch `position: sticky` und negativen unteren Abstand über der ersten Nachricht.
- Änderung: Im Gespräch belegt TAU einen eigenen kompakten Platz vor der Nachrichtenliste; im leeren Chat bleibt die große zentrierte Darstellung erhalten.
- Regression: Browserprüfung misst die Begrenzungsrahmen von TAU und der ersten Nachricht auf 1440×900 und 390×844 und speichert Screenshots im CI-Artefakt.
- Nächster Schritt: CI-Abschluss prüfen, danach DEV-Prerelease 0.5.9 bereitstellen. Auf dem Fujitsu bleibt die HAOS-Ansicht durch den Benutzer zu bestätigen.

# DEV 0.5.12 – TAU-Knopf im Menü-Kopf

- Der Chat öffnet sich nach der Anmeldung direkt im bisherigen Layout. Eine zusätzliche Seitenleiste im normalen Chat wird nicht angezeigt.
- Der TAU-Knopf erscheint in der Kopfzeile des geöffneten Seitenmenüs direkt oberhalb der Chatsuche und führt zur eigenständigen TAU-Ansicht.
- Im normalen Chat bleibt TAU als kleine Dreiecksmarke seitlich an Assistentenantworten erkennbar.
- Regression: Browserprüfung kontrolliert die Position und Sichtbarkeit des Menüknopfs auf Desktop und Mobilgerät. HAOS-Vor-Ort-Ansicht bleibt durch den Benutzer zu bestätigen.
