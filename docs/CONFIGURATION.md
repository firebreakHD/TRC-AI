# Konfiguration

| Einstellung | Ort | Format |
| --- | --- | --- |
| `admin_token` | HAOS-Optionen | Zufallswert mit 32–128 Zeichen aus `A–Z a–z 0–9 _ -`, Neustart erforderlich |
| `workflow_token` | HAOS-Optionen | Separater Zufallswert im selben Format, leer deaktiviert den Import, Neustart erforderlich |
| Port | HAOS-Netzwerk | Optionaler Host-Port zu Container-Port 8099 |
| Aktualisierungsintervall | Control Center → System | 5 bis 120 Sekunden, Standard 15 |

Das Backend liefert das versionierte Einstellungsschema an die Oberfläche. Bei Speicherung wird eine validierte Datei atomar ausgetauscht. Bei einer bereits beschädigten Datei liefert das Control Center validierte Standardwerte. Die Datei bleibt bis zur nächsten gültigen Speicherung für die Diagnose erhalten.

Ressourcenstatus und eigentliche Limits sind getrennt. PostgreSQL läuft mit 64 MiB Shared Buffers und maximal 20 Verbindungen. Linux-Systemspeicher, Systemlast und sichtbare logische CPUs stellen keine zugesicherte Container-Kapazität dar.

Native Netzwerkoptionen, Dienstprofile und Proxy-Konfiguration siehe [Netzwerk und Integrationen](NETWORK.md).

## Modellkandidat in der DEV-Planung

In Phase B prüfte die gemeinsame Engine `qwen3:4b-instruct` mit einem nativen Tool Call auf einem lokalen Ollama-Dienst. Die belegte Testantwort dauerte 22,048 Sekunden auf dem Cloud-Rechner. Der Ollama-Modellblob dieser Variante hat rund 2,50 GB. Für den Fujitsu und komplexe Dokumente gibt es noch keinen Vergleichswert.

**PrismML Ternary Bonsai 2.5 27B** basiert laut Modellkarte auf Qwen3.8-27B, hat 27,36 Milliarden Parameter, Hybrid Attention und Apache-2.0-Lizenz. Der Hersteller nennt 5,93 GB für die dichte ternäre Packung. Der veröffentlichte PTQ1_0-GGUF-Download hat rund **5,99 GB**, PQ2_0 **7,25 GB** und Q2_0 **7,67 GB** (jeweils dezimal, ohne MTP). Es gibt getrennte MTP- und Vision-Dateien sowie ein MLX-Format für Apple. Modellgewichte sind nur ein Teil des RAM-Bedarfs. Kontext, KV-Cache, Laufzeitpuffer, Parallelität und andere HAOS-Dienste kommen hinzu. [Modellkarte](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF) · [Dateigrößen](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/tree/main)

Für die Intel-CPU ist **Q2_0 mit llama.cpp ab b11556** der dokumentierte Kandidat. PTQ1_0 und PQ2_0 benötigen laut PrismML den passenden Fork. Älteres llama.cpp kann Q2_0 laden und falsche Ausgaben erzeugen. Das Laden allein ist daher kein Kompatibilitätsnachweis für Ollama. Laufzeitrevision, deutsche Antwortqualität, dokumentbezogene Fragen, Tool Calling, mehrstufige Planung und Coding müssen praktisch geprüft werden. PrismML berichtet eigene Tool-Calling- und Coding-Benchmarks. Diese sind keine Messungen auf dem Fujitsu. [PrismML-Demo](https://github.com/PrismML-Eng/Bonsai-demo) · [llama.cpp b11556](https://github.com/ggml-org/llama.cpp/releases/tag/b11556)

Ollama bleibt der funktionierende Pfad. Der Entwicklungsplan sieht einen gemeinsamen Providervertrag für Ollama und lokale OpenAI-kompatible Endpunkte vor. Für die spätere Gegenprobe dieselben deutschen Aufgaben und Tools verwenden, zuerst 4.096 Kontext und einen Slot. Getrennt messen: Kaltstart, Zeit bis zur ersten Ausgabe, Gesamtzeit, CPU, Spitzen-RSS und KV-Cache. Die Build-Umgebung hatte für die kleinste passende GGUF-Datei keinen ausreichenden freien Speicher. Bonsai wurde in diesem Schritt anhand der Herstellerdaten untersucht und noch nicht ausgeführt.
