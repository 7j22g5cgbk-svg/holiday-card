# Holiday card 2026

A holiday e-card: one link per person, a gold-on-green Art Deco card that draws itself, then opens.

## Link options

`https://YOUR-NAME.github.io/holiday-card/?n=Anna&l=de&t=client`

| Part | Values | If missing |
|---|---|---|
| `n` name | any text (ü, é, apostrophes, spaces are fine) | "Hello," |
| `l` language | `en`, `de` | `en` |
| `t` tone | `friend`, `client` | friend text |

No tracking, no cookies, no analytics. Names live only in the link.

## Put it online (GitHub Pages), step by step

You need a free GitHub account. The site is public, so never put real names or numbers in this folder
(`recipients.csv` and `links.csv` are ignored by Git on purpose).

1. In GitHub Desktop: **File > Add Local Repository**, choose `~/Projekte/holiday-card`.
2. Click **Publish repository**. Name: `holiday-card`. Untick "Keep this code private" (free Pages needs a public repo). Publish.
3. On github.com open the new repository: **Settings > Pages**. Under "Build and deployment" choose **Deploy from a branch**, branch **main**, folder **/ (root)**, **Save**.
4. Wait 1 to 2 minutes. The page shows your address: `https://YOUR-NAME.github.io/holiday-card/`.
5. Back in Terminal, put that address into the files (replace the address with yours):
   `cd ~/Projekte/holiday-card && python3 tools/set_site.py https://YOUR-NAME.github.io/holiday-card/`
6. In GitHub Desktop: tick the changed files (`site.txt`, `index.html`, `email-snippet.html`), write a message such as "Set site address", **Commit to main**, then **Push origin**. Wait 1 to 2 minutes again.
7. Check: open `https://YOUR-NAME.github.io/holiday-card/assets/og.png` in a browser. The card picture must show.
8. Send yourself one link in WhatsApp first: `https://YOUR-NAME.github.io/holiday-card/?n=Test&l=en&t=friend`. The preview picture appears after a few seconds. If WhatsApp shows an old or empty preview, add `&v=2` to the link; WhatsApp remembers previews.

## Send to everyone

1. Copy `recipients.example.csv` to `recipients.csv` and fill in: name, language (`en`/`de`), tone (`friend`/`client`), channel (just a note for you).
2. `python3 tools/make_links.py` prints one personal link per line and writes `links.csv`.
3. Send each person their link (see below).

### WhatsApp or SMS

Paste the link into the chat. WhatsApp shows the card picture as a preview after a few seconds.

### Email

1. Open `email-snippet.html` in a text editor (TextEdit works). Use Find and Replace to change `{{LINK}}` into the person's link. Save a copy under a new name; keep the original untouched.
2. Open that copy in Safari or Chrome. Select all (Cmd+A), copy (Cmd+C), paste into a new email in Apple Mail or Gmail.
3. Write your own line above it, then send. Send one to yourself first.

The reader sees the card picture, an "Open your card" button and the plain link. Any of them opens the animated card in the browser.
The animation does not play inside the email. Outlook and some others hide pictures until the reader allows them; the button and link still work.

### No link, or no internet

Attach `assets/card-en.png` or `assets/card-de.png` (cover), or the `-inside` versions (message). They are still pictures with no name in them.

## Change the wording or look

- Wording and your name: `assets/texts.js` (change `FROM` for the sign-off).
- Card artwork: `python3 tools/make_card.py` then `python3 tools/build_page.py` and `python3 tools/compose.py`.

## Safety guard

`tools/guard.sh` checks every commit and every push and stops them if they would publish something private:
real recipient lists (`recipients.csv`, `links.csv`), keys and passwords, email addresses, phone numbers,
computer paths, files larger than 2 MB, files outside the publish list, and a git email that is not a no-reply address.
It is switched on by `sh tools/install_hook.sh` (already done on this Mac; repeat it if you copy the repository to another computer).
Do not tick "bypass commit hooks" in GitHub Desktop. The push check still runs, but the commit check would be skipped.
If the guard blocks a file you really want to publish, add its path to the list in `tools/guard.sh`.
