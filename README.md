# Sito di supporto di V.A.L.E.

Sito statico (HTML + un solo `style.css`), senza JavaScript, cookie, analytics né risorse esterne. Il font Plus Jakarta Sans è in `fonts/` con la sua licenza (`fonts/OFL.txt`).

## Pagine

| Italiano | Inglese |
|---|---|
| `index.html` | `en/index.html` |
| `pro.html` | `en/pro.html` |
| `supporto.html` | `en/support.html` |
| `privacy.html` | `en/privacy.html` |
| `termini.html` | `en/terms.html` |
| `attribuzioni.html` | `en/attributions.html` |

Più `404.html` (italiano e inglese) e `.nojekyll` (GitHub Pages serve i file così come sono).

## Come si aggiorna

- Si modificano direttamente i file HTML. Header, footer e banner sono ripetuti in ogni pagina: se cambiano, vanno aggiornati in tutte e 12 (più `404.html`), mantenendo il selettore di lingua che punta alla pagina equivalente.
- **Privacy e Termini** sono la conversione in HTML delle bozze nel repository dell'app (`docs/legal/privacy-it.md`, `privacy-en.md`, `termini-it.md`, `terms-en.md`): quando cambiano lì, va aggiornata anche la pagina corrispondente qui (stessa data "Ultimo aggiornamento").
- **Attribuzioni**: l'elenco dei pacchetti segue le dipendenze dirette di `pubspec.yaml` dell'app, con la licenza letta dal file `LICENSE` di ciascun pacchetto. Va rivisto quando si aggiunge o toglie una dipendenza.
- Screenshot e badge degli store vanno aggiunti al posto dei commenti `TODO` in `index.html` e `en/index.html` solo dopo la pubblicazione dell'app.
- Prezzo (14,99 €/anno) e durata della prova (14 giorni) compaiono in home, pagina Pro e Termini.

## Come si toglie il banner "Bozza"

Il banner è un `<div class="draft-banner">` in cima a ogni pagina, con lo stile nella regola `.draft-banner` di `style.css`.

- Per nasconderlo subito ovunque: aggiungere `display: none;` alla regola `.draft-banner`.
- Per toglierlo del tutto: eliminare la regola e le righe con `class="draft-banner"` (`grep -rl draft-banner .`).

Le pagine Privacy e Termini contengono anche la nota "BOZZA … da far rivedere a un professionista" nel testo: va tolta insieme ai campi tra [parentesi quadre], dopo la revisione.

## Controllo dei link

Serve solo Python 3 (nessun pacchetto da installare):

```bash
python3 tools/check_links.py              # link interni: file esistenti e ancore #id, url() nel CSS
python3 tools/check_links.py --external   # anche i link esterni http(s) (HEAD, poi GET; timeout 10 s)
```

Esce con codice 1 se trova errori. Il controllo esterno dipende dalla rete e dai siti di terzi: un errore temporaneo va ricontrollato a mano prima di cambiare un link.

## Anteprima in locale

```bash
python3 -m http.server 8000   # poi apri http://localhost:8000
```

## Pubblicazione

Il sito **non è pubblicato** e il repository non ha remote. Va pubblicato su GitHub Pages solo su indicazione esplicita dell'utente.

Nota: `404.html` usa link relativi; se il sito viene pubblicato in una sottocartella (es. `utente.github.io/vale-site/`), la pagina 404 servita su un percorso annidato può perdere stile e link. Con un dominio dedicato o un sito `utente.github.io` il problema non si presenta.
