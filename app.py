"""City Boy Ink — Streamlit rendition of the approved website rebuild.

Look 1, approved by Rod Dec 25, 2026. All content lives in data.py and is
taken verbatim from the approved showing copy. Media ships in static/ and
is served by Streamlit's static file serving.

The booking form is a live booking channel (see bookings.py and
REQUIREMENT-SHEET-booking-backend.md): submissions are validated
server-side, written to the booking database, notified to the shop by
email, and confirmed to the customer as a request received — awaiting
shop confirmation, not a confirmed appointment. The owner side is the
password-gated dashboard at ?owner=1.
"""

import datetime
import hmac
import uuid

import streamlit as st

import bookings as BKDB
import data as D

st.set_page_config(page_title="City Boy Ink", page_icon="static/logo.png", layout="wide")

S = "app/static"  # URL prefix for Streamlit static file serving


def asset(name: str) -> str:
    return f"{S}/{name}"


# ---------------------------------------------------------------- owner dashboard
def render_owner_dashboard() -> None:
    """Password-gated owner view at ?owner=1 — the shop side of bookings.py.

    The owner sees the actual booking records from the same database the
    customer form writes to, and updates their status there.
    """
    st.markdown(
        """
<style>
.stApp { background: #0d1526; color: #f4f7ff; }
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label,
.stApp [data-testid="stWidgetLabel"] p { color: #f4f7ff !important; }
/* alert boxes and default buttons keep their light surfaces — dark text */
.stApp [data-testid="stAlert"] p { color: #14161c !important; }
.stApp [data-testid="stButton"] button, .stApp [data-testid="stButton"] button p,
.stApp [data-testid="stFormSubmitButton"] button,
.stApp [data-testid="stFormSubmitButton"] button p { color: #14161c !important; }
</style>
""",
        unsafe_allow_html=True,
    )
    st.title("City Boy Ink — Owner bookings")
    password = BKDB.owner_password()
    if not password:
        st.error(
            "This dashboard is locked — no owner password is configured. "
            "Set OWNER_PASSWORD in the app secrets to enable owner access."
        )
        return
    if not st.session_state.get("owner_authed"):
        with st.form("owner_login"):
            pw = st.text_input("Owner password", type="password")
            if st.form_submit_button("Open dashboard"):
                if hmac.compare_digest(pw, password):
                    st.session_state.owner_authed = True
                    st.rerun()
                else:
                    st.error("That password is not right.")
        return
    if st.button("Log out"):
        st.session_state.owner_authed = False
        st.rerun()
    records = BKDB.list_bookings()
    st.write(f"**{len(records)} booking(s) on file.**")
    if not records:
        return
    st.dataframe(
        [
            {
                "Booking ID": r["booking_id"],
                "Received (UTC)": r["created_at"],
                "Request": r["request_type"],
                "Service": r["service"],
                "Name": r["name"],
                "Phone": r["phone"],
                "Preferred date": r["pref_date"],
                "Status": r["status"],
                "Notification": r["notify_status"],
            }
            for r in records
        ],
        use_container_width=True,
    )
    chosen = st.selectbox("Open booking", [r["booking_id"] for r in records])
    rec = BKDB.get_booking(chosen)
    if rec:
        st.subheader(f"Booking {rec['booking_id']}")
        for label, key in [
            ("Received (UTC)", "created_at"),
            ("Request", "request_type"),
            ("Service", "service"),
            ("Name", "name"),
            ("Phone", "phone"),
            ("Email", "email"),
            ("Preferred date", "pref_date"),
            ("Preferred time", "pref_time"),
            ("Placement", "placement"),
            ("Approx. size", "size"),
            ("Idea / notes", "idea"),
            ("Status", "status"),
        ]:
            st.markdown(f"**{label}:** {BKDB.esc(rec.get(key) or '—')}")
        st.markdown(
            f"**Notification:** {BKDB.esc(rec['notify_status'])} — "
            f"{BKDB.esc(rec.get('notify_detail') or '')}"
        )
        new_status = st.selectbox(
            "Update status", BKDB.STATUSES, index=BKDB.STATUSES.index(rec["status"])
        )
        if st.button("Save status"):
            BKDB.update_status(chosen, new_status)
            st.success(f"{chosen} is now {new_status}.")
            st.rerun()


if st.query_params.get("owner") == "1":
    render_owner_dashboard()
    st.stop()

# ---------------------------------------------------------------- state
if "seed" not in st.session_state:
    st.session_state.seed = {"request_type": "Free consultation", "service": "Custom tattooing"}
if "bk_type" not in st.session_state:
    st.session_state.bk_type = st.session_state.seed["request_type"]
if "confirmed" not in st.session_state:
    st.session_state.confirmed = None

# One permanent theme — Theme 1, the shop's own colors. The visitor theme
# switcher was removed on Rod's ruling (Dec 26, 2026); there is no other theme.
theme_vars = "".join(f"{k}:{v};" for k, v in D.THEMES["1"].items())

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
.cbi-header-in {{ max-width: 1152px; margin: 0 auto; padding: 16px; display: grid;
  grid-template-columns: 1fr auto 1fr; align-items: center; gap: 14px; }}
.cbi-header-in > a.logo-link {{ justify-self: start; line-height: 0; }}
.cbi-header img.logo {{ height: 72px; width: auto; }}
.cbi-nav {{ justify-self: center; display: flex; gap: 4px; align-items: center; }}
.cbi-nav a {{ color: var(--ink-text); text-decoration: none; font-size: 12px; font-weight: 600;
  letter-spacing: .16em; text-transform: uppercase; padding: 8px 10px; }}
.cbi-nav a:hover {{ text-decoration: underline; }}
.cbi-header-in a.contact {{ justify-self: end; background: var(--accent); color: var(--on-accent);
  text-decoration: none; font-size: 12px; font-weight: 800; letter-spacing: .16em;
  text-transform: uppercase; padding: 12px 20px; white-space: nowrap; }}
@media (max-width: 767px) {{ .cbi-nav a.navlink {{ display: none; }} }}

@media (max-width: 767px) {{
  .cbi-header-in {{ display: flex; flex-wrap: nowrap; align-items: center; padding: 16px; }}
  .cbi-header-in > a.logo-link {{ flex: 0 0 auto; }}
  .cbi-nav {{ display: none; }}
  .cbi-header-in a.contact {{ margin-left: auto; margin-top: 0; font-size: 11px; padding: 10px 14px; }}
  .cbi-hero .cbi-hero-mark {{ top: 168px; }}
}}

/* --- hero --- */
/* Rod, Dec 26, 2026: the hero video opened too zoomed in — tops of heads
   cut off. The media box now matches the video's own frame exactly:
   hero.mp4 is 1280x720 (16:9), so the box is full width x width*9/16 and
   object-fit: cover fills it with ZERO crop — the entire frame shows.
   The box starts below the fixed header (159px = 104 header row + 54
   banner + 1 border); the strip behind the header keeps the hero's ink
   ground, and the badge (top 168px) still sits just under the banner. */
.cbi-hero {{ position: relative; height: calc(159px + 56.25vw); overflow: hidden; background: var(--ink); }}
.cbi-hero video {{ position: absolute; top: 159px; left: 0; width: 100%; aspect-ratio: 16 / 9; object-fit: cover; }}
.cbi-hero .slides {{ display: none; position: absolute; top: 159px; left: 0; width: 100%; aspect-ratio: 16 / 9; }}
.cbi-hero .slide {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0; animation: cbi-fade 25s infinite; }}
@keyframes cbi-fade {{ 0% {{opacity: 0}} 4% {{opacity: 1}} 20% {{opacity: 1}} 24% {{opacity: 0}} 100% {{opacity: 0}} }}
@media (max-width: 767px) {{ .cbi-hero video {{ display: none; }} .cbi-hero .slides {{ display: block; }} }}
.cbi-hero-shade {{ position: absolute; inset: auto 0 0 0; height: 40px; background: linear-gradient(to top, var(--ink), transparent); }}
.cbi-hero-mark {{ position: absolute; top: 168px; left: 16px; z-index: 3; }}
@media (min-width: 640px) {{ .cbi-hero-mark {{ left: 24px; }} }}
.cbi-badge {{ display: inline-block; transform: rotate(-3deg); border: 2px solid var(--accent); padding: 3px 9px;
  font-family: "Oswald", sans-serif; font-size: 11px; font-weight: 700; letter-spacing: .3em; text-transform: uppercase;
  color: var(--accent); background: rgba(0,0,0,.35); margin-bottom: 10px; }}


/* --- marquee --- */
.cbi-marquee {{ overflow: hidden; background: linear-gradient(90deg, var(--accent), var(--accent-2)); }}
.cbi-marquee-track {{ display: flex; width: max-content; align-items: center; padding: 10px 0;
  animation: cbi-marquee 28s linear infinite; font-family: "Oswald", sans-serif; font-size: 13px; font-weight: 600;
  letter-spacing: .3em; text-transform: uppercase; color: #fff; white-space: nowrap; line-height: 1; }}
.cbi-marquee-track span {{ display: inline-flex; align-items: center; line-height: 1; padding: 0 16px; }}
.cbi-marquee-track .mq-phone {{ font-size: 26px; background: transparent; border: none; color: #fff; padding: 4px 12px; }}
.cbi-marquee-track i {{ font-style: normal; display: inline-flex; align-items: center; line-height: 1; }}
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
.cbi-svc img {{ width: 100%; height: 380px; object-fit: cover; display: block; }}
.cbi-svc-body {{ padding: 10px 16px 12px; display: flex; flex-direction: column; gap: 8px; flex: 1; }}
.cbi-svc .tag {{ font-size: 11px; font-weight: 800; letter-spacing: .22em; text-transform: uppercase; color: var(--accent); margin: 0; }}
.cbi-svc h3 {{ font-family: "Oswald", sans-serif; font-size: 21px; font-weight: 600; text-transform: uppercase;
  letter-spacing: .03em; margin: 0; }}
.cbi-svc .hook {{ font-weight: 600; margin: 0; font-size: 14px; line-height: 1.45; }}
.cbi-svc .detail {{ color: var(--dim); font-size: 14px; line-height: 1.65; margin: 0; }}
.cbi-svc ul {{ margin: 4px 0 0; padding-left: 18px; color: var(--dim); font-size: 14px; line-height: 1.7; }}

/* --- service CTA buttons (Streamlit widgets, keys cta-*) ---
   Pinned to the header CONTACT US treatment — accent pink, bold white —
   with !important: left to Streamlit defaults these rode the runtime
   theme and rendered as black bars with near-invisible dark text on the
   live site (Rod's screenshot, Dec 26, 2026). */
div[class*="st-key-cta-"] [data-testid="stButton"] button {{
  background: var(--accent) !important; color: var(--on-accent) !important;
  border: none !important; border-radius: 0; box-shadow: none !important;
  font-weight: 800; letter-spacing: .12em; text-transform: uppercase;
  padding: 14px 10px; width: 100%; height: auto; min-height: 74px;
  white-space: normal;
}}
div[class*="st-key-cta-"] [data-testid="stButton"] button p {{
  color: var(--on-accent) !important; font-weight: 800;
  letter-spacing: .12em; text-transform: uppercase; line-height: 1.35;
  white-space: normal !important; overflow: visible !important;
  text-overflow: clip !important; text-align: center;
}}
div[class*="st-key-cta-"] [data-testid="stButton"] button:hover,
div[class*="st-key-cta-"] [data-testid="stButton"] button:focus,
div[class*="st-key-cta-"] [data-testid="stButton"] button:active {{
  background: color-mix(in srgb, var(--accent) 85%, #000) !important;
  color: var(--on-accent) !important; border: none !important;
}}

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
# The scrolling banner rides in the navigation bar, attached directly
# beneath the header row (Rod's ruling, Dec 26, 2026) — same words,
# gradient, and 28s speed as the band that used to sit below the hero.
marquee_seq = "".join(
    f'<span class="mq-phone">{item}</span><i>✦</i>' if item == B["phone_display"]
    else f"<span>{item}</span><i>✦</i>"
    for item in D.MARQUEE_ITEMS
)
st.markdown(
    f"""
<div class="cbi-header"><div class="cbi-header-in">
  <a class="logo-link" href="#top"><img class="logo" src="{asset(B['logo'])}" alt="City Boy Ink"></a>
  <nav class="cbi-nav">{nav_links}</nav>
  <a class="contact" href="#visit">Contact Us</a>
</div>
<div class="cbi-marquee"><div class="cbi-marquee-track">{marquee_seq * 4}</div></div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown('<div id="top"></div>', unsafe_allow_html=True)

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
    <span class="cbi-badge">{H['badge']}</span>
  </div>
  <div class="cbi-hero-shade"></div>
</section>
""",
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
            cta_type = "Piercing" if s_["service"] == "Piercing" else "Tattoo appointment"
            st.session_state.seed = {"request_type": cta_type, "service": s_["service"]}
            st.session_state.bk_type = cta_type
            st.session_state.confirmed = None
            st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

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
TIME_OPTIONS = ["No preference", "12 PM – 2 PM", "2 PM – 4 PM", "4 PM – 6 PM", "6 PM – 8 PM"]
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
    # `confirmed` is the stored booking record from bookings.py. Every
    # value in it is customer-provided, so every value is escaped before
    # it goes into HTML (auditor F6).
    esc = BKDB.esc
    first = esc(confirmed["name"].split(" ")[0])
    pref = datetime.date.fromisoformat(confirmed["pref_date"])
    date_str = pref.strftime("%B %-d, %Y")
    if confirmed.get("pref_time"):
        date_str += f" · {esc(confirmed['pref_time'])}"
    row_pairs = [
        ("Request", esc(confirmed["request_type"])),
        ("Service", esc(confirmed["service"])),
    ]
    if confirmed.get("placement"):
        row_pairs.append(("Placement", esc(confirmed["placement"])))
    if confirmed.get("size"):
        row_pairs.append(("Approx. size", esc(confirmed["size"])))
    row_pairs += [
        ("Preferred date", date_str),
        ("We will call", esc(confirmed["phone"])),
        ("Booking reference", esc(confirmed["booking_id"])),
        ("Status", BK["confirm_status"]),
    ]
    rows = "".join(
        f'<div class="row"><dt>{k}</dt><dd>{v}</dd></div>' for k, v in row_pairs
    )
    note = BK["confirm_note"].format(phone=esc(confirmed["phone"]), date=date_str)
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
    # The request type sits above the form card so the service list and
    # the fields can follow it (auditor F3/F4): widgets inside st.form
    # only report their values on submit — too late to adapt the form.
    _, mid, _ = st.columns([1, 3, 1])
    with mid:
        request_type = st.radio(
            "Request type", BKDB.REQUEST_TYPES, horizontal=True, key="bk_type",
        )
    valid_services = BKDB.SERVICES_BY_TYPE[request_type]
    seed_service = (
        seed["service"] if seed["service"] in valid_services else valid_services[0]
    )
    is_tattoo = request_type == "Tattoo appointment"
    is_piercing = request_type == "Piercing"
    if "bk_token" not in st.session_state:
        st.session_state.bk_token = uuid.uuid4().hex
    with st.form("booking", clear_on_submit=False):
        st.markdown(
            f"""
<div class="fh"><div><p class="ft">{BK['title']}</p>
<p class="fc"><img src="{asset(B['logo'])}" alt="City Boy Ink"><span>{BK['form_code']}</span></p></div></div>
""",
            unsafe_allow_html=True,
        )
        col_a, col_b = st.columns(2)
        with col_a:
            service = st.selectbox(
                "Service", valid_services,
                index=valid_services.index(seed_service),
                key=f"bk_service_{request_type}",
            )
        with col_b:
            # F5: the picker cannot select a past date, and
            # bookings.validate_booking rejects one server-side as well.
            pref_date = st.date_input(
                "Preferred date",
                value=datetime.date.today(),
                min_value=datetime.date.today(),
            )
        col_t, col_m = st.columns(2)
        with col_t:
            pref_time = st.selectbox("Preferred time", TIME_OPTIONS)
        with col_m:
            email = st.text_input("Email (optional)", placeholder="you@example.com", max_chars=120)
        if is_piercing:
            placement = st.text_input(
                "Piercing placement", placeholder="e.g. Left nostril, ear lobe", max_chars=120
            )
            size = ""
        else:
            col_c, col_d = st.columns(2)
            with col_c:
                placement = st.text_input(
                    "Placement" if is_tattoo else "Placement (optional)",
                    placeholder="e.g. Left forearm", max_chars=120,
                )
            with col_d:
                size = st.text_input(
                    "Approx. size" if is_tattoo else "Approx. size (optional)",
                    placeholder="e.g. About 4 inches", max_chars=80,
                )
        if is_piercing:
            idea = st.text_area(
                "Notes (optional)",
                placeholder="Jewelry, questions, anything the shop should know.",
                max_chars=1000,
            )
        elif is_tattoo:
            idea = st.text_area(
                "Your idea",
                placeholder="Describe the piece — subject, style, anything it should include.",
                max_chars=1000,
            )
        else:
            idea = st.text_area(
                "What do you want to talk through?",
                placeholder="The piece you are thinking about, questions, anything on your mind.",
                max_chars=1000,
            )
        col_e, col_f = st.columns(2)
        with col_e:
            name = st.text_input("Your name", placeholder="Full name", max_chars=120)
        with col_f:
            phone = st.text_input("Phone", placeholder="(585) 555-0100", max_chars=30)
        submitted = st.form_submit_button(BK["submit"], use_container_width=True)
        if submitted:
            form_data = {
                "request_type": request_type,
                "service": service,
                "placement": placement,
                "size": size,
                "idea": idea,
                "name": name,
                "phone": phone,
                "email": email,
                "pref_date": pref_date,
                "pref_time": None if pref_time == "No preference" else pref_time,
            }
            errors = BKDB.validate_booking(form_data)
            if errors:
                for e in errors:
                    st.error(e)
            else:
                # The database write comes first — the confirmation below
                # renders from the stored record, not from session state.
                record, created = BKDB.create_booking(
                    form_data, st.session_state.bk_token
                )
                if created:
                    BKDB.notify_shop(record)
                st.session_state.confirmed = BKDB.get_booking(record["booking_id"])
                st.session_state.bk_token = uuid.uuid4().hex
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
