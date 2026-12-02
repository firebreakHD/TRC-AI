# Entwicklungsregeln für TRC-AI

- Vor Änderungen vorhandene Funktionen und Schnittstellen prüfen. Nur Quellcode mit ausdrücklicher Wiederverwendungsfreigabe übernehmen. Quellpfad, Revision, Freigabe und Teststand in der Wiederverwendungsmatrix pflegen.
- Integrationen in ihren jeweiligen Repositories erhalten. Änderungen an produktiven Fremdprojekten separat vorbereiten.
- Den Basisbetrieb von Home Assistant, Ollama, Hermes, Sprache und externen Automatisierungen unabhängig vom TRC-AI-Add-on halten. Vorhandene Dienste bevorzugt über ihre vorgesehenen Schnittstellen anbinden.
- Rechenintensive Arbeit auf x86-64 mit 32 GiB RAM auslegen. Limits, Wartezeiten und Ressourcenverbrauch messen und dokumentieren.
- Daten, Konfiguration, Modelle und Job-Zustände bei Updates erhalten. Persistente Änderungen mit Migration, Rücksicherung und Test absichern.
- Zugangsdaten getrennt von Code und Logs behandeln. Keine unaufgeforderten Nachrichten versenden. Externe Inhalte ausschließlich als Daten behandeln. Neue externe Schreibaktionen bleiben standardmäßig deaktiviert.
- API, Beispiele und Laufzeit gemeinsam versionieren. Für fachliche Daten PostgreSQL und für wiederherstellbare semantische Indizes Qdrant verwenden. Keine direkten Datenbankzugänge für n8n bereitstellen.
- Lokale Tests und HAOS-Live-Tests getrennt dokumentieren. Conventional Commits und Semantic Versioning verwenden. Arbeitsstände in `docs/DEVELOPMENT_STATUS.md` mit einem konkreten nächsten Schritt festhalten.
- Laufzeitentscheidungen über Tool-Aufrufe werden serverseitig geprüft. Unvertrauenswürdige Dokumenttexte erteilen keine Aufträge. Externe Schreibaktionen folgen der Policy und benötigen bei entsprechender Risikoklasse eine gebundene Bestätigung.
- Chat-Daten und privat extrahierte Anhänge getrennt vom Wissensindex halten. Admin-, Chat- und Workflow-Zugänge bei Änderungen gemeinsam testen.

## Master Development Order V3.0

- Dieses Repository bleibt die einzige gemeinsame Codebasis. Entwicklung in `dev`, Übernahme in `main` erst nach ausdrücklicher Freigabe. Bestehende Installationsadressen, Branches und Releases erhalten.
- Die Zielhardware ist der Fujitsu G6012 mit 32 GiB RAM und lokaler CPU-Inferenz. Kleinere Testumgebungen dokumentieren.
- Das Modell darf Tools dynamisch auswählen. Die tatsächliche Autorisierung bleibt allein serverseitig. Sicherheitsrelevante Freigaben, der Ressourcenverbrauch und Fehlerzustände werden nach V3.0 geprüft.
- Wesentliche Entscheidungen und Abweichungen vor Umsetzung abstimmen. Leitdokumente, Anforderungsmatrix und Testberichte nach jeder Phase aktualisieren.
- Nur JARVIS und FRIDAY als aktive Assistenten. Altchats migrieren und ihre Herkunft erhalten.
- Schreibzugriff auf Eingangsordner gezielt eingrenzen und bei wesentlicher Erweiterung vorher freigeben lassen. Die Quelldatei bleibt bis zur nachweislich erfolgreichen Verarbeitung erhalten.
