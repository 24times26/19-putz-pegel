Baue die Web-App «Putz-Pegel» als eine einzige, vollständige `index.html` (HTML, CSS und JavaScript in einer Datei).

Idee: Schmutz-Pegel pro Raum zeigt, was als Nächstes geputzt werden muss.

Muss (MVP):
- Räume mit Intervall in Tagen
- Pegel = Tage seit Putzen / Intervall, als Fluss-Visual
- Tippen = geputzt
- Eingang verschmutzt an Regentagen schneller (Open-Meteo)
- Liste nach Dringlichkeit

Fertig ist die App, wenn: Ich sehe sofort, welcher Raum dran ist.

Rahmen:
- Mobile-first, funktioniert auf iPhone (Safari) und Android (Chrome), grosse Touch-Flächen
- Oberfläche auf Deutsch (Schweizer Schreibweise, «ss» statt «ß»)
- Kein Build-Schritt, kein eigener Server, kein Login; Bibliotheken nur per CDN, nur wenn nötig
- Daten nur lokal (localStorage oder URL-Parameter)
- Klare Fehlermeldung, wenn eine Berechtigung oder API fehlt
- Öffentliche APIs direkt per `fetch` aus dem Browser (kein eigener Server).

Nicht bauen (kommt später): Aufgaben pro Raum; Familienmitglieder zuordnen; Weihnachtsputz-Modus: alles bis 24.12.; Statistik.

Gib nur den kompletten Inhalt der `index.html` aus.
