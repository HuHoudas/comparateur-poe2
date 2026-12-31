// Comparateur de builds PoE 2 : sert la page sur ce PC uniquement et l'ouvre dans une fenêtre.
// Les mises à jour ne remplacent que la page et ses données, jamais cet exécutable.
package main

import (
	"bytes"
	"crypto/sha256"
	"embed"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"
)

//go:embed www
var www embed.FS

// port fixe : les builds enregistrés dans la fenêtre sont liés à cette adresse
const addr = "127.0.0.1:47821"

// remplaçable à la compilation pour les tests
var source = "https://raw.githubusercontent.com/HuHoudas/comparateur-poe2/main/app/www/"

const lanceur = 2 // augmenter seulement si la page a besoin d'un nouvel exe

type manifeste struct {
	Version  int64 `json:"version"`
	Lanceur  int   `json:"lanceur"`
	Fichiers map[string]struct {
		Sha256 string `json:"sha256"`
		Taille int64  `json:"taille"`
	} `json:"fichiers"`
}

var (
	mu    sync.RWMutex
	pages map[string][]byte // fichiers compressés servis à la page
	mf    manifeste
	info  = make(chan struct{}) // fermé quand il y a quelque chose à annoncer
	quoi  string
)

func dossier() string {
	d, err := os.UserCacheDir()
	if err != nil {
		d = os.TempDir()
	}
	return filepath.Join(d, "ComparateurPoE2")
}

func bon(b []byte, sha string) bool {
	h := sha256.Sum256(b)
	return hex.EncodeToString(h[:]) == sha
}

// charge une version complète : chaque fichier doit correspondre au manifeste
func charge(lire func(string) ([]byte, error)) (m manifeste, p map[string][]byte, err error) {
	b, err := lire("manifest.json")
	if err != nil {
		return
	}
	if err = json.Unmarshal(b, &m); err != nil {
		return
	}
	if m.Fichiers["index.html"].Sha256 == "" {
		return m, nil, errors.New("manifeste incomplet")
	}
	p = map[string][]byte{}
	for n, f := range m.Fichiers {
		if n != filepath.Base(n) || strings.ContainsAny(n, `/\:`) || types[filepath.Ext(n)] == "" {
			return m, nil, errors.New("nom refusé")
		}
		if p[n], err = lire(n + ".gz"); err != nil {
			return m, nil, err
		}
		if !bon(p[n], f.Sha256) {
			return m, nil, errors.New("fichier abîmé : " + n)
		}
	}
	return
}

func prend(c *http.Client, n string, max int64) ([]byte, error) {
	r, err := c.Get(source + n)
	if err != nil {
		return nil, err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return nil, errors.New(r.Status)
	}
	b, err := io.ReadAll(io.LimitReader(r.Body, max+1))
	if err == nil && int64(len(b)) > max {
		err = errors.New("fichier trop gros")
	}
	return b, err
}

// Images de fond. Elles vivent dans un dossier permanent, séparé de l'exe et de la page :
// ni une mise à jour ni un nouveau téléchargement n'y touche.
var (
	nomOK = regexp.MustCompile(`^[A-Za-z]+( [A-Za-z]+)*$`)
	exts  = map[string]string{".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
	noms  = strings.Split("Druid,Oracle,Shaman,Duelist,Master at Arms,Knight,Huntress,Amazon,Spirit Walker,Ritualist,Mercenary,Tactician,Witchhunter,Gemling Legionnaire,Monk,Martial Artist,Invoker,Acolyte of Chayula,Ranger,Deadeye,Pathfinder,Shadow,Assassin,Infiltrator,Sorceress,Stormweaver,Chronomancer,Disciple of Varashta,Warrior,Titan,Warbringer,Smith of Kitava,Witch,Infernalist,Blood Mage,Lich,Abyssal Lich", ",")
)

const maxImage = 15_000_000

func images() string { return filepath.Join(dossier(), "images") }

// images d'un dossier, la plus récente d'abord
func liste(d string) (n []string) {
	l, _ := os.ReadDir(d)
	quand := map[string]time.Time{}
	for _, f := range l {
		if i, e := f.Info(); e == nil && i.Mode().IsRegular() && i.Size() <= maxImage && exts[strings.ToLower(filepath.Ext(f.Name()))] != "" {
			n = append(n, f.Name())
			quand[f.Name()] = i.ModTime()
		}
	}
	sort.SliceStable(n, func(a, b int) bool { return quand[n[a]].After(quand[n[b]]) })
	return
}

// range dans le dossier permanent les images posées à côté de l'exe ; l'original n'est retiré qu'une fois la copie relue
func ranger() {
	for _, n := range noms {
		os.MkdirAll(filepath.Join(images(), n), 0o755)
	}
	x, err := os.Executable()
	if err != nil {
		return
	}
	for _, n := range noms {
		de := filepath.Join(filepath.Dir(x), "images", n)
		for _, f := range liste(de) {
			src, dst := filepath.Join(de, f), filepath.Join(images(), n, f)
			b, err := os.ReadFile(src)
			if err != nil {
				continue
			}
			if v, err := os.ReadFile(dst); err == nil && !bytes.Equal(v, b) { // même nom, autre image
				dst = filepath.Join(images(), n, time.Now().Format("20060102-150405.000-")+f)
			}
			if os.WriteFile(dst, b, 0o644) != nil {
				continue
			}
			if v, err := os.ReadFile(dst); err == nil && bytes.Equal(v, b) {
				if i, err := os.Stat(src); err == nil {
					os.Chtimes(dst, i.ModTime(), i.ModTime())
				}
				os.Remove(src)
			}
		}
	}
}

func fonds(w http.ResponseWriter, r *http.Request, p string) {
	nom, f, un := strings.Cut(p, "/")
	if !nomOK.MatchString(nom) || len(nom) > 40 {
		http.NotFound(w, r)
		return
	}
	d := filepath.Join(images(), nom)
	h := w.Header()
	h.Set("Cross-Origin-Resource-Policy", "same-origin")
	switch {
	case r.Method == "POST" && !un:
		b, err := io.ReadAll(io.LimitReader(r.Body, maxImage+1))
		e := map[string]string{"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}[http.DetectContentType(b)]
		if err != nil || len(b) > maxImage || e == "" {
			http.Error(w, "image refusée", http.StatusBadRequest)
			return
		}
		n := "image-" + strings.Replace(time.Now().Format("20060102-150405.000"), ".", "-", 1) + e
		if os.MkdirAll(d, 0o755) != nil || os.WriteFile(filepath.Join(d, n), b, 0o644) != nil {
			http.Error(w, "écriture impossible", http.StatusInternalServerError)
			return
		}
		h.Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]string{"nom": n})
	case !un:
		h.Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string][]string{"fichiers": liste(d)})
	default:
		for _, n := range liste(d) { // seulement un fichier réellement présent dans le dossier
			if n == f {
				if b, err := os.ReadFile(filepath.Join(d, n)); err == nil {
					h.Set("Content-Type", exts[strings.ToLower(filepath.Ext(n))])
					w.Write(b)
					return
				}
			}
		}
		http.NotFound(w, r)
	}
}

func annonce(q string) { quoi = q; close(info) }

// cherche une version plus récente ; à la moindre erreur, on garde la version actuelle
func majour() {
	c := &http.Client{Timeout: 3 * time.Minute}
	brut, err := prend(c, "manifest.json", 100_000)
	if err != nil {
		return
	}
	var tete manifeste
	if json.Unmarshal(brut, &tete) != nil || tete.Version <= mf.Version {
		return
	}
	if tete.Lanceur > lanceur {
		annonce("lanceur")
		return
	}
	m, p, err := charge(func(n string) ([]byte, error) {
		if n == "manifest.json" {
			return brut, nil
		}
		k := strings.TrimSuffix(n, ".gz")
		if v := pages[k]; v != nil && bon(v, tete.Fichiers[k].Sha256) {
			return v, nil // inchangé
		}
		return prend(c, n, 30_000_000)
	})
	if err != nil {
		return
	}
	mu.Lock()
	pages, mf = p, m
	mu.Unlock()
	// le manifeste est écrit en dernier : une écriture interrompue sera ignorée au prochain lancement
	d := filepath.Join(dossier(), "maj")
	if os.MkdirAll(d, 0o755) == nil {
		os.Remove(filepath.Join(d, "manifest.json"))
		ok := true
		for n, v := range p {
			ok = ok && os.WriteFile(filepath.Join(d, n+".gz"), v, 0o644) == nil
		}
		if ok {
			os.WriteFile(filepath.Join(d, "manifest.json"), brut, 0o644)
		}
	}
	annonce("maj")
}

var open, seen int32
var types = map[string]string{".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".json": "application/json; charset=utf-8", ".txt": "text/plain; charset=utf-8"}

func handle(w http.ResponseWriter, r *http.Request) {
	// écrire ou ouvrir un dossier : seulement depuis notre propre page
	ecrit := r.Method == "POST" && r.Header.Get("Origin") == "http://"+addr && r.Header.Get("X-Comparateur") == "1"
	if r.Host != addr || (r.Method != "GET" && r.Method != "HEAD" && !ecrit) {
		http.Error(w, "refus", http.StatusForbidden)
		return
	}
	h := w.Header()
	h.Set("Cache-Control", "no-cache")
	h.Set("X-Content-Type-Options", "nosniff")
	h.Set("X-Frame-Options", "DENY")
	if r.URL.Path == "/_vivant" { // connexion ouverte tant que la fenêtre existe
		h.Set("Content-Type", "text/event-stream")
		io.WriteString(w, ": ok\n\n")
		if f, ok := w.(http.Flusher); ok {
			f.Flush()
		}
		atomic.AddInt32(&open, 1)
		atomic.StoreInt32(&seen, 1)
		select {
		case <-r.Context().Done():
		case <-info:
			// n'annoncer qu'aux pages ouvertes avant la mise à jour
			mu.RLock()
			v := strconv.FormatInt(mf.Version, 10)
			mu.RUnlock()
			if k, err := r.Cookie("version"); quoi == "lanceur" || err != nil || k.Value != v {
				io.WriteString(w, "event: "+quoi+"\ndata: 1\n\n")
				if f, ok := w.(http.Flusher); ok {
					f.Flush()
				}
			}
			<-r.Context().Done()
		}
		atomic.AddInt32(&open, -1)
		return
	}
	p := strings.TrimPrefix(r.URL.Path, "/")
	if n, ok := strings.CutPrefix(p, "fonds/"); ok {
		fonds(w, r, n)
		return
	}
	if ecrit {
		if p == "ouvrir" && runtime.GOOS == "windows" {
			exec.Command("explorer.exe", images()).Start()
		}
		return
	}
	if p == "" {
		p = "index.html"
	}
	mu.RLock()
	b, v := pages[p], mf.Version
	mu.RUnlock()
	if b == nil {
		http.NotFound(w, r)
		return
	}
	if p == "index.html" {
		http.SetCookie(w, &http.Cookie{Name: "version", Value: strconv.FormatInt(v, 10), Path: "/", HttpOnly: true, SameSite: http.SameSiteStrictMode})
	}
	h.Set("Content-Type", types[filepath.Ext(p)])
	h.Set("Content-Encoding", "gzip")
	w.Write(b)
}

func window(adr string) {
	var c []string
	if runtime.GOOS == "windows" {
		for _, e := range []string{"ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"} {
			if d := os.Getenv(e); d != "" {
				c = append(c, filepath.Join(d, `Microsoft\Edge\Application\msedge.exe`), filepath.Join(d, `Google\Chrome\Application\chrome.exe`))
			}
		}
	}
	if t := os.Getenv("POE2CMP_BROWSER"); t != "" {
		c = []string{t}
	}
	d := dossier()
	for _, x := range c {
		if _, err := os.Stat(x); err == nil {
			a := []string{"--app=" + adr, "--user-data-dir=" + filepath.Join(d, "fenetre"), "--no-first-run", "--no-default-browser-check", "--window-size=1400,950"}
			if exec.Command(x, append(a, strings.Fields(os.Getenv("POE2CMP_ARGS"))...)...).Start() == nil {
				return
			}
		}
	}
	if runtime.GOOS == "windows" { // aucun des deux : navigateur par défaut
		exec.Command("rundll32", "url.dll,FileProtocolHandler", adr).Start()
	}
}

func main() {
	l, err := net.Listen("tcp", addr)
	if err != nil { // déjà lancé : on rouvre seulement la fenêtre
		window("http://" + addr + "/")
		return
	}
	if mf, pages, err = charge(func(n string) ([]byte, error) { return www.ReadFile("www/" + n) }); err != nil {
		panic(err)
	}
	// une mise à jour déjà téléchargée passe avant la version embarquée
	if m, p, e := charge(func(n string) ([]byte, error) { return os.ReadFile(filepath.Join(dossier(), "maj", n)) }); e == nil && m.Version > mf.Version && m.Lanceur <= lanceur {
		mf, pages = m, p
	}
	ranger()
	go http.Serve(l, http.HandlerFunc(handle))
	go majour()
	window("http://" + addr + "/")
	// arrêt 30 s après la fermeture de la fenêtre, ou au bout de 5 min si elle ne s'ouvre jamais
	for idle := 0; ; {
		time.Sleep(10 * time.Second)
		if atomic.LoadInt32(&open) > 0 {
			idle = 0
		} else if idle++; (atomic.LoadInt32(&seen) == 1 && idle >= 3) || idle >= 30 {
			return
		}
	}
}
