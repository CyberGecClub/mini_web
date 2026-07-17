# Mini Browser (Flask + SQLite)

A small self-contained "browser" web app: a Flask backend with a SQLite
database for persistent history/bookmarks, and a frontend toolbar that
drives an `<iframe>` viewport.

## Run it

```bash
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## What's functional

- **Address bar** — type a URL or plain search term, press Enter or click **Go**.
  Bare terms (no dot, has a space) are routed to a Google search; anything
  else is treated as a URL (`https://` is added automatically if missing).
- **Back / Forward** — a real per-tab navigation stack (array + index), not
  just `history.back()` on the iframe (which browsers block cross-origin
  anyway).
- **Reload** — re-sets the iframe's `src`.
- **Home** — jumps to `example.com`.
- **Bookmark (☆/★)** — POSTs/DELETEs `/api/bookmarks`, backed by a SQLite
  table with a `UNIQUE` constraint on URL.
- **History panel (🕘)** — every navigation is logged to a SQLite `history`
  table via `POST /api/history`; the panel lists the last 100 visits and
  lets you clear them or click back into any entry.
- **Bookmarks panel (📑)** — lists/removes saved bookmarks from SQLite.
- **Quick-link chips** — one-click jumps to sites that are known to allow
  iframe embedding.

## The one thing no code can fix

Real sites (Google search results page, YouTube, most banks, etc.) send an
`X-Frame-Options` or `Content-Security-Policy: frame-ancestors` response
header that tells *every* browser to refuse to render them inside someone
else's page — that's a security feature of the target site, enforced by the
browser itself, not a bug in this app. When that happens here, the app
detects the stalled load and shows a "this site refused to connect" panel
with a button to open the real URL in a normal new tab instead.

Sites that generally *do* allow framing and are good for testing:
`example.com`, `httpbin.org`, `www.w3.org`, most Wikipedia article pages.

## API

| Method | Route                        | Purpose                     |
|--------|-------------------------------|------------------------------|
| GET    | `/api/history`                | Last 100 visited URLs        |
| POST   | `/api/history`                | Log a visit `{url, title}`   |
| DELETE | `/api/history`                | Clear all history             |
| GET    | `/api/bookmarks`              | List bookmarks                |
| POST   | `/api/bookmarks`              | Add a bookmark `{url, title}` |
| DELETE | `/api/bookmarks/<id>`         | Remove a bookmark by id       |
| DELETE | `/api/bookmarks/by-url`       | Remove a bookmark by URL      |

## Project layout

```
mini_browser/
├── app.py               Flask app + SQLite schema/API
├── requirements.txt
└── templates/
    └── index.html        Single file: markup + inline <style> + inline <script>
```

`index.html` is one self-contained file (styles and JS inlined, same as your
original), rendered by Flask's `render_template()`. It still talks to the
SQLite-backed API for history/bookmarks via `fetch()` — the single-file
part is just presentation, the persistence is still real.
