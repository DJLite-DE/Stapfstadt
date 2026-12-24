// Stapfstadt – Windows-Starter mit Updater
// Startet einen kleinen Server nur auf diesem PC (127.0.0.1), öffnet das Spiel
// in einem eigenen Edge-Fenster und kann sich selbst aktualisieren.
package main

import (
	"crypto/sha256"
	"embed"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"log"
	"mime"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
)

//go:embed game
var gameFiles embed.FS

// Version wird beim Bauen gesetzt (-ldflags "-X main.Version=1.0.0")
var Version = "1.0.0"

// UpdateURL zeigt auf version.json der neuesten Version (leer = Updater aus)
var UpdateURL = ""

const port = 47823

type updateInfo struct {
	Version string `json:"version"`
	URL     string `json:"url"`
	SHA256  string `json:"sha256"`
	Notes   string `json:"notes"`
}

var (
	dataDir  string
	lastPing = time.Now()
	pingMu   sync.Mutex
	browser  *exec.Cmd
	quitting = make(chan struct{})
	quitOnce sync.Once
	origin   = fmt.Sprintf("http://127.0.0.1:%d", port)
	client   = &http.Client{Timeout: 90 * time.Second}
)

func main() {
	base := os.Getenv("LOCALAPPDATA")
	if base == "" {
		base, _ = os.UserCacheDir()
	}
	dataDir = filepath.Join(base, "Stapfstadt")
	_ = os.MkdirAll(dataDir, 0o755)
	if f, err := os.OpenFile(filepath.Join(dataDir, "log.txt"), os.O_CREATE|os.O_WRONLY|os.O_TRUNC, 0o644); err == nil {
		log.SetOutput(f)
	}
	log.Printf("Stapfstadt %s startet", Version)

	exe, _ := os.Executable()
	_ = os.Remove(exe + ".old") // Rest vom letzten Update aufräumen

	ln, err := listen()
	if err != nil {
		// Läuft schon? Dann einfach noch ein Fenster öffnen.
		log.Printf("Port belegt: %v", err)
		openWindow()
		return
	}

	// Feste Typen, weil die Windows-Registry .js manchmal falsch meldet.
	_ = mime.AddExtensionType(".js", "text/javascript; charset=utf-8")
	_ = mime.AddExtensionType(".html", "text/html; charset=utf-8")
	_ = mime.AddExtensionType(".mp3", "audio/mpeg")
	_ = mime.AddExtensionType(".woff2", "font/woff2")
	game, err := fs.Sub(gameFiles, "game")
	if err != nil {
		log.Fatal(err)
	}
	static := http.FileServer(http.FS(game))

	mux := http.NewServeMux()
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Cache-Control", "no-store")
		static.ServeHTTP(w, r)
	})
	mux.HandleFunc("/api/version", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, map[string]any{"version": Version, "updates": UpdateURL != ""})
	})
	mux.HandleFunc("/api/ping", func(w http.ResponseWriter, r *http.Request) {
		pingMu.Lock()
		lastPing = time.Now()
		pingMu.Unlock()
		w.WriteHeader(http.StatusNoContent)
	})
	// Fehlerberichte des Spiels landen nur auf diesem PC in fehler.txt
	mux.HandleFunc("/api/fehler", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost || r.Header.Get("X-Stapfstadt") == "" {
			http.Error(w, "nicht erlaubt", http.StatusForbidden)
			return
		}
		b, _ := io.ReadAll(io.LimitReader(r.Body, 16<<10))
		p := filepath.Join(dataDir, "fehler.txt")
		if st, err := os.Stat(p); err == nil && st.Size() > 512<<10 {
			_ = os.Remove(p)
		}
		if f, err := os.OpenFile(p, os.O_CREATE|os.O_WRONLY|os.O_APPEND, 0o644); err == nil {
			_, _ = f.Write(append(b, '\n'))
			_ = f.Close()
		}
		w.WriteHeader(http.StatusNoContent)
	})
	mux.HandleFunc("/api/update/check", func(w http.ResponseWriter, r *http.Request) {
		info, err := fetchInfo()
		if err != nil {
			writeJSON(w, map[string]any{"available": false, "error": err.Error()})
			return
		}
		writeJSON(w, map[string]any{"available": newer(info.Version, Version), "version": info.Version, "notes": info.Notes, "current": Version})
	})
	mux.HandleFunc("/api/update/apply", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost || !own(r) {
			http.Error(w, "nicht erlaubt", http.StatusForbidden)
			return
		}
		if err := applyUpdate(exe); err != nil {
			log.Printf("Update fehlgeschlagen: %v", err)
			writeJSON(w, map[string]any{"ok": false, "error": err.Error()})
			return
		}
		writeJSON(w, map[string]any{"ok": true})
		go func() {
			time.Sleep(1500 * time.Millisecond)
			if browser != nil && browser.Process != nil {
				_ = browser.Process.Kill()
				time.Sleep(700 * time.Millisecond)
			}
			_ = ln.Close()
			if err := exec.Command(exe).Start(); err != nil {
				log.Printf("Neustart fehlgeschlagen: %v", err)
			}
			quit()
		}()
	})
	mux.HandleFunc("/api/quit", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost || r.Header.Get("X-Stapfstadt") == "" {
			http.Error(w, "nicht erlaubt", http.StatusForbidden)
			return
		}
		w.WriteHeader(http.StatusNoContent)
		go func() {
			time.Sleep(200 * time.Millisecond)
			if browser != nil && browser.Process != nil {
				_ = browser.Process.Kill()
			}
			_ = ln.Close()
			quit()
		}()
	})

	saveAPI(mux)

	go func() { _ = http.Serve(ln, guard(mux)) }()

	owned := openWindow()
	go watchdog(owned)
	<-quitting
	log.Print("Beendet")
}

// guard lässt nur Anfragen an genau diese Adresse durch (Schutz vor fremden Webseiten).
func guard(h http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if "http://"+r.Host != origin {
			http.Error(w, "nicht erlaubt", http.StatusForbidden)
			return
		}
		h.ServeHTTP(w, r)
	})
}

func own(r *http.Request) bool {
	return r.Header.Get("X-Stapfstadt") != "" || r.Header.Get("Origin") == origin
}

var saveMu sync.Mutex

func slotFile(r *http.Request) (string, bool) {
	n, err := strconv.Atoi(r.URL.Query().Get("slot"))
	if err != nil || n < 0 || n > 2 {
		return "", false
	}
	return filepath.Join(dataDir, fmt.Sprintf("spielstand%d.json", n+1)), true
}

// readSave liest einen Spielstand, notfalls aus der Sicherung.
func readSave(p string) json.RawMessage {
	for _, f := range []string{p, p + ".bak"} {
		if b, err := os.ReadFile(f); err == nil && json.Valid(b) {
			return b
		}
	}
	return json.RawMessage("null")
}

// saveAPI speichert die Spielstände als Dateien, damit sie Updates überstehen.
func saveAPI(mux *http.ServeMux) {
	mux.HandleFunc("/api/saves", func(w http.ResponseWriter, r *http.Request) {
		saveMu.Lock()
		defer saveMu.Unlock()
		l := make([]json.RawMessage, 3)
		for i := range l {
			l[i] = readSave(filepath.Join(dataDir, fmt.Sprintf("spielstand%d.json", i+1)))
		}
		writeJSON(w, l)
	})
	mux.HandleFunc("/api/save", func(w http.ResponseWriter, r *http.Request) {
		p, ok := slotFile(r)
		if !ok || !own(r) {
			http.Error(w, "nicht erlaubt", http.StatusForbidden)
			return
		}
		saveMu.Lock()
		defer saveMu.Unlock()
		switch r.Method {
		case http.MethodPost:
			b, err := io.ReadAll(io.LimitReader(r.Body, 8<<20))
			if err != nil || !json.Valid(b) {
				http.Error(w, "kaputt", http.StatusBadRequest)
				return
			}
			if err := os.WriteFile(p+".neu", b, 0o644); err != nil {
				http.Error(w, err.Error(), http.StatusInternalServerError)
				return
			}
			_ = os.Remove(p + ".bak")
			_ = os.Rename(p, p+".bak")
			if err := os.Rename(p+".neu", p); err != nil {
				http.Error(w, err.Error(), http.StatusInternalServerError)
				return
			}
			writeJSON(w, map[string]bool{"ok": true})
		case http.MethodDelete:
			_ = os.Remove(p)
			_ = os.Remove(p + ".bak")
			writeJSON(w, map[string]bool{"ok": true})
		default:
			http.Error(w, "nicht erlaubt", http.StatusMethodNotAllowed)
		}
	})
}

func quit() { quitOnce.Do(func() { close(quitting) }) }

// listen versucht den festen Port (damit Rekorde gespeichert bleiben).
func listen() (net.Listener, error) {
	var err error
	for i := 0; i < 20; i++ {
		var ln net.Listener
		ln, err = net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", port))
		if err == nil {
			return ln, nil
		}
		// Läuft schon ein Stapfstadt? Andere Version beenden, gleiche Version wiederverwenden.
		c := &http.Client{Timeout: time.Second}
		if resp, e := c.Get(origin + "/api/version"); e == nil {
			var v struct{ Version string }
			_ = json.NewDecoder(resp.Body).Decode(&v)
			resp.Body.Close()
			if v.Version == Version {
				return nil, errors.New("Stapfstadt läuft bereits")
			}
			req, _ := http.NewRequest(http.MethodPost, origin+"/api/quit", nil)
			req.Header.Set("X-Stapfstadt", "1")
			if r2, e2 := c.Do(req); e2 == nil {
				r2.Body.Close()
			}
			log.Printf("Andere Version %s läuft – wird beendet", v.Version)
		}
		time.Sleep(300 * time.Millisecond)
	}
	return nil, err
}

func edgePath() string {
	for _, base := range []string{os.Getenv("ProgramFiles(x86)"), os.Getenv("ProgramFiles"), os.Getenv("LOCALAPPDATA")} {
		if base == "" {
			continue
		}
		p := filepath.Join(base, "Microsoft", "Edge", "Application", "msedge.exe")
		if _, err := os.Stat(p); err == nil {
			return p
		}
	}
	return ""
}

// openWindow öffnet das Spiel. true = wir besitzen das Fenster (Edge-Prozess).
func openWindow() bool {
	url := origin + "/"
	if edge := edgePath(); edge != "" {
		browser = exec.Command(edge,
			"--app="+url,
			"--user-data-dir="+filepath.Join(dataDir, "fenster"),
			"--window-size=1400,900",
			"--no-first-run", "--no-default-browser-check",
			"--disable-features=Translate",
			"--autoplay-policy=no-user-gesture-required",
			"--start-maximized",
			"--ignore-gpu-blocklist",
			"--force_high_performance_gpu")
		if err := browser.Start(); err == nil {
			return true
		}
		log.Print("Edge konnte nicht gestartet werden, nehme Standardbrowser")
	}
	browser = nil
	_ = exec.Command("rundll32", "url.dll,FileProtocolHandler", url).Start()
	return false
}

// watchdog beendet den Starter, wenn das Spielfenster zu ist.
func watchdog(owned bool) {
	if owned && browser != nil {
		start := time.Now()
		_ = browser.Wait()
		if time.Since(start) > 5*time.Second {
			quit()
			return
		}
		// Edge hat an ein schon offenes Fenster übergeben -> Heartbeat nutzen
	}
	for {
		time.Sleep(5 * time.Second)
		pingMu.Lock()
		idle := time.Since(lastPing)
		pingMu.Unlock()
		if idle > 3*time.Minute {
			quit()
			return
		}
	}
}

func fetchInfo() (*updateInfo, error) {
	if UpdateURL == "" {
		return nil, errors.New("keine Update-Quelle eingerichtet")
	}
	resp, err := client.Get(UpdateURL)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		return nil, fmt.Errorf("Update-Server antwortet mit %d", resp.StatusCode)
	}
	var info updateInfo
	if err := json.NewDecoder(io.LimitReader(resp.Body, 1<<16)).Decode(&info); err != nil {
		return nil, err
	}
	return &info, nil
}

func applyUpdate(exe string) error {
	info, err := fetchInfo()
	if err != nil {
		return err
	}
	if !newer(info.Version, Version) {
		return errors.New("schon aktuell")
	}
	if !strings.HasPrefix(info.URL, "https://") {
		return errors.New("ungültige Download-Adresse")
	}
	resp, err := client.Get(info.URL)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		return fmt.Errorf("Download fehlgeschlagen (%d)", resp.StatusCode)
	}
	tmp := exe + ".new"
	f, err := os.Create(tmp)
	if err != nil {
		return err
	}
	h := sha256.New()
	n, err := io.Copy(io.MultiWriter(f, h), io.LimitReader(resp.Body, 200<<20))
	f.Close()
	if err != nil {
		os.Remove(tmp)
		return err
	}
	if n < 500_000 {
		os.Remove(tmp)
		return errors.New("Download unvollständig")
	}
	if info.SHA256 != "" && !strings.EqualFold(hex.EncodeToString(h.Sum(nil)), info.SHA256) {
		os.Remove(tmp)
		return errors.New("Prüfsumme stimmt nicht – Update abgebrochen")
	}
	_ = os.Chmod(tmp, 0o755)
	_ = os.Remove(exe + ".old")
	if err := os.Rename(exe, exe+".old"); err != nil {
		os.Remove(tmp)
		return fmt.Errorf("alte Version lässt sich nicht ersetzen: %v", err)
	}
	if err := os.Rename(tmp, exe); err != nil {
		_ = os.Rename(exe+".old", exe)
		return err
	}
	log.Printf("Update auf %s installiert", info.Version)
	return nil
}

func newer(a, b string) bool {
	pa, pb := strings.Split(strings.TrimPrefix(a, "v"), "."), strings.Split(strings.TrimPrefix(b, "v"), ".")
	for i := 0; i < 3; i++ {
		var x, y int
		if i < len(pa) {
			x, _ = strconv.Atoi(pa[i])
		}
		if i < len(pb) {
			y, _ = strconv.Atoi(pb[i])
		}
		if x != y {
			return x > y
		}
	}
	return false
}

func writeJSON(w http.ResponseWriter, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Cache-Control", "no-store")
	_ = json.NewEncoder(w).Encode(v)
}
