# JARVIS und FRIDAY

## DEV-Profil

Im DEV-Kanal ist ausschließlich TAU aktiv. Es gibt keine Profilauswahl für JARVIS oder FRIDAY; neue Chats und persönliche Erinnerungen verwenden TAU. JARVIS-/FRIDAY-Chats aus früheren DEV-Versionen bleiben als Verlauf lesbar, sind aber schreibgeschützt. Diese Kanalregel ändert die Profile der Stable-Installation nicht.

| Assistent | Voreinstellung |
| --- | --- |
| JARVIS | Deutsch, sachlich und präzise |
| FRIDAY | Deutsch, freundlich und organisiert |

Beide verwenden dieselbe Intelligence Engine. Modell, Anweisung, Sprache und Werkzeugfreigaben lassen sich je Profil einstellen. Home Assistant verwaltet die tatsächliche Stimme und Pipeline. Die Phase-B-API erkennt ausschließlich `jarvis` und `friday` als aktive Profil-IDs.

Alte Chats mit `general` werden JARVIS zugeordnet. Ihre Nachrichten und das ursprüngliche Profil bleiben erhalten. Die vorherige Profilkonfiguration bleibt als historischer Datensatz gespeichert. Ein Client mit der alten Profil-ID erhält `retired_profile` und kann JARVIS oder FRIDAY auswählen. In Home Assistant erhält der vorhandene Config Entry automatisch die neue Profil-ID. Ein neuer Assist-Agent oder eine neue Pipeline ist für diese Profilmigration nicht erforderlich.

Im Webchat unter **Persönliche Erinnerungen** Informationen ausdrücklich speichern, bearbeiten oder löschen. Der Geltungsbereich ist JARVIS, FRIDAY oder beide. Der Abruf in einem anderen Chat hängt von der jeweiligen Werkzeugfreigabe ab. Das Modell hat keinen Schreibzugriff auf Erinnerungen.
