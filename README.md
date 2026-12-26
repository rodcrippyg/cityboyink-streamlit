# City Boy Ink — Streamlit version

The approved City Boy Ink website rebuild (Look 1, approved Dec 25, 2026),
rebuilt natively as a Streamlit app so it can be hosted on Streamlit Cloud
behind a shareable link. Same content, same style, same five visitor themes
(Theme 1 = the shop's own colors) — no prices anywhere.

Content lives in `data.py` (verbatim from the approved showing copy);
`app.py` is the renderer; media ships in `static/`.

## The booking form in this build

The form validates entries and shows the on-screen confirmation, exactly
like the approved preview build. Submissions are held in the visitor's
browser session only — **nothing is sent to a server and requests entered
here are not delivered to the shop.** It is a showing mechanism, not a live
booking channel.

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

- `app.py` — the Streamlit renderer (layout + styles + booking form)
- `data.py` — all site content as data (gallery, services, testimonials, themes)
- `static/` — the shop's own photos, videos, logo, and map image
- `.streamlit/config.toml` — enables static file serving
- `REQUIREMENT-SHEET.md` — the build's requirement sheet
- `proof/` — rendered screenshots from the verification pass
