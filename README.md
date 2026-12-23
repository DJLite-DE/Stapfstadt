# Stapfstadt 🥾🏙️
Aufbau-Abenteuer mit einer Stadt, die laufen kann (Windows). Version: siehe `VERSION`.

- `src/` Quellcode des Spiels, `game/` fertig gebaute Spieldateien, `main.go` Windows-Starter mit Updater
- Spiel bauen: `npm install`, dann `./spiel-bauen.sh`
- `musik/` Noten und Tonstudio (Python). Die Musik ist eigens geschrieben und mit Aufnahmen aus „VSCO 2 Community Edition“ gespielt (gemeinfrei, CC0). Zum Neubauen die Sammlung laden und `VSCO=Pfad python3 stuecke.py` starten.
- Neue Version veröffentlichen: `VERSION` und `NEU.txt` ändern und nach `main` pushen. GitHub baut die .exe und legt sie in den Branch `updates`. Dort holt sich das Spiel seine Updates.
- Spielstände liegen unter `%LOCALAPPDATA%\Stapfstadt`
