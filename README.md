# 🧹 Putz-Pegel

**Tür 19** im App-Adventskalender [24times26](https://github.com/24times26/mng-overview) · Samstag, 19. Dezember 2026 · Lifehelp

> Schmutz-Pegel pro Raum zeigt, was als Nächstes geputzt werden muss.

## MVP / PoC

- [ ] Räume mit Intervall in Tagen
- [ ] Pegel = Tage seit Putzen / Intervall, als Fluss-Visual
- [ ] Tippen = geputzt
- [ ] Eingang verschmutzt an Regentagen schneller (Open-Meteo)
- [ ] Liste nach Dringlichkeit

**Fertig, wenn** Ich sehe sofort, welcher Raum dran ist.

## Optionale Ziel-Funktionen

- [ ] Aufgaben pro Raum
- [ ] Familienmitglieder zuordnen
- [ ] Weihnachtsputz-Modus: alles bis 24.12.
- [ ] Statistik

## Rahmen

- Eine einzelne `index.html`, kein Build-Schritt, läuft im Handy-Browser
- Daten nur lokal (localStorage oder URL), kein Login, kein eigener Server
- Max. 2h aktives Prompting · geschätzt 1.5h
- Technik: api
- Ähnlichster bekannter Titel: 80% Tody

## Bauen

Den Inhalt von [`PROMPT.md`](PROMPT.md) in Claude, ChatGPT oder ein anderes Modell geben und das Ergebnis als `index.html` speichern.

## Log

- Modell(e):
- Aktive Prompting-Zeit:
- Von Hand korrigiert:
- Bester Prompt:
- Link: https://24times26.github.io/19-putz-pegel/
