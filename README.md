# City Boy Ink — Streamlit version

The approved City Boy Ink website rebuild (Look 1, approved Dec 25, 2026),
rebuilt natively as a Streamlit app so it can be hosted on Streamlit Cloud
behind a shareable link. Same content, same style, one permanent theme —
Theme 1, the shop's own colors (the visitor theme switcher was removed
Dec 26, 2026) — no prices anywhere.

Content lives in `data.py` (verbatim from the approved showing copy);
`app.py` is the renderer; media ships in `static/`.

## The booking form in this build

The booking form is a live, request-and-confirm booking channel:

- A submission is transmitted to the app server, validated server-side,
  and **stored in a booking database** — the database record is the
  source of truth for every booking. Each booking gets a unique booking
  reference (`CBI-XXXXXX`).
- The shop is **notified by email** at cityboyink585@gmail.com when SMTP
  is configured (see below). If email is not configured or sending fails,
  the booking is still stored, and its record is stamped
  `queued-not-sent` with the reason — delivery is never claimed that did
  not happen.
- The customer confirmation says the request was **received** and is
  awaiting shop confirmation; the shop calls the customer to confirm a
  time. A submitted request is not a confirmed appointment.
- The owner reviews and manages bookings in the **owner dashboard** at
  `?owner=1` (password-gated): every booking, its full details, and its
  status (`new` → `confirmed` → `done` / `cancelled`).

## Booking configuration (Streamlit secrets or environment)

| Setting | Purpose |
| --- | --- |
| `DATABASE_URL` | `postgres://…` for a managed PostgreSQL database (the production store). Unset → a local SQLite file (`bookings.db`), which is for local proof only — Streamlit Cloud's filesystem is not durable storage. |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS` | Outgoing mail for shop notifications. Optional `SMTP_FROM`, `NOTIFY_TO` (defaults to the shop email). |
| `OWNER_PASSWORD` | Owner dashboard password — the only way in. There is no fallback password: if this is unset, the dashboard stays locked and grants no access to anyone. |

See `REQUIREMENT-SHEET-booking-backend.md` for the full specification and
`BUILD-REPORT-booking-backend.md` for what was proven locally and what
production still needs.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Put it live on Streamlit Cloud (Rod's steps)

1. Create a new **public** GitHub repository named `cityboyink-streamlit`
   (no starter files — this folder is complete).
2. Push this folder to the `main` branch.
3. Go to [share.streamlit.io](https://share.streamlit.io), sign in with
   GitHub, and choose **New app**.
4. Pick the `cityboyink-streamlit` repo, branch `main`, main file
   `app.py`, then **Deploy**.
5. The app goes live at a `*.streamlit.app` address — that is the link to
   show the client. Every later push to `main` redeploys automatically.

## Contents

- `app.py` — the Streamlit renderer (layout + styles + booking form + owner dashboard)
- `bookings.py` — the booking back end (database, validation, notification)
- `data.py` — all site content as data (gallery, services, testimonials, themes)
- `static/` — the shop's own photos, videos, logo, and map image
- `.streamlit/config.toml` — enables static file serving
- `REQUIREMENT-SHEET.md` — the build's requirement sheet
- `proof/` — rendered screenshots from the verification pass
