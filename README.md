# Clean Now · Putz-Pegel

**Tür 19** im App-Adventskalender [24times26](https://github.com/24times26/mng-overview) · Samstag, 19. Dezember 2026 · Lifehelp

[Open Clean Now](https://24times26.github.io/19-putz-pegel/). The app follows your browser language (EN, DE, FR or ES) and falls back to English. The language picker overrides it for your device.

- The largest card shows the most urgent task. Its colours get louder as urgency increases.
- Add your own task or pick a preset for the lawn, a call to your parents, fresh sheets, dental cleaning, watering plants or paying bills. The intervals and dates are editable.
- Repeating tasks reset when marked done. A one-off task has a deadline and moves to **Completed one-offs** when done.
- Swipe left to edit or delete and right to undo a completion. The three-dot menu also offers these actions.
- Existing cleaning-room lists load as repeating tasks. The optional rain check still gives the entrance a boost when the browser allows location access.

Die Oberfläche nutzt die Papierfarbe, Signalpalette und Zuricc-Schriften von [Leave Now](https://github.com/24times26/04-leave-now). Die Schriften stehen unter der [SIL Open Font License](fonts/OFL.txt).

## Haushalt im Heimnetz

GitHub Pages speichert die Aufgaben im jeweiligen Browser. Für eine gemeinsame Liste starte die App auf einem Rechner im Heimnetz. Python 3 und das Repository genügen.

```sh
python3 household.py --bind 0.0.0.0
```

1. Öffne auf den Geräten dieselbe Adresse, zum Beispiel `http://192.168.1.50:8765/`. Verwende die IP des Rechners, auf dem der Server läuft.
2. Wähle beim ersten Gerät **Haushalt → Diese Aufgaben übernehmen**. Gibt es auf der GitHub-Pages-Version schon eine Liste, kannst du sie vor dem Übernehmen exportieren und auf der Heimnetz-Adresse importieren.
3. Öffne dieselbe Adresse auf den anderen Geräten. Sichtbare Browser-Tabs laden Änderungen etwa alle fünf Sekunden. Bei gleichzeitigen Änderungen lädt die App zuerst den neuen Stand. Danach kannst du deine Änderung erneut anwenden.

Beim Update einer bestehenden Heimnetz-Installation ersetze die App-Dateien und starte den Python-Server neu. Die bisherige SQLite-Datei bleibt erhalten.

Die Liste liegt standardmässig in `household.sqlite3`. Mit `--database` kann sie an einem festen Speicherort liegen. Der Server ist für ein vertrautes Heimnetz vorgesehen. Jedes Gerät mit Zugriff kann die Liste lesen und bearbeiten. Nutze dafür keine Portweiterleitung ins Internet.

## Home Assistant

Der Heimnetzserver liefert unter `/api/status` die Anzahl fälliger Aufgaben, die dringendste Aufgabe und die einzelnen Pegel. Die Berechnung für Home Assistant verwendet die regulären Intervalle und die Fristen einmaliger Aufgaben. Erledigte Einzelaufgaben werden ausgeblendet. Der optionale Regenzuschlag bleibt im Browser, der ihn abgefragt hat.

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
