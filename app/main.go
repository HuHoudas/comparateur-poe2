// Comparateur de builds PoE 2 : sert la page sur ce PC uniquement et l'ouvre dans une fenêtre.
// La page et ses données se mettent à jour seules. L'exécutable n'est remplacé que si l'utilisateur clique.
package main

import (
	"archive/zip"
	"bytes"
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
var (
	// GitHub garde « main » en cache 5 minutes : on demande d'abord le dernier envoi, puis on lit à cette adresse exacte
	dernier = "https://api.github.com/repos/HuHoudas/comparateur-poe2/commits/main"
	depot   = "https://raw.githubusercontent.com/HuHoudas/comparateur-poe2/"
	ninja   = "https://poe.ninja"
	numero  = "5" // version de l'exe, à augmenter quand ce programme change
	lanceur = 0
)

type manifeste struct {
	Version int64 `json:"version"`
	Lanceur int   `json:"lanceur"` // version minimale de l'exe pour cette page
	Exe     struct {
		Version int    `json:"version"`
		Sha256  string `json:"sha256"`
	} `json:"exe"`
	Fichiers map[string]struct {
		Sha256 string `json:"sha256"`
		Taille int64  `json:"taille"`
	} `json:"fichiers"`
}

var (
	mu     sync.RWMutex
	pages  map[string][]byte // fichiers compressés servis à la page
	mf     manifeste
	info   = make(chan struct{}) // fermé puis remplacé à chaque nouveauté
	exeN   int                   // version de l'exe disponible sur le dépôt
	unSeul sync.Mutex            // une seule vérification à la fois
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

// Code PoB d'un perso sur poe.ninja, à la même adresse que le bouton « Open in PoB » du site.
// La page donne « compte/ligue/perso » ou l'identifiant d'un code partagé, jamais une adresse complète.
func codeNinja(c, id string) (string, string) {
	u := ninja + "/poe2/pob/raw/"
	if id != "" {
		if !codeOK.MatchString(id) {
			return "", "lien"
		}
		u += id
	} else {
		t := strings.Split(c, "/")
		if len(t) != 3 {
			return "", "lien"
		}
		for i, x := range t {
			if x == "" || x == "." || x == ".." || len(x) > 120 {
				return "", "lien"
			}
			t[i] = url.PathEscape(x)
		}
		u += "profile/code/" + strings.Join(t, "/")
	}
	q, err := http.NewRequest("GET", u, nil)
	if err != nil {
		return "", "lien"
	}
	q.Header.Set("User-Agent", "ComparateurPoE2/"+numero+" (+https://github.com/HuHoudas/comparateur-poe2)")
	k := &http.Client{Timeout: 25 * time.Second, CheckRedirect: func(n *http.Request, v []*http.Request) error {
		if len(v) > 3 || n.URL.Host != q.URL.Host {
			return errors.New("redirection")
		}
		return nil
	}}
	r, err := k.Do(q)
	if err != nil {
		return "", "horsligne"
	}
	defer r.Body.Close()
	switch {
	case r.StatusCode == 404:
		return "", "introuvable"
	case r.StatusCode == 429:
		return "", "attente"
	case r.StatusCode != 200:
		return "", "refus"
	}
	b, err := io.ReadAll(io.LimitReader(r.Body, 2_000_000))
	if v := strings.TrimSpace(string(b)); err == nil && corpsOK.MatchString(v) {
		return v, ""
	}
	return "", "refus"
}

var (
	codeOK  = regexp.MustCompile(`^[A-Za-z0-9_-]{1,40}$`)
	corpsOK = regexp.MustCompile(`^[A-Za-z0-9+/_=-]{100,}$`)
)

func annonce() {
	mu.Lock()
	close(info)
	info = make(chan struct{})
	mu.Unlock()
}

var envoi = regexp.MustCompile(`^[0-9a-f]{40}$`)

func entete() (brut []byte, t manifeste, racine string, err error) {
	c := &http.Client{Timeout: 20 * time.Second}
	racine = depot + "main/"
	if q, e := http.NewRequest("GET", dernier, nil); e == nil {
		q.Header.Set("Accept", "application/vnd.github.sha")
		if r, e := c.Do(q); e == nil {
			b, _ := io.ReadAll(io.LimitReader(r.Body, 100))
			r.Body.Close()
			if v := strings.TrimSpace(string(b)); r.StatusCode == 200 && envoi.MatchString(v) {
				racine = depot + v + "/"
			}
		}
	}
	if brut, err = lireURL(c, racine+"app/www/manifest.json", 100_000); err == nil {
		err = json.Unmarshal(brut, &t)
	}
	return
}

// cherche une version plus récente ; à la moindre erreur, on garde la version actuelle.
// Renvoie "ajour", "page", "exe", "horsligne" ou "erreur".
func majour() string {
	unSeul.Lock()
	defer unSeul.Unlock()
	brut, tete, racine, err := entete()
	if err != nil {
		return "horsligne"
	}
	mu.Lock()
	exeN = tete.Exe.Version
	mu.Unlock()
	neuf := exeN > lanceur
	if tete.Version <= mf.Version || tete.Lanceur > lanceur {
		if neuf {
			annonce()
			return "exe"
		}
		return "ajour"
	}
	c := &http.Client{Timeout: 3 * time.Minute}
	m, p, err := charge(func(n string) ([]byte, error) {
		if n == "manifest.json" {
			return brut, nil
		}
		k := strings.TrimSuffix(n, ".gz")
		if v := pages[k]; v != nil && bon(v, tete.Fichiers[k].Sha256) {
			return v, nil // inchangé
		}
		return lireURL(c, racine+"app/www/"+n, 30_000_000)
	})
	if err != nil {
		return "erreur"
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
	annonce()
	if neuf {
		return "exe"
	}
	return "page"
}

// remplace l'exe, à la demande de l'utilisateur. L'ancien est gardé jusqu'au prochain lancement réussi.
func majExe() (string, error) {
	unSeul.Lock()
	defer unSeul.Unlock()
	_, t, racine, err := entete()
	if err != nil {
		return "", err
	}
	if t.Exe.Version <= lanceur {
		return "", errors.New("déjà à jour")
	}
	b, err := lireURL(&http.Client{Timeout: 5 * time.Minute}, racine+"telecharger/ComparateurPoE2.zip", 60_000_000)
	if err != nil {
		return "", err
	}
	if !bon(b, t.Exe.Sha256) {
		return "", errors.New("téléchargement abîmé")
	}
	z, err := zip.NewReader(bytes.NewReader(b), int64(len(b)))
	if err != nil {
		return "", err
	}
	f, err := z.Open("ComparateurPoE2.exe")
	if err != nil {
		return "", err
	}
	defer f.Close()
	prog, err := io.ReadAll(io.LimitReader(f, 120_000_000))
	if err != nil {
		return "", err
	}
	x, err := os.Executable()
	if err != nil {
		return "", err
	}
	if v, err := filepath.EvalSymlinks(x); err == nil {
		x = v
	}
	if err = os.WriteFile(x+".neuf", prog, 0o755); err != nil {
		return "", err
	}
	os.Remove(x + ".ancien")
	if err = os.Rename(x, x+".ancien"); err != nil { // Windows permet de renommer un exe en marche, pas de l'écraser
		os.Remove(x + ".neuf")
		return "", err
	}
	if err = os.Rename(x+".neuf", x); err != nil {
		os.Rename(x+".ancien", x)
		return "", err
	}
	return x, nil
}

func relance(x string) {
	time.Sleep(400 * time.Millisecond) // laisse partir la réponse à la page
	ecoute.Close()
	if exec.Command(x, "-relance").Start() != nil {
		os.Rename(x, x+".neuf")
		os.Rename(x+".ancien", x)
		exec.Command(x, "-relance").Start()
	}
	os.Exit(0)
}

var ecoute net.Listener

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
		for {
			mu.RLock()
			ch, v, e := info, strconv.FormatInt(mf.Version, 10), exeN
			mu.RUnlock()
			if e > lanceur {
				io.WriteString(w, "event: exe\ndata: 1\n\n")
			} else if k, err := r.Cookie("version"); err != nil || k.Value != v { // page ouverte avant la mise à jour
				io.WriteString(w, "event: maj\ndata: 1\n\n")
			}
			if f, ok := w.(http.Flusher); ok {
				f.Flush()
			}
			select {
			case <-ch:
				continue
			case <-r.Context().Done():
			}
			break
		}
		atomic.AddInt32(&open, -1)
		return
	}
	p := strings.TrimPrefix(r.URL.Path, "/")
	if n, ok := strings.CutPrefix(p, "fonds/"); ok {
		fonds(w, r, n)
		return
	}
	if p == "etat" {
		mu.RLock()
		defer mu.RUnlock()
		h.Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]any{"page": mf.Version, "exe": lanceur, "exeDispo": exeN})
		return
	}
	if ecrit {
		h.Set("Content-Type", "application/json")
		rep := map[string]any{}
		switch p {
		case "ouvrir":
			if runtime.GOOS == "windows" {
				exec.Command("explorer.exe", images()).Start()
			}
		case "ninja":
			v, e := codeNinja(r.URL.Query().Get("c"), r.URL.Query().Get("id"))
			rep["code"], rep["erreur"] = v, e
		case "verifier":
			rep["etat"] = majour()
		case "maj-exe":
			x, err := majExe()
			if err != nil {
				rep["erreur"] = err.Error()
			} else {
				rep["ok"] = true
				defer func() { go relance(x) }()
			}
		}
		json.NewEncoder(w).Encode(rep)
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
	lanceur, _ = strconv.Atoi(numero)
	apres := len(os.Args) > 1 && os.Args[1] == "-relance" // la fenêtre est déjà ouverte
	l, err := net.Listen("tcp", addr)
	for n := 0; apres && err != nil && n < 50; n++ {
		time.Sleep(200 * time.Millisecond)
		l, err = net.Listen("tcp", addr)
	}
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
	ecoute = l
	if x, err := os.Executable(); err == nil {
		go func() {
			time.Sleep(3 * time.Second)
			os.Remove(x + ".ancien")
		}()
	}
	ranger()
	go http.Serve(l, http.HandlerFunc(handle))
	go majour()
	if !apres {
		window("http://" + addr + "/")
	}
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
