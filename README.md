# Stapfstadt 🥾🏙️
Aufbau-Abenteuer mit einer Stadt, die laufen kann (Windows). Version: siehe `VERSION`.

- `src/` Quellcode des Spiels, `game/` fertig gebaute Spieldateien, `main.go` Windows-Starter mit Updater
- Spiel bauen: `npm install`, dann `./spiel-bauen.sh`
- Neue Version veröffentlichen: `VERSION` und `NEU.txt` ändern und nach `main` pushen. GitHub baut die .exe und legt sie in den Branch `updates`. Dort holt sich das Spiel seine Updates.
- Spielstände liegen unter `%LOCALAPPDATA%\Stapfstadt`
