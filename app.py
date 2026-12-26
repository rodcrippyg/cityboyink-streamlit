"""City Boy Ink — Streamlit rendition of the approved website rebuild.

Look 1, approved by Rod Dec 25, 2026. All content lives in data.py and is
taken verbatim from the approved showing copy. Media ships in static/ and
is served by Streamlit's static file serving.

The booking form is a showing mechanism: submissions are validated and
confirmed on screen, held in the visitor's session only, and are NOT
transmitted to the shop (same behavior as the approved preview build).
"""

import datetime

import streamlit as st

import data as D

st.set_page_config(page_title="City Boy Ink", page_icon="static/logo.png", layout="wide")

S = "app/static"  # URL prefix for Streamlit static file serving


def asset(name: str) -> str:
    return f"{S}/{name}"


# ---------------------------------------------------------------- state
if "theme" not in st.session_state:
    st.session_state.theme = "1"
if "seed" not in st.session_state:
    st.session_state.seed = {"request_type": "Free consultation", "service": "Custom tattooing"}
if "confirmed" not in st.session_state:
    st.session_state.confirmed = None

theme_vars = "".join(f"{k}:{v};" for k, v in D.THEMES[st.session_state.theme].items())

# ---------------------------------------------------------------- styles
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&family=Archivo:wght@400;500;600;700;800&display=swap');

:root {{ {theme_vars} }}

/* --- Streamlit chrome off; page takes over --- */
#MainMenu, footer, header[data-testid="stHeader"], .stDeployButton,
div[data-testid="stToolbar"], div[data-testid="stDecoration"],
div[data-testid="stStatusWidget"] {{ display: none !important; }}
.stApp {{ background: var(--bg); color: var(--text); font-family: "Archivo", system-ui, sans-serif; }}
.block-container {{ padding: 0 !important; max-width: 100% !important; }}
div[data-testid="stVerticalBlock"] {{ gap: 0; }}
section[data-testid="stSidebar"] {{ display: none; }}

/* --- typography --- */
.cbi-display {{ font-family: "Oswald", "Arial Narrow", sans-serif; }}
.cbi-eyebrow {{ font-size: 12px; font-weight: 800; letter-spacing: .35em; text-transform: uppercase; color: var(--accent); margin: 0; }}
.cbi-h2 {{ font-family: "Oswald", "Arial Narrow", sans-serif; font-size: clamp(30px, 4.5vw, 48px); font-weight: 600; letter-spacing: .02em; text-transform: uppercase; line-height: 1.05; margin: 8px 0 0; }}
.cbi-wrap {{ max-width: 1152px; margin: 0 auto; padding: 0 16px; }}
@media (min-width: 640px) {{ .cbi-wrap {{ padding: 0 24px; }} }}
.cbi-head-row {{ display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 16px; padding-bottom: 20px; }}
.cbi-intro {{ max-width: 380px; font-size: 14px; line-height: 1.65; margin: 0; }}

/* --- header --- */
.cbi-header {{ position: fixed; inset: 0 0 auto 0; z-index: 1000; border-bottom: 1px solid rgba(255,255,255,.12);
  background: color-mix(in srgb, var(--ink) 86%, transparent); backdrop-filter: blur(10px); }}
.cbi-header-in {{ max-width: 1152px; margin: 0 auto; padding: 10px 16px; display: grid;
  grid-template-columns: 1fr auto 1fr; align-items: center; gap: 14px; }}
.cbi-header-in > a.logo-link {{ justify-self: start; line-height: 0; }}
.cbi-header img.logo {{ height: 72px; width: auto; }}
.cbi-nav {{ justify-self: center; display: flex; gap: 4px; align-items: center; transform: translateX(109px); }}
.cbi-nav a {{ color: var(--ink-text); text-decoration: none; font-size: 12px; font-weight: 600;
  letter-spacing: .16em; text-transform: uppercase; padding: 8px 10px; }}
.cbi-nav a:hover {{ text-decoration: underline; }}
.cbi-header-in a.call {{ justify-self: end; border: 2px solid var(--accent); color: var(--accent);
  text-decoration: none; font-size: 12px; font-weight: 600; letter-spacing: .16em; text-transform: uppercase;
  padding: 8px 10px; white-space: nowrap; }}
.cbi-header-in a.call .call-num {{ font-size: 2em; color: var(--accent); }}
@media (max-width: 767px) {{ .cbi-nav a.navlink {{ display: none; }} }}

/* --- theme control: centered in the header band, grouped with the nav links
   (fixed-positioned; its left edge + the nav's translateX center the pair —
   constants set from the measured rendered widths of picker + nav) --- */
.st-key-theme_picker {{ position: fixed; top: 16px; left: calc(50% - 283px);
  z-index: 1001; width: max-content !important; display: flex !important; align-items: center; gap: 8px; }}
.st-key-theme_picker [data-testid="stWidgetLabel"] p {{ color: var(--ink-text); font-size: 11px; font-weight: 700;
  letter-spacing: .2em; text-transform: uppercase; }}
@media (max-width: 767px) {{
  .cbi-header-in {{ display: flex; flex-wrap: wrap; padding: 10px 16px; }}
  .cbi-header-in > a.logo-link {{ flex: 0 0 100%; }}
  .cbi-nav {{ display: none; }}
  .cbi-header-in a.call {{ margin-left: auto; margin-top: 6px; }}
  .cbi-hero .cbi-hero-mark {{ top: 176px; }}
  .st-key-theme_picker {{ left: auto; right: 16px; top: 28px; }}
  .st-key-theme_picker [data-testid="stWidgetLabel"] {{ display: none; }}
}}

/* --- hero --- */
.cbi-hero {{ position: relative; height: 100svh; min-height: 520px; overflow: hidden; background: var(--ink); }}
.cbi-hero video, .cbi-hero .slide {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.cbi-hero .slide {{ opacity: 0; animation: cbi-fade 25s infinite; }}
@keyframes cbi-fade {{ 0% {{opacity: 0}} 4% {{opacity: 1}} 20% {{opacity: 1}} 24% {{opacity: 0}} 100% {{opacity: 0}} }}
.cbi-hero .slides {{ display: none; position: absolute; inset: 0; }}
@media (max-width: 767px) {{ .cbi-hero video {{ display: none; }} .cbi-hero .slides {{ display: block; }} }}
.cbi-hero-shade {{ position: absolute; inset: auto 0 0 0; height: 40px; background: linear-gradient(to top, var(--ink), transparent); }}
.cbi-hero-mark {{ position: absolute; top: 108px; left: 16px; z-index: 3; }}
@media (min-width: 640px) {{ .cbi-hero-mark {{ left: 24px; }} }}
.cbi-badge {{ display: inline-block; transform: rotate(-3deg); border: 2px solid var(--accent); padding: 3px 9px;
  font-family: "Oswald", sans-serif; font-size: 11px; font-weight: 700; letter-spacing: .3em; text-transform: uppercase;
  color: var(--accent); background: rgba(0,0,0,.35); margin-bottom: 10px; }}
.cbi-hero-mark img {{ height: 66px; width: auto; filter: drop-shadow(0 2px 8px rgba(0,0,0,.5)); }}
.cbi-hero-addr {{ margin: 12px 0 0; font-family: "Oswald", sans-serif; font-size: 14px; font-weight: 600;
  letter-spacing: .18em; text-transform: uppercase; line-height: 1.6; color: var(--ink-text);
  text-shadow: 0 1px 8px rgba(0,0,0,.65); }}
.cbi-hero-addr a {{ color: inherit; text-decoration: none; }}
.cbi-hero-addr a:hover {{ color: var(--accent); text-decoration: underline; }}
@media (min-width: 640px) {{ .cbi-hero-mark img {{ height: 84px; }} }}

/* --- marquee --- */
.cbi-marquee {{ overflow: hidden; background: linear-gradient(90deg, var(--accent), var(--accent-2)); }}
.cbi-marquee-track {{ display: flex; width: max-content; align-items: center; padding: 10px 0;
  animation: cbi-marquee 28s linear infinite; font-family: "Oswald", sans-serif; font-size: 13px; font-weight: 600;
  letter-spacing: .3em; text-transform: uppercase; color: #fff; white-space: nowrap; }}
.cbi-marquee-track span {{ padding: 0 16px; }}
.cbi-marquee-track .mq-phone {{ font-size: 26px; background: var(--ink); color: var(--accent); padding: 4px 12px; }}
.cbi-marquee-track i {{ font-style: normal; }}
@keyframes cbi-marquee {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-50%); }} }}

/* --- intro band --- */
.cbi-introband {{ background: var(--ink); color: var(--ink-text); }}
.cbi-introband-in {{ max-width: 1152px; margin: 0 auto; padding: 26px 16px 34px; display: flex; flex-wrap: wrap;
  gap: 18px; align-items: center; justify-content: space-between; }}
.cbi-introband p {{ max-width: 460px; font-size: 16px; line-height: 1.6; margin: 0; }}
.cbi-btns {{ display: flex; gap: 12px; flex-wrap: wrap; }}
.cbi-btn {{ display: inline-block; padding: 14px 24px; font-size: 12px; font-weight: 800; letter-spacing: .2em;
  text-transform: uppercase; text-decoration: none; white-space: nowrap; }}
.cbi-btn-accent {{ background: var(--accent); color: var(--on-accent); }}
.cbi-btn-ghost {{ border: 2px solid var(--ink-text); color: var(--ink-text); }}

/* --- work carousel --- */
.cbi-work {{ background: radial-gradient(55% 42% at 18% 0%, color-mix(in srgb, var(--accent) 16%, transparent), transparent 70%),
  radial-gradient(55% 42% at 82% 100%, color-mix(in srgb, var(--accent-2) 16%, transparent), transparent 70%), var(--ink);
  color: var(--ink-text); padding: 56px 0 64px; }}
.cbi-work .cbi-head-row {{ border-bottom: 2px solid color-mix(in srgb, var(--ink-text) 25%, transparent); }}
.cbi-work .cbi-intro {{ color: var(--ink-dim); }}
.cbi-strip {{ display: flex; gap: 20px; overflow-x: auto; padding: 26px 6vw 10px; scrollbar-width: none;
  scroll-snap-type: x mandatory; }}
.cbi-strip::-webkit-scrollbar {{ display: none; }}
.cbi-card {{ flex: 0 0 auto; width: min(82vw, 320px); scroll-snap-align: center; padding: 2px;
  background: linear-gradient(150deg, var(--accent), var(--accent-2) 55%, var(--accent) 130%); }}
.cbi-card-in {{ background: var(--surface); color: var(--text); height: 100%; display: flex; flex-direction: column; }}
.cbi-card-media {{ position: relative; aspect-ratio: 4/5; overflow: hidden; background: var(--ink-2); }}
.cbi-card-media img, .cbi-card-media video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.cbi-card-cap {{ padding: 12px 14px 14px; }}
.cbi-card-cap .t {{ font-family: "Oswald", sans-serif; font-size: 17px; font-weight: 600; letter-spacing: .04em;
  text-transform: uppercase; margin: 0; }}
.cbi-card-cap .g {{ font-size: 11px; font-weight: 700; letter-spacing: .18em; text-transform: uppercase;
  color: var(--accent); margin: 4px 0 0; }}

/* --- artist --- */
.cbi-artist {{ padding: 64px 0 72px; }}
.cbi-artist-grid {{ display: grid; gap: 32px; margin-top: 16px; }}
@media (min-width: 1024px) {{ .cbi-artist-grid {{ grid-template-columns: 1fr 1.2fr; align-items: start; }} }}
.cbi-polaroid {{ border: 2px solid #000; background: #f4f1ec; padding: 12px; transform: rotate(-1deg); }}
.cbi-polaroid img {{ width: 100%; aspect-ratio: 4/3; object-fit: cover; border: 1px solid rgba(0,0,0,.6); display: block; }}
.cbi-polaroid figcaption {{ padding: 12px 0 4px; text-align: center; font-family: "Oswald", sans-serif; font-size: 14px;
  font-weight: 600; letter-spacing: .25em; text-transform: uppercase; color: #000; }}
.cbi-quote {{ font-size: 19px; line-height: 1.6; margin: 18px 0 0; }}
.cbi-bio {{ color: var(--dim); line-height: 1.7; margin: 12px 0 0; }}
.cbi-fav {{ margin: 18px 0 0; font-size: 14px; font-weight: 600; letter-spacing: .15em; text-transform: uppercase; }}
.cbi-fav b {{ color: var(--accent); }}
.cbi-strip-note {{ margin-top: 14px; font-size: 12px; letter-spacing: .2em; text-transform: uppercase; color: var(--dim); }}
.cbi-studio .cbi-card {{ width: min(68vw, 280px); }}
.cbi-studio .cbi-card-media {{ aspect-ratio: 4/3; }}
.cbi-studio .cbi-card-cap .t {{ font-size: 14px; letter-spacing: .2em; text-align: center; }}

/* --- services --- */
.cbi-services {{ padding: 64px 0 72px; }}
.cbi-services .cbi-head-row {{ border-bottom: 2px solid var(--border); }}
.cbi-services .cbi-intro {{ color: var(--dim); }}
.cbi-why {{ display: flex; flex-wrap: wrap; gap: 8px 26px; list-style: none; padding: 0; margin: 24px 0 0; }}
.cbi-why li {{ font-size: 12px; font-weight: 800; letter-spacing: .15em; text-transform: uppercase; }}
.cbi-why li::before {{ content: "✦ "; color: var(--accent); }}
.cbi-svc-carousel {{ overflow-x: auto; scrollbar-width: none; margin-top: 30px; }}
.cbi-svc-carousel::-webkit-scrollbar {{ display: none; }}
.cbi-svc-track {{ display: flex; width: max-content; animation: cbi-slide 60s linear infinite; }}
.cbi-svc-carousel:hover .cbi-svc-track {{ animation-play-state: paused; }}
/* every carousel in the app runs this one animation at this one speed —
   60s linear infinite, translateX(0 -> -50%) — the pace established on the
   approved Look 1 site (its .marquee-track / marquee-scroll rule) */
@keyframes cbi-slide {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-50%); }} }}
.cbi-track {{ display: flex; gap: 20px; width: max-content; padding-right: 20px;
  animation: cbi-slide 60s linear infinite; }}
.cbi-strip:hover .cbi-track {{ animation-play-state: paused; }}
.cbi-svc-track .cbi-svc {{ flex: 0 0 auto; width: min(78vw, 300px); margin-right: 18px; }}
.cbi-svc {{ border: 1px solid var(--border); background: var(--surface); display: flex; flex-direction: column; }}
.cbi-svc img {{ width: 100%; height: 100px; object-fit: cover; display: block; }}
.cbi-svc-body {{ padding: 10px 16px 12px; display: flex; flex-direction: column; gap: 8px; flex: 1; }}
.cbi-svc .tag {{ font-size: 11px; font-weight: 800; letter-spacing: .22em; text-transform: uppercase; color: var(--accent); margin: 0; }}
.cbi-svc h3 {{ font-family: "Oswald", sans-serif; font-size: 21px; font-weight: 600; text-transform: uppercase;
  letter-spacing: .03em; margin: 0; }}
.cbi-svc .hook {{ font-weight: 600; margin: 0; font-size: 14px; line-height: 1.45; }}
.cbi-svc .detail {{ color: var(--dim); font-size: 14px; line-height: 1.65; margin: 0; }}
.cbi-svc ul {{ margin: 4px 0 0; padding-left: 18px; color: var(--dim); font-size: 14px; line-height: 1.7; }}

/* --- testimonials --- */
.cbi-testi {{ padding: 64px 0 72px; }}
.cbi-testi .cbi-head-row {{ border-bottom: 2px solid var(--border); }}
.cbi-testi .cbi-intro {{ color: var(--dim); }}
.cbi-tcard {{ flex: 0 0 auto; width: min(82vw, 340px); scroll-snap-align: center; padding: 2px;
  background: linear-gradient(150deg, var(--accent), var(--accent-2) 55%, var(--accent) 130%); }}
.cbi-tcard-in {{ background: var(--surface); height: 100%; padding: 18px; display: flex; flex-direction: column; gap: 12px; }}
.cbi-tcard img {{ width: 100%; height: 170px; object-fit: cover; display: block; }}
.cbi-tcard blockquote {{ margin: 0; font-size: 14.5px; line-height: 1.7; color: var(--text); }}
.cbi-tcard .who {{ margin-top: auto; font-family: "Oswald", sans-serif; font-size: 14px; font-weight: 600;
  letter-spacing: .22em; text-transform: uppercase; color: var(--accent); }}

/* --- visit --- */
.cbi-visit {{ padding: 8px 0 72px; }}
.cbi-visit-grid {{ display: grid; gap: 26px; margin-top: 26px; }}
@media (min-width: 1024px) {{ .cbi-visit-grid {{ grid-template-columns: 1fr 1.15fr; }} }}
.cbi-addr {{ border-left: 4px solid var(--accent); padding-left: 16px; font-size: 18px; line-height: 1.6; font-style: normal; }}
.cbi-addr img {{ height: 40px; width: auto; margin-bottom: 6px; }}
.cbi-hours {{ margin-top: 14px; font-size: 14px; }}
.cbi-hours .row {{ display: flex; gap: 12px; padding: 2px 0; }}
.cbi-hours .d {{ width: 128px; flex: 0 0 auto; font-weight: 600; }}
.cbi-hours .t {{ color: var(--dim); }}
.cbi-map img {{ width: 100%; height: 320px; object-fit: cover; display: block; border: 1px solid var(--border); }}
.cbi-map-note {{ font-size: 12px; color: var(--dim); margin-top: 6px; }}
.cbi-visit-btns {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 20px; }}
.cbi-vbtn {{ padding: 12px 14px; font-size: 11px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase;
  text-decoration: none; text-align: center; }}
.cbi-vbtn-solid {{ background: var(--text); color: var(--bg); }}
.cbi-vbtn-line {{ border: 2px solid var(--text); color: var(--text); }}
.cbi-vbtn-faint {{ border: 2px solid var(--border); color: var(--text); }}

/* --- footer --- */
.cbi-footer {{ border-top: 4px solid var(--accent); background: var(--ink); color: var(--ink-text); }}
.cbi-footer-in {{ max-width: 1152px; margin: 0 auto; padding: 48px 16px; display: grid; gap: 40px; }}
@media (min-width: 768px) {{ .cbi-footer-in {{ grid-template-columns: repeat(3, 1fr); }} }}
.cbi-footer img.logo {{ height: 48px; width: auto; }}
.cbi-footer .blurb {{ margin-top: 12px; max-width: 300px; font-size: 14px; line-height: 1.65; color: var(--ink-dim); }}
.cbi-footer h4 {{ font-size: 12px; font-weight: 800; letter-spacing: .3em; text-transform: uppercase; color: var(--ink-dim); margin: 0 0 16px; }}
.cbi-footer ul {{ list-style: none; margin: 0; padding: 0; }}
.cbi-footer li {{ margin: 8px 0; font-size: 14px; }}
.cbi-footer a {{ color: var(--ink-text); text-decoration: none; }}
.cbi-footer a:hover {{ text-decoration: underline; }}
.cbi-footer address {{ font-style: normal; font-size: 14px; line-height: 1.65; }}
.cbi-copy {{ border-top: 1px solid color-mix(in srgb, var(--ink-text) 15%, transparent); }}
.cbi-copy p {{ max-width: 1152px; margin: 0 auto; padding: 20px 16px; font-size: 12px; letter-spacing: .2em;
  text-transform: uppercase; color: var(--ink-dim); }}

/* --- booking --- */
.cbi-booking {{ padding: 64px 0 72px; background: var(--surface); border-top: 1px solid var(--border); }}
.cbi-formcard {{ max-width: 760px; margin: 26px auto 0; background: #fffdf8; color: #14161c;
  border: 2px solid #14161c; padding: 26px; box-shadow: 10px 10px 0 var(--ink); }}
.cbi-formcard .fh {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }}
.cbi-formcard .ft {{ font-family: "Oswald", sans-serif; font-size: 19px; font-weight: 600; letter-spacing: .2em;
  text-transform: uppercase; margin: 0; }}
.cbi-formcard .fc {{ display: flex; align-items: center; gap: 8px; font-size: 11px; letter-spacing: .15em;
  text-transform: uppercase; color: rgba(0,0,0,.5); margin: 4px 0 0; }}
.cbi-formcard .fc img {{ height: 24px; width: auto; }}
.cbi-confirm h3 {{ font-family: "Oswald", sans-serif; font-size: 26px; font-weight: 600; text-transform: uppercase; margin: 8px 0 0; }}
.cbi-confirm .ce {{ font-size: 11px; font-weight: 800; letter-spacing: .3em; text-transform: uppercase; color: var(--accent); margin: 0; }}
.cbi-confirm dl {{ border-top: 2px solid #14161c; margin: 18px 0 0; padding-top: 14px; }}
.cbi-confirm .row {{ display: flex; justify-content: space-between; gap: 16px; padding: 3px 0; font-size: 14px; }}
.cbi-confirm dt {{ font-weight: 600; text-transform: uppercase; color: rgba(0,0,0,.55); }}
.cbi-confirm dd {{ margin: 0; text-align: right; }}
.cbi-confirm .note {{ margin-top: 16px; border: 1px solid rgba(0,0,0,.25); background: #fff; padding: 14px;
  font-size: 14px; line-height: 1.65; color: rgba(0,0,0,.65); }}

/* The booking form IS the card (Streamlit widgets can't nest inside raw
   HTML, so the form element itself carries the card treatment) */
div[data-testid="stForm"] {{ background: #fffdf8; border: 2px solid #14161c;
  padding: 26px; box-shadow: 10px 10px 0 var(--ink); max-width: 760px; margin: 0 auto; }}
div[data-testid="stForm"] label, div[data-testid="stForm"] p,
div[data-testid="stForm"] span {{ color: #14161c; }}
</style>
""",
    unsafe_allow_html=True,
)

B = D.BUSINESS

# ---------------------------------------------------------------- header
nav_links = "".join(
    f'<a class="navlink" href="{n["href"]}">{n["label"]}</a>' for n in D.NAV
)
st.markdown(
    f"""
<div class="cbi-header"><div class="cbi-header-in">
  <a class="logo-link" href="#top"><img class="logo" src="{asset(B['logo'])}" alt="City Boy Ink"></a>
  <nav class="cbi-nav">{nav_links}</nav>
  <a class="call" href="{B['phone_href']}">Call <span class="call-num">{B['phone_display']}</span></a>
</div></div>
""",
    unsafe_allow_html=True,
)

# theme switcher — rendered here, positioned by CSS into the middle of the
# header band, grouped with the nav links (see .st-key-theme_picker above);
# there is no separate theme bar
st.markdown('<div id="top"></div>', unsafe_allow_html=True)
theme_choice = st.segmented_control(
    "Theme", options=list(D.THEMES.keys()), default=st.session_state.theme,
    key="theme_picker", label_visibility="visible",
)
if theme_choice and theme_choice != st.session_state.theme:
    st.session_state.theme = theme_choice
    st.rerun()

# ---------------------------------------------------------------- hero
H = D.HERO
slides = "".join(
    f'<img class="slide" style="animation-delay:{i * 5}s" src="{asset(f)}" alt="">'
    for i, f in enumerate(H["frames"])
)
st.markdown(
    f"""
<section class="cbi-hero">
  <video src="{asset(H['video'])}" poster="{asset(H['poster'])}" autoplay muted loop playsinline
         aria-label="{H['video_label']}"></video>
  <div class="slides">{slides}</div>
  <div class="cbi-hero-mark">
    <span class="cbi-badge">{H['badge']}</span><br>
    <img src="{asset(B['logo'])}" alt="City Boy Ink">
    <p class="cbi-hero-addr"><a href="{B['directions_url']}" target="_blank" rel="noreferrer">{B['address_lines'][0]}<br>{B['address_lines'][1]}</a></p>
  </div>
  <div class="cbi-hero-shade"></div>
</section>
""",
    unsafe_allow_html=True,
)

# marquee
marquee_seq = "".join(
    f'<span class="mq-phone">{item}</span><i>✦</i>' if item == B["phone_display"]
    else f"<span>{item}</span><i>✦</i>"
    for item in D.MARQUEE_ITEMS
)
st.markdown(
    f'<div class="cbi-marquee"><div class="cbi-marquee-track">{marquee_seq * 4}</div></div>',
    unsafe_allow_html=True,
)

# intro band
st.markdown(
    f"""
<div class="cbi-introband"><div class="cbi-introband-in">
  <p>{D.INTRO['text']}</p>
  <div class="cbi-btns">
    <a class="cbi-btn cbi-btn-accent" href="#booking">{D.INTRO['book_cta']}</a>
    <a class="cbi-btn cbi-btn-ghost" href="{B['phone_href']}">{D.INTRO['call_cta']}</a>
  </div>
</div></div>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- the work
W = D.WORK_SECTION
cards = []
for item in D.WORK:
    if item["kind"] == "video":
        media = (
            f'<video src="{asset(item["src"])}" poster="{asset(item["poster"])}" '
            f'autoplay muted loop playsinline aria-label="{item["alt"]}"></video>'
        )
    else:
        media = f'<img src="{asset(item["src"])}" alt="{item["alt"]}">'
    cards.append(
        f'<figure class="cbi-card" style="margin:0"><div class="cbi-card-in">'
        f'<div class="cbi-card-media">{media}</div>'
        f'<figcaption class="cbi-card-cap"><p class="t">{item["title"]}</p>'
        f'<p class="g">{item["tag"]}</p></figcaption></div></figure>'
    )
st.markdown(
    f"""
<section class="cbi-work" id="work"><div class="cbi-wrap">
  <div class="cbi-head-row"><div>
    <p class="cbi-eyebrow">{W['eyebrow']}</p><h2 class="cbi-h2">{W['heading']}</h2>
  </div><p class="cbi-intro">{W['intro']}</p></div>
</div>
<div class="cbi-strip"><div class="cbi-track">{''.join(cards * 2)}</div></div>
</section>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- artist
A = D.ARTIST
studio_cards = "".join(
    f'<figure class="cbi-card" style="margin:0"><div class="cbi-card-in">'
    f'<div class="cbi-card-media"><img src="{asset(s_["src"])}" alt="{s_["alt"]}"></div>'
    f'<figcaption class="cbi-card-cap"><p class="t">{s_["caption"]}</p></figcaption></div></figure>'
    for s_ in D.STUDIO_STRIP
)
st.markdown(
    f"""
<section class="cbi-artist" id="artist"><div class="cbi-wrap">
  <p class="cbi-eyebrow">{A['eyebrow']}</p>
  <div class="cbi-artist-grid">
    <figure class="cbi-polaroid" style="margin:0">
      <img src="{asset(A['photo'])}" alt="{A['photo_alt']}">
      <figcaption>{A['caption']}</figcaption>
    </figure>
    <div>
      <h2 class="cbi-h2">{A['heading']}</h2>
      <p class="cbi-quote">{A['quote']}</p>
      <p class="cbi-bio">{A['bio']}</p>
      <p class="cbi-fav">{A['favorites_label']} <b>{A['favorites']}</b></p>
      <p style="margin:24px 0 0"><a class="cbi-btn cbi-btn-accent" href="#booking">{A['cta']}</a></p>
    </div>
  </div>
</div>
<div class="cbi-strip cbi-studio"><div class="cbi-track">{studio_cards}{studio_cards}</div></div>
<div class="cbi-wrap"><p class="cbi-strip-note">{A['strip_note']}</p></div>
</section>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- services
SV = D.SERVICES_SECTION
why = "".join(f"<li>{w}</li>" for w in SV["why"])
svc_cards = "".join(
    f'<article class="cbi-svc"><img src="{asset(s_["image"])}" alt="{s_["alt"]}">'
    f'<div class="cbi-svc-body"><p class="tag">{s_["tag"]}</p><h3>{s_["name"]}</h3>'
    f'<p class="hook">{s_["hook"]}</p></div></article>'
    for s_ in D.SERVICES
)
st.markdown(
    f"""
<section class="cbi-services" id="services"><div class="cbi-wrap">
  <div class="cbi-head-row"><div>
    <p class="cbi-eyebrow">{SV['eyebrow']}</p>
    <h2 class="cbi-h2">{SV['heading'].replace(' you’ll', '<br>you’ll')}</h2>
  </div><p class="cbi-intro">{SV['intro']}</p></div>
  <ul class="cbi-why">{why}</ul>
  <div class="cbi-svc-carousel"><div class="cbi-svc-track">{svc_cards}{svc_cards}</div></div>
</div></section>
""",
    unsafe_allow_html=True,
)

# service CTAs — each pre-fills the booking form below (Streamlit buttons)
st.markdown('<div class="cbi-wrap" style="padding-bottom:8px">', unsafe_allow_html=True)
cta_cols = st.columns(len(D.SERVICES))
for col, s_ in zip(cta_cols, D.SERVICES):
    with col:
        if st.button(s_["cta"], key=f"cta-{s_['service']}", use_container_width=True):
            st.session_state.seed = {
                "request_type": "Piercing" if s_["service"] == "Piercing" else "Tattoo appointment",
                "service": s_["service"],
            }
            st.session_state.confirmed = None
            st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------- testimonials
T = D.TESTIMONIALS_SECTION
tcards = "".join(
    f'<figure class="cbi-tcard" style="margin:0"><div class="cbi-tcard-in">'
    f'<img src="{asset(t["image"])}" alt="{t["alt"]}">'
    f'<blockquote>{t["text"]}</blockquote>'
    f'<figcaption class="who">{t["name"]}</figcaption></div></figure>'
    for t in D.TESTIMONIALS
)
st.markdown(
    f"""
<section class="cbi-testi" id="testimonials"><div class="cbi-wrap">
  <div class="cbi-head-row"><div>
    <p class="cbi-eyebrow">{T['eyebrow']}</p><h2 class="cbi-h2">{T['heading']}</h2>
  </div><p class="cbi-intro">{T['intro']}</p></div>
</div>
<div class="cbi-strip"><div class="cbi-track">{tcards}{tcards}</div></div>
</section>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- visit
V = D.VISIT
hours_rows = "".join(
    f'<div class="row"><span class="d">{h["days"]}</span><span class="t">{h["time"]}</span></div>'
    for h in D.HOURS
)
st.markdown(
    f"""
<section class="cbi-visit" id="visit"><div class="cbi-wrap">
  <div class="cbi-head-row" style="border-bottom:2px solid var(--border)"><div>
    <p class="cbi-eyebrow">{V['eyebrow']}</p><h2 class="cbi-h2" style="font-size:clamp(26px,3.5vw,36px)">{V['heading']}</h2>
  </div><p class="cbi-intro" style="color:var(--dim)">{V['intro']}</p></div>
  <div class="cbi-visit-grid">
    <div>
      <address class="cbi-addr"><img src="{asset(B['logo'])}" alt="City Boy Ink"><br>
      {B['address_lines'][0]}<br>{B['address_lines'][1]}</address>
      <p style="margin:12px 0 0"><a href="{B['phone_href']}" style="color:var(--text);font-weight:600">{B['phone_display']}</a></p>
      <div class="cbi-hours">{hours_rows}</div>
      <p style="margin:6px 0 0"><a href="mailto:{B['email']}" style="color:var(--text);font-weight:600">{B['email']}</a></p>
      <div class="cbi-visit-btns">
        <a class="cbi-vbtn cbi-vbtn-solid" href="#booking">{V['book_cta']}</a>
        <a class="cbi-vbtn cbi-vbtn-line" href="{B['phone_href']}">{V['call_cta']}</a>
        <a class="cbi-vbtn cbi-vbtn-faint" href="{B['directions_url']}" target="_blank" rel="noreferrer">{V['directions_cta']}</a>
      </div>
    </div>
    <div class="cbi-map">
      <a href="{B['directions_url']}" target="_blank" rel="noreferrer">
        <img src="{asset(V['map_image'])}" alt="{V['map_alt']}"></a>
      <p class="cbi-map-note">{V['map_note']}</p>
    </div>
  </div>
</div></section>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- booking
BK = D.BOOKING
st.markdown(
    f"""
<section class="cbi-booking" id="booking"><div class="cbi-wrap">
  <p class="cbi-eyebrow" style="text-align:center">{BK['title']}</p>
  <h2 class="cbi-h2" style="text-align:center">Book your spot</h2>
</div></section>
""",
    unsafe_allow_html=True,
)

confirmed = st.session_state.confirmed
if confirmed:
    first = confirmed["name"].split(" ")[0]
    date_str = confirmed["date"].strftime("%B %-d, %Y") if hasattr(confirmed["date"], "strftime") else str(confirmed["date"])
    rows = "".join(
        f'<div class="row"><dt>{k}</dt><dd>{v}</dd></div>'
        for k, v in [
            ("Request", confirmed["request_type"]),
            ("Service", confirmed["service"]),
            ("Placement", confirmed["placement"]),
            ("Approx. size", confirmed["size"]),
            ("Preferred date", date_str),
            ("We will call", confirmed["phone"]),
        ]
    )
    note = BK["confirm_note"].format(phone=confirmed["phone"], date=date_str)
    st.markdown(
        f"""
<div class="cbi-wrap"><div class="cbi-formcard cbi-confirm">
  <div class="fh"><div><p class="ft">{BK['title']}</p>
  <p class="fc"><img src="{asset(B['logo'])}" alt="City Boy Ink"><span>{BK['form_code']}</span></p></div></div>
  <p class="ce" style="margin-top:18px">{BK['confirm_eyebrow']}</p>
  <h3>{BK['confirm_heading'].format(first_name=first)}</h3>
  <dl>{rows}</dl>
  <p class="note">{note}</p>
</div></div>
""",
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)
    with c1:
        if st.button(BK["another"], key="again", use_container_width=True):
            st.session_state.confirmed = None
            st.rerun()
    with c2:
        if st.button(BK["done"], key="done", use_container_width=True):
            st.session_state.confirmed = None
            st.rerun()
else:
    seed = st.session_state.seed
    with st.form("booking", clear_on_submit=False):
        st.markdown(
            f"""
<div class="fh"><div><p class="ft">{BK['title']}</p>
<p class="fc"><img src="{asset(B['logo'])}" alt="City Boy Ink"><span>{BK['form_code']}</span></p></div></div>
""",
            unsafe_allow_html=True,
        )
        request_type = st.radio(
            "Request type", BK["request_types"], horizontal=True,
            index=BK["request_types"].index(seed["request_type"]),
        )
        col_a, col_b = st.columns(2)
        with col_a:
            service = st.selectbox(
                "Service", BK["services"], index=BK["services"].index(seed["service"])
            )
        with col_b:
            pref_date = st.date_input("Preferred date", value=datetime.date.today())
        col_c, col_d = st.columns(2)
        with col_c:
            placement = st.text_input("Placement", placeholder="e.g. Left forearm", max_chars=120)
        with col_d:
            size = st.text_input("Approx. size", placeholder="e.g. About 4 inches", max_chars=80)
        idea = st.text_area(
            "Your idea",
            placeholder="Describe the piece — subject, style, anything it should include.",
            max_chars=1000,
        )
        col_e, col_f = st.columns(2)
        with col_e:
            name = st.text_input("Your name", placeholder="Full name", max_chars=120)
        with col_f:
            phone = st.text_input("Phone", placeholder="(585) 555-0100", max_chars=30)
        submitted = st.form_submit_button(BK["submit"], use_container_width=True)
        if submitted:
            errors = []
            if not placement.strip():
                errors.append("Where on your body? Placement is required.")
            if not idea.strip():
                errors.append("Tell us your idea.")
            if not size.strip():
                errors.append("Approximate size is required.")
            if not name.strip():
                errors.append("Your name is required.")
            if len(phone.strip()) < 7:
                errors.append("A valid phone number is required.")
            if errors:
                for e in errors:
                    st.error(e)
            else:
                st.session_state.confirmed = {
                    "request_type": request_type, "service": service,
                    "placement": placement.strip(), "idea": idea.strip(),
                    "size": size.strip(), "date": pref_date,
                    "name": name.strip(), "phone": phone.strip(),
                }
                st.rerun()
    st.markdown(
        f'<p style="text-align:center;font-size:12px;color:rgba(0,0,0,.55);margin-top:10px">{BK["note"]}</p>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------- footer
F = D.FOOTER
explore = "".join(
    f'<li><a href="{n["href"]}">{n["label"]}</a></li>' for n in D.NAV
) + '<li><a href="#testimonials">Testimonials</a></li>'
socials = "".join(
    f'<li><a href="{s_["href"]}" target="_blank" rel="noreferrer">{s_["label"]}</a></li>'
    for s_ in D.SOCIALS
)
year = datetime.date.today().year
st.markdown(
    f"""
<footer class="cbi-footer"><div class="cbi-footer-in">
  <div><img class="logo" src="{asset(B['logo'])}" alt="City Boy Ink logo">
    <p class="blurb">{F['blurb']}</p></div>
  <div><h4>{F['explore_heading']}</h4><ul>{explore}</ul></div>
  <div><h4>{F['find_heading']}</h4>
    <address>{B['address_lines'][0]}<br>{B['address_lines'][1]}</address>
    <ul>
      <li><a href="{B['phone_href']}"><b>{B['phone_display']}</b></a></li>
      <li><a href="mailto:{B['email']}"><b>{B['email']}</b></a></li>
    </ul>
    <ul style="display:flex;gap:16px">{socials}</ul>
  </div>
</div>
<div class="cbi-copy"><p>{F['copyright'].format(year=year)}</p></div>
</footer>
""",
    unsafe_allow_html=True,
)
