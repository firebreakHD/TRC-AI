# Strukturierte Chat-Antworten

Normale Antworten bleiben Markdown. Strukturierte Routen ergänzen die Chat-Nachricht um ein optionales Feld `components`. Die Route liefert und validiert die Komponenten vor dem Speichern. Frühere Nachrichten bleiben lesbar. Aus Rohdaten oder Modelltext entstehen im Browser ausschließlich DOM-Text, sichere HTTP(S)-Links und lokale SVG-Elemente.

| Typ | Daten |
| --- | --- |
| `market` | Kurs mit Einheit, Zeit, Quelle, Kursart, Aktualität, Vergleichsbasis und optionaler Verlaufsreihe |
| `status` | Home-Assistant-Status oder Messwert und aufklappbare Entitätsdetails |
| `news` | Titel, Datum, Kurztext und Originallink |
| `table`, `metric`, `chart` | Vergleichstabelle, Kennzahl, Linien- oder Balkendiagramm |
| `agenda` | Importierte kommende Termine bzw. offene Aufgaben |
| `markdown`, `notice` | Formatierter Text bzw. Hinweise |

Die Quellen bleiben über das bisherige Feld `sources` aufklappbar. Im API-Feld `body` steht weiterhin ein lesbarer Text. Komponenten werden mit der Nachricht gespeichert. Bei einer gemischten Wissens- und Datenantwort erhält der Chat zusätzlichen Text mit den zitierten Wissensbelegen.

## Märkte

`GET /api/v1/intelligence/chats/{chat_id}/messages/{message}/market-history?component=0&period=1m` lädt den Kursverlauf einer gespeicherten Marktkarte. `component` bezeichnet deren nullbasierten Index. Erfordert den Chat- bzw. Admin-Zugang und eine freigegebene Marktdatenroute im aktuellen Profil. Gültige Fenster sind `1w`, `1m`, `3m`, `1y` und `max`. Sie enden am in der Karte gespeicherten Zeitpunkt. Chartdaten werden erst in der Nähe des sichtbaren Bereichs geladen.

Die Berechnung nutzt Preis, Beobachtungszeit und die eindeutig passende Kombination aus Symbol, Anbieter, Währung, Einheit und Kursart. Der Kartenvergleich bezieht sich auf den vorherigen passenden Messpunkt. Das Diagramm zeigt die Veränderung zwischen dem ersten und letzten vorhandenen Punkt im Fenster. Bei unterschiedlichen Feeds sind Spot und historischer Tagesschluss getrennt gekennzeichnet. Fehlende und nur teilweise abgedeckte Fenster sind sichtbar. Lange Serien liefern höchstens 240 vorhandene Messpunkte, einschließlich Anfang und Ende. Dadurch bleiben Abfragen und Anzeige handhabbar. Die Reihe enthält keine interpolierten Kurse. N8n-Importe liefern die Daten wie bisher.

## Home Assistant, Nachrichten und Berichte

Home Assistant greift auf die ausdrücklich freigegebenen Entitäten zu. Eine Verlaufsfrage zu einem numerischen Sensor verwendet die Recorder-API für bis zu 24 Stunden. Die Anzeige benötigt einen ausreichend berechtigten Dienstzugang und tatsächlich gespeicherte Recorder-Daten. Bei fehlendem Verlauf bleibt der aktuelle Messwert sichtbar.

Nachrichten verwenden die importierten Titel, Zusammenfassungen, Zeitstempel und Originaladressen. Berichte zeigen geliefertes Markdown bzw. Klartext. Sie können außerdem typisierte Tabellen, Kennzahlen und Diagramme aus dem Importfeld `payload.components` darstellen. Die aktuell gelieferten Standardberichte enthalten hauptsächlich Text. Für Termine oder offene Aufgaben zuerst das jeweilige Werkzeug unter **Verwaltung → Routing und Assistenten** freigeben. Diese Ansichten verwenden vorhandene PostgreSQL-Importe.

[Chat-System](CHAT_SYSTEM.md) · [API](../contracts/openapi.yaml)
