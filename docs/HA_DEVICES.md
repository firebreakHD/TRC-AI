# Smart Home über TRC und Home Assistant

Installiere zuerst TRC-AI 0.6.0 und die aktualisierte **TRC AI Conversation**-Integration in Core 2026.11. In TRC unter **Netzwerk und Integrationen → Home Assistant** die von TRC erreichbare HA-URL und das vorhandene Home-Assistant-Bearer-Token speichern. Für die Steuerung über Ingress muss das Token zu dem Home-Assistant-Konto gehören, mit dem der Webchat geöffnet wird. Der TRC-Chat-Token der Conversation-Integration ist eine andere Berechtigung.

Unter **Einstellungen → Sprachassistenten → Entitäten freigeben** verwaltet Home Assistant die sichtbaren Geräte. Raumnamen, Etagen, Geräte- und Entitätsnamen sowie Aliase kommen aus den Home-Assistant-Registern. Änderungen werden bei der nächsten Anfrage gelesen. Bei Assist die Bevorzugung lokaler Intents im Profil ausschalten, wenn die Anfrage zuerst die TRC-Werkzeugfreigaben durchlaufen soll. Eine unabhängige native HA-Pipeline kann parallel eingerichtet bleiben.

| Funktion | Voraussetzungen |
| --- | --- |
| Lesende Abfragen | Assist-Freigabe, HA-Leserecht und TRC-Werkzeug **Home Assistant**. Dazu gehören verfügbare Temperaturwerte, Anwesenheit und Gerätezustände. |
| Licht, dimmbare Beleuchtung, Steckdosen, Mediengeräte, Staubsauger und Temperatur-Sollwert | Native Satzübereinstimmung, eindeutiges Ziel oder expliziter Raum bzw. eine Gruppe, HA-Lese- und Steuerungsrecht sowie die Profilfreigaben **Home Assistant** und **Geräte steuern**. Die installierte Integration muss die konkrete Aktion unterstützen. |
| Szenen, Skripte, Schlösser und Abdeckungen einschließlich Garagentoren | Eindeutig benanntes und in Assist freigegebenes Ziel. Entität zusätzlich in **Routing und Assistenten → Home Assistant → Geschützte Ziele** eintragen. Die Aktion läuft erst nach Bestätigung im TRC-Webchat über passenden Ingress. Bestätigungen gelten zwei Minuten und werden einmal verwendet. |
| Alarmanlagen, PIN-Dialoge, freie Serviceaufrufe und benutzerdefinierte Satzaktionen | Direkt in Home Assistant verwaltet. TRC führt sie in dieser Version nicht aus. |

In Assist kann eine von Core identifizierte Person steuern, wenn sowohl sie als auch der HA-Benutzer des Dienst-Tokens die erforderlichen Rechte haben. Ein unzugeordnetes Sprachgerät oder ein direkter Webchat mit TRC-Bearer-Token kann Zustände im freigegebenen Lesebereich des Dienstkontos abrufen. Schreibrechte erfordern eine zugeordnete Identität. Ein zugeordnetes Gerät kann Raumkontext beitragen. Es erweitert keine Rechte. **Nur internes Wissen** führt keine Geräteanfragen aus. Im Webchat gilt der bestätigte HA-Ingress-Benutzer als Identität.

Die bisher gespeicherten Anzeigenamen und Lichtfreigaben bleiben erhalten. Die alten Namen können Statuskarten beschriften. Die alten Lichtfreigaben allein erteilen kein Steuerrecht. TRC prüft die aktuelle Freigabe und Verfügbarkeit vor jeder Aktion und prüft bei einer geschützten Aktion nochmals beim Bestätigen. Fehlgeschlagene oder unterbrochene Ausführungen werden nicht automatisch wiederholt.

## Schnittstellen und Diagnose

Die bestehende Custom Integration registriert einen authentifizierten Home-Assistant-View. Der native Core-Agent erkennt die Sätze mit seinem strikten Intent-Abgleich. Core löst die eingebauten Intent-Slots anhand der Register und der Assist-Freigabe auf. Erkennung und Ausführung sind getrennt. Core gibt für eine erkannte gewöhnliche Aktion einen kurzlebigen einmaligen Auftrag aus. Bei Ausführung prüft es die exakten Ziele und aktuellen Rechte erneut. Bei einer Zeitüberschreitung in der Ausführung prüfe zuerst den Gerätezustand. Der Weiterleitungspfad ruft nie erneut den TRC-Agenten auf und lädt keine Gerätewerkzeuge ins Sprachmodell. Anwesenheit und die eindeutige Frage nach der Raumtemperatur lesen reale freigegebene Zustände direkt.

Core verwaltet die native ereignisbasierte Invalidierung seiner Sprach- und Aliasdaten. TRC liest die Freigaben im Anfragepfad direkt aus Core. TRC verwendet die vorhandenen Register an beiden Zugängen. Die bestehende Routing-Verwaltung zeigt bei Aufruf eine Momentaufnahme mit verfügbaren Geräten, Assist-Freigaben, Räumen, Etagen und Gerätekategorien. Die letzten Aktionszustände stehen im bestehenden Routingverlauf.

[Core-Konversationsagent](https://github.com/home-assistant/core/blob/2026.11.0/homeassistant/components/conversation/default_agent.py) · [Native Zielzuordnung](https://github.com/home-assistant/core/blob/2026.11.0/homeassistant/helpers/intent.py) · [Assist-Freigaben](https://github.com/home-assistant/core/blob/2026.11.0/homeassistant/components/homeassistant/exposed_entities.py)
