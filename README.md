# In Memory — Obituary Platform

A Flask web app for submitting, storing, and displaying obituaries, with SEO and
social-media-sharing features built in.

## Stack

- **Framework:** Flask 3 + Flask-SQLAlchemy
- **Database:** SQLite by default (zero setup). MySQL/PostgreSQL supported via `DATABASE_URL`.
- **Frontend:** Server-rendered Jinja templates, plain CSS, vanilla JS for form validation.

## Setup

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app (SQLite database is created automatically on first run)
python app.py
```

Visit **http://127.0.0.1:5000/obituaries** to view the list, or
**http://127.0.0.1:5000/submit** to submit a new obituary.

### Using MySQL or PostgreSQL instead of SQLite

1. Create the database and table using `schema.sql` (open it in MySQL Workbench,
   phpMyAdmin, `psql`, or the CLI — see the file for both MySQL and PostgreSQL syntax).
2. Set the `DATABASE_URL` environment variable before running the app, e.g.:

   ```bash
   export DATABASE_URL="mysql+pymysql://user:password@localhost/obituary_platform"
   python app.py
   ```

## Project structure

```
obituary-platform/
├── app.py                     # Routes: form, submit, listing, detail, sitemap, robots
├── models.py                  # SQLAlchemy Obituary model
├── schema.sql                 # Raw SQL schema (Task 2 deliverable, MySQL/Postgres)
├── requirements.txt
├── templates/
│   ├── base.html               # Shared layout, nav, meta/OG blocks
│   ├── obituary_form.html      # Task 3: submission form
│   ├── view_obituaries.html    # Task 5: listing + pagination
│   ├── obituary_detail.html    # Individual obituary page (SEO/OG/schema.org)
│   ├── sitemap.xml             # Task 6: XML sitemap
│   └── 404.html
└── static/
    ├── css/style.css
    └── js/validate.js          # Task 3: client-side form validation
```

## How each task maps to the code

| Task | Where |
|---|---|
| 1. Environment setup | `requirements.txt`, venv instructions above |
| 2. Database creation | `schema.sql` (manual) — the app also auto-creates the same table via `models.py`/SQLAlchemy on startup |
| 3. HTML form | `templates/obituary_form.html` + `static/css/style.css` + `static/js/validate.js` |
| 4. Submission handler | `POST /submit_obituary` in `app.py` — validates input, generates a unique slug, inserts into the DB, handles DB errors, redirects with a flash confirmation |
| 5. Retrieval/display | `GET /obituaries` in `app.py` + `templates/view_obituaries.html` — paginated, 10 per page |
| 6. SEO / social optimization | See below |
| 7. Testing | See "Testing" below |

## SEO & social media optimization (Task 6)

- **Dynamic meta tags** — title, description, and canonical URL are generated per obituary from its content (`obituary_detail.html`).
- **Open Graph tags** — `og:title`, `og:description`, `og:url`, `og:type` for rich link previews on Facebook/LinkedIn/WhatsApp.
- **Twitter Card tags** — `twitter:card`, `twitter:title`, `twitter:description`.
- **Structured data** — a `schema.org/Person` JSON-LD block on each obituary page (name, birth/death dates, description, URL).
- **Social share buttons** — Facebook, X (Twitter), WhatsApp, and email, pre-filled with the obituary's title and link.
- **Canonical tags** — every page declares its canonical URL to avoid duplicate-content issues.
- **XML sitemap** — served dynamically at `/sitemap.xml`, listing every obituary with its last-modified date.
- **robots.txt** — served at `/robots.txt`, pointing crawlers to the sitemap.
- **Semantic HTML** — `<header>`, `<main>`, `<nav>`, `<footer>`, heading hierarchy (`h1` per obituary name).

## Testing

Manual test checklist (also see `Task 7` in the original brief):

1. Submit a valid obituary → confirm redirect to its detail page and a success message.
2. Submit with a missing/blank required field → confirm the form re-renders with inline + summary errors and no DB row is created.
3. Submit with date of birth after date of death → confirm validation error (client-side and server-side).
4. Two submissions with the same name/year → confirm the second gets a unique slug (`-2`, `-3`, ...) instead of failing.
5. Load `/obituaries` with 11+ records → confirm pagination controls appear and work.
6. Load `/obituaries/<slug>` for a nonexistent slug → confirm a 404 page, not a crash.
7. View page source on a detail page → confirm `og:*` tags, canonical link, and the `schema.org` JSON-LD block are present.
8. Load `/sitemap.xml` and `/robots.txt` → confirm valid XML/plain text output.
9. Click each share button → confirm it opens the correct network with the obituary's title/URL pre-filled.

An automated smoke test covering submit → list → detail → sitemap → 404 was also run against
`app.test_client()` during development to confirm the flow end-to-end before hand-off.

## Notes / known limitations

- No authentication — anyone can submit an obituary. Adding moderation/login is a natural next step if this goes beyond a coursework prototype.
- `date.strftime('%-d')` (no leading zero) is used in a couple of templates for nicer date formatting; this is a Linux/macOS-only strftime flag. On Windows, swap `%-d` for `%#d`.
