# Performance

## DEV 0.5.20 · 14. Dezember 2026

Im GitHub-Runner-Lauf `49291703760` meldete ein einzelner Leerlauf-Messpunkt des gesamten Add-ons **0,77 % CPU und 338,7 MiB Docker-Speicher** auf einer Umgebung mit 15,61 GiB RAM. Enthalten sind PostgreSQL, Qdrant, API und bestehende Worker. Die Modellantworten und Embeddings stammen aus Fixtures. Dieser Messpunkt ist kein Langzeitmittel, keine Messung des zusätzlichen TAU-Modulbedarfs und keine Aussage zur Last neben realem Ollama oder Minecraft.

Der erfolgreiche Abschlusslauf `49298621459` meldete am entsprechenden einzelnen Messpunkt **2,93 % CPU und 339,2 MiB** bei 15,61 GiB Umgebungsspeicher. Beide Einzelpunkte sind keine kontrollierte Vergleichsmessreihe und belegen keine Verbesserung oder Verschlechterung.

Der lokale Pair-Test mit tatsächlicher PostgreSQL-API und tatsächlichem Remote-Proxy unter nachgebildeten Ingress-Pfaden bestätigte die erste Löschung einschließlich sichtbarer PC-Reaktion nach **0,791 s**; die zweite Bestätigung kam **3,375 s** nach Beginn. Darin enthalten sind HTTP-Verarbeitung, Datenbanktransaktion und Zustandsübertragung. Sprachwiedergabe und die reale HAOS-DNS-Erkennung sind nicht enthalten. Die neue Remote-Erkennung liest die Supervisor-Info höchstens einmal pro Minute bei erfolgreicher Auflösung; Fehler werden fünf Sekunden gepuffert. Dafür erfolgen keine Modellaufrufe und keine neuen Datenbankzugriffe.

Die lokalen Docker-Speicher-/CPU-Angaben waren gegenüber den Prozess-RSS stark abweichend und werden nicht als isolierte TAU-Messung gewertet. Der lokale VFS-Treiber konnte das vollständige neue Image nicht zusätzlich entpacken; der Lauf verwendete aktuelle Quellen im vorhandenen Image mit unveränderter Dependency-Lockdatei. Fujitsu-Messungen, Minecraft-TPS/MSPT, reale lokale Inferenz, Langzeitbetrieb und Speicherleckprüfung bleiben offen.

## Frühere Messreihen

Die erste Messreihe betrifft ausschließlich das ruhende Add-on in der Docker-Testumgebung. Der Smoke-Test gibt die CPU- und RAM-Anzeige von `docker stats` aus. Diese Messung enthält PostgreSQL, Qdrant, Supervisor und API. Inferenz und Dokumentenverarbeitung fehlen im Entwicklungsstand 0.1.0.

In der lokalen Docker-Umgebung ergab ein Messpunkt im Leerlauf 256,8 MiB addierte Prozess-RSS und 1,24 % CPU laut Docker. Addierte RSS kann gemeinsam belegte Seiten mehrfach zählen. Docker zeigte gleichzeitig 7,495 GiB Speichernutzung. Die erhebliche Abweichung erlaubt aus diesem Lauf keine belastbare Aussage zum isolierten Gesamtbedarf. Für den Fujitsu liegen noch keine Messdaten vor.

Für Messungen auf dem Fujitsu zunächst den HA-Leerlauf erfassen, anschließend das Add-on und jeweils eine reale Last starten. Bei der späteren Assistenzmessung Routing, Datenbank, Embedding, Retrieval, Reranking, Generierung, STT, TTS und End-to-End-Latenz separat festhalten. Der Nutzerbericht von etwa 20 Minuten beantwortet keine Benchmarkfrage.

0.2.0 verwendet im Standard 256 MiB PostgreSQL-Puffer, 20 Datenbankverbindungen, einen Dokumentjob und Embedding-Batches von vier Segmenten. Der isolierte Parser hat eine Adressraumgrenze von 1 GiB. Modellgröße und Modelllaufzeit hängen vom externen Ollama ab. Messungen unter gleichzeitiger Last am Fujitsu stehen aus.

## 0.6.0

Lokaler A/B-Vergleich auf derselben Testmaschine mit dem originalen Add-on-Code beider Versionen, echten HTTP-Anfragen, isolierter SQLite und simuliertem Ollama. Der Dienst lieferte den ersten Teil sofort, wartete je 1,2 Sekunden zwischen den beiden Textteilen und vor dem Abschluss. Gemessen ab dem Absenden der Nachricht.

| Pfad | Erster sichtbarer Modelltext | Vollständige Antwort (drei Läufe) |
| --- | --- | --- |
| v0.5.0 Assist-Transport, Statusabfrage alle 500 ms | Mit der vollständigen Antwort | 2,558 / 2,535 / 2,544 s |
| v0.6.0 SSE | 0,039 / 0,027 / 0,024 s | 2,444 / 2,433 / 2,427 s |

Der Unterschied betrifft die Anzeige und Übergabe von Textteilen. Die Messung enthält keine Modellinferenz und keine Mikrofon- oder Lautsprecherlaufzeit. Wissensantworten mit Belegprüfung werden vollständig validiert, bevor TRC sie ausgibt. Einfache Direktantworten umgehen Ollama. Der standardmäßige Keep Alive von 60 Sekunden entspricht v0.5.0 und kann auf 0 bis 300 Sekunden eingestellt werden. PostgreSQL-, Qdrant- und Promptgrenzen bleiben bestehen.

Unter **Verwaltung → Routing und Assistenten** stehen die letzten Routen mit Zustand und gemessenen Zeiten. Der erste Modelltext ist der erste nichtleere Ollama-Textblock. Erste Sprechdaten und Gesamtdauer werden ab Generierungsstart gemessen. RAG und Embedding können zeitlich überlappen. **Übersicht** zeigt verfügbare Systemwerte für RAM und CPU-Last. Sprachaufnahme und tatsächlicher Wiedergabebeginn sind in TRC nicht verfügbar. Für die Vor-Ort-Messung die Assist-Pipeline-Debugansicht mit der TRC-Gesamtdauer vergleichen.
