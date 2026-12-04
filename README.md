# Clean Now · Putz-Pegel

**Tür 19** im App-Adventskalender [24times26](https://github.com/24times26/mng-overview) · Samstag, 19. Dezember 2026 · Lifehelp

[App öffnen](https://24times26.github.io/19-putz-pegel/). Der höchste Putz-Pegel steht oben. Ab 100 % ist ein Raum fällig. Die App übernimmt vorhandene Räume aus dem Browser.

- Tippe auf einen Raum oder auf «Geputzt», um den Pegel zurückzusetzen.
- Wische nach links für «Bearbeiten» und «Löschen». Beim Bearbeiten kannst du auch das Datum der letzten Reinigung korrigieren.
- Wische nach rechts für «Reinigung rückgängig». Das stellt die Zeit vor der letzten Markierung wieder her. Die Option bleibt nach einem Neustart erhalten.
- Alle Aktionen sind auch über das Drei-Punkte-Menü erreichbar.
- Der optionale Regencheck verwendet deinen Standort für eine Abfrage bei Open-Meteo. Browser erlauben Standortzugriff normalerweise auf HTTPS oder localhost. Über die unverschlüsselte Heimnetz-Adresse kann der Regencheck deshalb ausfallen.

Die Oberfläche nutzt die Papierfarbe, Signalpalette und Zuricc-Schriften von [Leave Now](https://github.com/24times26/04-leave-now). Die Schriften stehen unter der [SIL Open Font License](fonts/OFL.txt).

## Haushalt im Heimnetz

GitHub Pages speichert die Räume im jeweiligen Browser. Für eine gemeinsame Liste starte die App auf einem Rechner im Heimnetz. Python 3 und das Repository genügen.

```sh
python3 household.py --bind 0.0.0.0
```

1. Öffne auf den Geräten dieselbe Adresse, zum Beispiel `http://192.168.1.50:8765/`. Verwende die IP des Rechners, auf dem der Server läuft.
2. Wähle beim ersten Gerät **Haushalt → Diese Räume übernehmen**. Gibt es auf der GitHub-Pages-Version schon eine Liste, kannst du sie vor dem Übernehmen exportieren und auf der Heimnetz-Adresse importieren.
3. Öffne dieselbe Adresse auf den anderen Geräten. Sichtbare Browser-Tabs laden Änderungen etwa alle fünf Sekunden. Bei gleichzeitigen Änderungen lädt die App zuerst den neuen Stand. Danach kannst du deine Änderung erneut anwenden.

Die Liste liegt standardmässig in `household.sqlite3`. Mit `--database` kann sie an einem festen Speicherort liegen. Der Server ist für ein vertrautes Heimnetz vorgesehen. Jedes Gerät mit Zugriff kann die Liste lesen und bearbeiten. Nutze dafür keine Portweiterleitung ins Internet.

## Home Assistant

Der Heimnetzserver liefert unter `/api/status` die Anzahl fälliger Räume, den Raum mit dem höchsten Pegel und die einzelnen Pegel. Die Berechnung für Home Assistant verwendet die regulären Intervalle. Der optionale Regenzuschlag bleibt im Browser, der ihn abgefragt hat.

Ergänze in der `configuration.yaml` von Home Assistant einen [REST-Sensor](https://www.home-assistant.io/integrations/rest/) mit der Adresse des Putz-Pegel-Servers. Falls bereits ein `rest:`-Block vorhanden ist, hänge den Eintrag dort an.

```yaml
rest:
  - resource: http://192.168.1.50:8765/api/status
    scan_interval: 60
    sensor:
      - name: Putz-Pegel fällige Räume
        unique_id: putz_pegel_due_rooms
        availability: "{{ value_json.initialized }}"
        value_template: "{{ value_json.due_count }}"
        json_attributes:
          - next_room
          - levels
```

Der Sensor eignet sich für eine Dashboard-Kachel oder eine Erinnerung, sobald die Anzahl fälliger Räume über null steigt.
