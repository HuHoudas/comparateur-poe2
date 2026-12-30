// Comparateur de builds PoE 2 : sert la page sur ce PC uniquement et l'ouvre dans une fenêtre.
// Les mises à jour ne remplacent que la page et ses données, jamais cet exécutable.
package main

import (
	"crypto/sha1"
	"crypto/sha256"
	"embed"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"net"
	"net/http"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"runtime"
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

const lanceur = 1 // augmenter seulement si la page a besoin d'un nouvel exe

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

func prend(c *http.Client, n string, max int64) ([]byte, error) { return lireURL(c, source+n, max) }

func lireURL(c *http.Client, u string, max int64) ([]byte, error) {
	r, err := c.Get(u)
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

// images de fond : dossier « images/<ascendance> » à côté de l'exe, sinon le même dossier du dépôt
var (
	arbre   = "https://api.github.com/repos/HuHoudas/comparateur-poe2/git/trees/main?recursive=1"
	depot   = "https://raw.githubusercontent.com/HuHoudas/comparateur-poe2/main/"
	index   = map[string]entree{}
	indexOK = make(chan struct{})
	nomOK   = regexp.MustCompile(`^[A-Za-z]+( [A-Za-z]+)*$`)
	exts    = map[string]string{".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
)

type entree struct{ Path, Sha string }

const maxImage = 15_000_000

func indexe() {
	defer close(indexOK)
	garde := filepath.Join(dossier(), "images.json")
	var t struct {
		Tree []struct{ Path, Type, Sha string } `json:"tree"`
	}
	b, err := lireURL(&http.Client{Timeout: 7 * time.Second}, arbre, 5_000_000)
	if err != nil || json.Unmarshal(b, &t) != nil || len(t.Tree) == 0 { // hors ligne : dernier état connu
		if b, err = os.ReadFile(garde); err != nil || json.Unmarshal(b, &t) != nil {
			return
		}
	} else if os.MkdirAll(dossier(), 0o755) == nil {
		os.WriteFile(garde, b, 0o644)
	}
	for _, e := range t.Tree {
		p := strings.Split(e.Path, "/")
		if e.Type != "blob" || len(p) != 3 || p[0] != "images" || exts[strings.ToLower(filepath.Ext(p[2]))] == "" || !shaOK.MatchString(e.Sha) {
			continue
		}
		if v, ok := index[p[1]]; !ok || e.Path < v.Path {
			index[p[1]] = entree{e.Path, e.Sha}
		}
	}
}

var shaOK = regexp.MustCompile(`^[0-9a-f]{40}$`)

func fond(nom string) ([]byte, string) {
	if !nomOK.MatchString(nom) {
		return nil, ""
	}
	if x, err := os.Executable(); err == nil {
		d := filepath.Join(filepath.Dir(x), "images", nom)
		l, _ := os.ReadDir(d)
		for _, f := range l {
			t := exts[strings.ToLower(filepath.Ext(f.Name()))]
			if i, e := f.Info(); t == "" || e != nil || !i.Mode().IsRegular() || i.Size() > maxImage {
				continue
			}
			if b, e := os.ReadFile(filepath.Join(d, f.Name())); e == nil {
				return b, t
			}
		}
	}
	<-indexOK
	e, ok := index[nom]
	if !ok {
		return nil, ""
	}
	t := exts[strings.ToLower(filepath.Ext(e.Path))]
	juste := func(b []byte) bool { // empreinte git du fichier
		h := sha1.Sum(append([]byte("blob "+strconv.Itoa(len(b))+"\x00"), b...))
		return hex.EncodeToString(h[:]) == e.Sha
	}
	c := filepath.Join(dossier(), "images", e.Sha)
	if b, err := os.ReadFile(c); err == nil && juste(b) {
		return b, t
	}
	s := strings.Split(e.Path, "/")
	for i := range s {
		s[i] = url.PathEscape(s[i])
	}
	b, err := lireURL(&http.Client{Timeout: time.Minute}, depot+strings.Join(s, "/"), maxImage)
	if err != nil || !juste(b) {
		return nil, ""
	}
	if os.MkdirAll(filepath.Dir(c), 0o755) == nil {
		os.WriteFile(c, b, 0o644)
	}
	return b, t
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
	if r.Host != addr || (r.Method != "GET" && r.Method != "HEAD") {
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
		b, t := fond(n)
		if b == nil {
			http.NotFound(w, r)
			return
		}
		h.Set("Content-Type", t)
		h.Set("Cross-Origin-Resource-Policy", "same-origin")
		w.Write(b)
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
	go http.Serve(l, http.HandlerFunc(handle))
	go majour()
	go indexe()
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
