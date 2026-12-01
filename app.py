import html
import re
import string
from datetime import datetime

import joblib
import nltk
import streamlit as st
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize

st.set_page_config(page_title="SpamGuard | SMS Spam Checker", page_icon="🛡️", layout="centered")


def h(markup: str) -> str:
    """Collapse HTML to one line so Markdown never treats it as a code block."""
    return "".join(line.strip() for line in markup.splitlines())


# ------------------------------------------------------------------ styling
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@600;700;800&family=DM+Sans:wght@400;500;600;700&display=swap');

:root {
  --ink: #1B1646;
  --muted: #5F5C85;
  --page: #F3F2FB;
  --card: #FFFFFF;
  --line: #E3E0F5;
  --violet: #6A4CFF;
  --violet-deep: #4B2FE0;
  --spam: #E0334A;   --spam-tint: #FFE8EB;
  --warn: #B87500;   --warn-tint: #FFF2D6;
  --safe: #0B8F63;   --safe-tint: #DDF6EA;
}

.stApp { background: var(--page); font-family: 'DM Sans', sans-serif; }
.stApp :where(p, label, li, h1, h2, h3) { color: var(--ink); }
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { max-width: 980px; padding-top: 1.4rem; padding-bottom: 4rem; }

/* ---------- hero */
.hero {
  display: flex; align-items: center; justify-content: space-between; gap: 2rem;
  padding: 2.4rem 2.6rem; border-radius: 28px; margin-bottom: 1.4rem;
  background: linear-gradient(125deg, #1E1659 0%, #4B2FE0 60%, #7A5CFF 100%);
}
.hero, .hero * { color: #fff !important; }
.brand { display: flex; align-items: center; gap: .6rem; font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.05rem; margin-bottom: 1.4rem; }
.logo { width: 38px; height: 38px; border-radius: 12px; display: grid; place-items: center; background: rgba(255,255,255,.16); font-size: 1.2rem; }
.hero-title { font-family: 'Sora', sans-serif; font-weight: 800; font-size: 2.7rem; line-height: 1.08; letter-spacing: -0.025em; }
.hero-sub { margin-top: 1rem; font-size: 1.08rem; line-height: 1.55; opacity: .86; max-width: 27em; }
.phone { flex: none; width: 270px; }
.bubble {
  background: rgba(255,255,255,.96); border-radius: 20px 20px 20px 6px;
  padding: .95rem 1.05rem; font-size: .95rem; line-height: 1.45; box-shadow: 0 18px 40px -16px rgba(10,5,60,.6);
}
.hero .bubble, .hero .bubble * { color: #1B1646 !important; }
.hero .bubble u { color: #E0334A !important; font-weight: 600; text-decoration-thickness: 2px; }
.stamp {
  display: inline-block; margin: .8rem 0 0 .4rem; padding: .35rem .85rem; border-radius: 999px;
  background: #E0334A; font-weight: 700; font-size: .9rem; transform: rotate(-3deg);
  box-shadow: 0 10px 24px -10px rgba(224,51,74,.9);
}

/* ---------- composer */
.st-key-composer {
  background: var(--card); border: 1px solid var(--line); border-radius: 24px;
  padding: 1.3rem 1.4rem 1.1rem; box-shadow: 0 18px 40px -22px rgba(75,47,224,.45);
}
.st-key-composer [data-baseweb="textarea"] {
  background: #FAF9FF; border: 1.5px solid var(--line); border-radius: 16px; transition: border-color .15s, box-shadow .15s;
}
.st-key-composer [data-baseweb="textarea"]:focus-within { border-color: var(--violet); box-shadow: 0 0 0 4px rgba(106,76,255,.14); }
.st-key-composer textarea {
  background: transparent !important; color: var(--ink) !important; font-family: 'DM Sans', sans-serif !important;
  font-size: 1.05rem !important; line-height: 1.55 !important; caret-color: var(--violet);
}
.st-key-composer textarea::placeholder { color: #9A97BD !important; }

[data-testid="stBaseButton-secondary"] {
  border-radius: 999px; border: 1.5px solid #D9D5F3; background: #fff; font-weight: 600; padding: .5rem 1rem;
  transition: border-color .12s, transform .08s;
}
[data-testid="stBaseButton-secondary"] p { color: var(--ink); }
[data-testid="stBaseButton-secondary"]:hover { border-color: var(--violet); }
[data-testid="stBaseButton-secondary"]:hover p { color: var(--violet-deep); }
[data-testid="stBaseButton-primary"] {
  border-radius: 999px; border: none; font-weight: 700; padding: .55rem 1.4rem;
  background: linear-gradient(135deg, #7A5CFF, #4B2FE0); box-shadow: 0 12px 24px -10px rgba(75,47,224,.8);
}
[data-testid="stBaseButton-primary"] p { color: #fff; }
[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.08); }
.stButton > button:active { transform: scale(.97); }
.hint { font-size: .92rem; color: var(--muted); margin: .9rem 0 .35rem; }

/* ---------- verdict */
@property --p { syntax: '<number>'; inherits: false; initial-value: 0; }
@keyframes ringfill { from { --p: 0; } to { --p: var(--target); } }

.verdict {
  display: flex; align-items: center; gap: 2rem; margin: 1.6rem 0 0; padding: 1.7rem 1.9rem;
  border-radius: 26px; border: 1.5px solid var(--edge); background: var(--tint);
}
.verdict.spam { --c: var(--spam); --tint: var(--spam-tint); --edge: rgba(224,51,74,.4); }
.verdict.warn { --c: #E39A00;   --tint: var(--warn-tint); --edge: rgba(227,154,0,.5); }
.verdict.safe { --c: var(--safe); --tint: var(--safe-tint); --edge: rgba(11,143,99,.4); }
.ring-wrap { flex: none; text-align: center; }
.ring {
  --p: var(--target); width: 138px; height: 138px; border-radius: 50%; display: grid; place-items: center;
  background: conic-gradient(var(--c) calc(var(--p) * 1%), rgba(255,255,255,.85) 0);
  animation: ringfill 1.1s cubic-bezier(.2,.8,.2,1) both;
}
.ring-in { width: 106px; height: 106px; border-radius: 50%; background: #fff; display: grid; place-items: center; }
.ring-num { font-family: 'Sora', sans-serif; font-weight: 800; font-size: 2.1rem; color: var(--c); letter-spacing: -0.03em; }
.ring-cap { margin-top: .55rem; font-size: .85rem; color: var(--muted); }
.v-title { font-family: 'Sora', sans-serif; font-weight: 800; font-size: 2rem; line-height: 1.12; letter-spacing: -0.02em; color: var(--c); }
.v-advice { margin-top: .55rem; font-size: 1.05rem; line-height: 1.5; color: var(--ink); }
.scale { position: relative; height: 8px; border-radius: 999px; background: rgba(255,255,255,.9); margin-top: 1.3rem; }
.scale-fill { height: 100%; border-radius: 999px; background: var(--c); }
.scale-tick { position: absolute; top: -6px; width: 3px; height: 20px; border-radius: 2px; background: var(--ink); opacity: .7; }
.scale-note { margin-top: .5rem; font-size: .85rem; color: var(--muted); }
@media (prefers-reduced-motion: reduce) { .ring { animation: none; } }

/* ---------- details */
.details { display: grid; grid-template-columns: 1fr 1fr; gap: 1.2rem; margin-top: 1.2rem; }
.panel { background: var(--card); border: 1px solid var(--line); border-radius: 22px; padding: 1.3rem 1.4rem; }
.panel-title { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.08rem; color: var(--ink); margin-bottom: .9rem; }
.chips { display: flex; flex-wrap: wrap; gap: .5rem; }
.chip { padding: .3rem .85rem; border-radius: 999px; font-size: .95rem; font-weight: 600; }
.chip.up   { background: var(--spam-tint); color: #B3162D; }
.chip.down { background: var(--safe-tint); color: #08704E; }
.empty { color: var(--muted); font-size: .95rem; }
.legend { margin-top: .9rem; font-size: .85rem; color: var(--muted); line-height: 1.45; }
.checks { list-style: none; padding: 0; margin: 0; display: grid; gap: .65rem; }
.checks li { display: flex; align-items: center; gap: .7rem; font-size: 1rem; }
.checks li::before {
  flex: none; width: 24px; height: 24px; border-radius: 50%; display: grid; place-items: center;
  font-size: .8rem; font-weight: 800; content: "✓"; background: var(--safe-tint); color: var(--safe);
}
.checks li.hit { font-weight: 700; }
.checks li.hit::before { content: "!"; background: var(--spam); color: #fff; }
.checks li.ok { color: var(--muted); }

/* ---------- history + sidebar */
.hist { width: 100%; border-collapse: collapse; font-size: .93rem; }
.hist th { text-align: left; font-weight: 600; color: var(--muted); padding: .35rem .5rem; border-bottom: 1px solid var(--line); }
.hist td { padding: .6rem .5rem; border-bottom: 1px solid var(--line); color: var(--ink); vertical-align: top; }
.pill { padding: .18rem .65rem; border-radius: 999px; font-weight: 700; font-size: .85rem; white-space: nowrap; }
.pill.spam { background: var(--spam-tint); color: #B3162D; }
.pill.warn { background: var(--warn-tint); color: var(--warn); }
.pill.safe { background: var(--safe-tint); color: #08704E; }
[data-testid="stExpander"] { background: var(--card); border: 1px solid var(--line); border-radius: 18px; margin-top: 1.2rem; }
[data-testid="stExpander"] summary p { font-weight: 700; color: var(--ink); }

[data-testid="stSidebar"] { background: #fff; border-right: 1px solid var(--line); }
.side-title { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.05rem; color: var(--ink); margin: 1.1rem 0 .4rem; }
.side-text { font-size: .93rem; line-height: 1.55; color: var(--muted); }
.tiles { display: grid; grid-template-columns: 1fr 1fr; gap: .7rem; }
.tile { background: var(--page); border-radius: 16px; padding: .85rem 1rem; }
.tile b { display: block; font-family: 'Sora', sans-serif; font-size: 1.7rem; color: var(--ink); }
.tile span { font-size: .85rem; color: var(--muted); }
.footer { text-align: center; color: var(--muted); font-size: .85rem; margin-top: 2.4rem; }

@media (max-width: 720px) {
  .hero { flex-direction: column; align-items: flex-start; padding: 1.8rem 1.5rem; }
  .phone { display: none; }
  .hero-title { font-size: 2.1rem; }
  .verdict { flex-direction: column; text-align: center; }
  .scale { width: 100%; }
  .details { grid-template-columns: 1fr; }
}
</style>
""",
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------ model
@st.cache_resource
def load_assets():
    for pkg in ("stopwords", "punkt", "punkt_tab"):
        nltk.download(pkg, quiet=True)
    model = joblib.load("spam_model.pkl")
    tfidf = joblib.load("tfidf_vectorizer.pkl")
    return model, tfidf, set(stopwords.words("english")), PorterStemmer()


try:
    model, tfidf, STOP_WORDS, STEMMER = load_assets()
except FileNotFoundError:
    st.error(
        "Model files not found. Run the notebook first so it creates "
        "`spam_model.pkl` and `tfidf_vectorizer.pkl`, then start this app "
        "from the same folder."
    )
    st.stop()


def preprocess(text):
    """Same steps as the notebook. Returns the cleaned text and a stem -> original word map."""
    tokens = word_tokenize(text.lower())
    tokens = [t for t in tokens if t not in string.punctuation and t not in STOP_WORDS]
    stems, cleaned = {}, []
    for t in tokens:
        s = STEMMER.stem(t)
        cleaned.append(s)
        stems.setdefault(s, t)
    return " ".join(cleaned), stems


def spam_probability(text):
    cleaned, stems = preprocess(text)
    vec = tfidf.transform([cleaned])
    spam_idx = list(model.classes_).index(1)
    return float(model.predict_proba(vec)[0][spam_idx]), cleaned, stems


def influential_words(cleaned, stems, limit=8):
    """Words that pushed the Naive Bayes score towards spam (positive) or ham (negative)."""
    if not hasattr(model, "feature_log_prob_"):
        return []
    spam_idx = list(model.classes_).index(1)
    ham_idx = list(model.classes_).index(0)
    vocab = tfidf.vocabulary_
    scored = []
    for stem in set(cleaned.split()):
        i = vocab.get(stem)
        if i is None:
            continue
        diff = model.feature_log_prob_[spam_idx][i] - model.feature_log_prob_[ham_idx][i]
        scored.append((stems.get(stem, stem), diff))
    scored.sort(key=lambda x: abs(x[1]), reverse=True)
    return scored[:limit]


URGENCY = r"\b(urgent|immediately|expires?|expiry|last chance|act now|limited|blocked|suspended|verify|kyc|claim|winner|won)\b"


def quick_checks(text):
    """(label if found, label if not found, found?) for each pattern."""
    letters = [c for c in text if c.isalpha()]
    caps = len(letters) >= 8 and sum(c.isupper() for c in letters) / len(letters) > 0.4
    link = bool(re.search(r"(https?://|www\.|\b[\w-]+\.(com|in|co|net|org|ly|xyz)\b)", text, re.I))
    phone = bool(re.search(r"(\+?\d[\d\s-]{8,}\d)", text))
    money = bool(re.search(r"[£$₹€]|\brs\.?\s?\d|\b(cash|prize|reward|free)\b", text, re.I))
    urgent = bool(re.search(URGENCY, text, re.I))
    return [
        ("Contains a link", "No link", link),
        ("Contains a phone number", "No phone number", phone),
        ("Mentions money or a prize", "No money or prize", money),
        ("Uses urgent wording", "No urgent wording", urgent),
        ("Mostly capital letters", "Normal capitalisation", caps),
    ]


STATES = {
    "spam": ("This looks like spam", "Don't click links, call numbers, or share OTPs, PINs and personal details.", "Spam"),
    "warn": ("Looks a little suspicious", "It is not clearly spam, but be careful. Check who sent it before you click or reply.", "Suspicious"),
    "safe": ("This looks safe", "Nothing suspicious stood out in this message.", "Safe"),
}


def classify(prob, threshold):
    if prob >= threshold:
        return "spam"
    if prob >= threshold * 0.5:
        return "warn"
    return "safe"


# ------------------------------------------------------------------ state
SAMPLES = {
    "🎁 Prize scam": "Congratulations! You've won a £1000 prize. Call 09061701461 or click http://bit.ly/claim-now to claim. Offer expires today!",
    "🏦 Bank alert": "URGENT: Your bank account will be blocked today. Update your KYC now: http://sbi-kyc-update.in/login",
    "💬 Friend's text": "Hey, are we still on for lunch tomorrow? Let me know what time works for you.",
}

st.session_state.setdefault("msg", "")
st.session_state.setdefault("history", [])
st.session_state.setdefault("result", None)


def use_sample(text):
    st.session_state.msg = text
    st.session_state.run = True


def clear_all():
    st.session_state.msg = ""
    st.session_state.result = None


# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown('<div class="side-title">Sensitivity</div>', unsafe_allow_html=True)
    threshold = st.slider(
        "Spam threshold",
        min_value=0.30, max_value=0.90, value=0.50, step=0.05,
        label_visibility="collapsed",
        help="A message is marked as spam when its spam probability is above this value. "
             "Lower it to catch more spam, raise it to avoid flagging real messages.",
    )
    st.markdown(
        f'<div class="side-text">Messages above {threshold:.0%} are marked as spam.</div>',
        unsafe_allow_html=True,
    )

    hist = st.session_state.history
    spam_count = sum(1 for x in hist if x["state"] == "spam")
    st.markdown('<div class="side-title">This session</div>', unsafe_allow_html=True)
    st.markdown(
        h(f"""
        <div class="tiles">
          <div class="tile"><b>{len(hist)}</b><span>Checked</span></div>
          <div class="tile"><b>{spam_count}</b><span>Spam found</span></div>
        </div>
        """),
        unsafe_allow_html=True,
    )

    st.markdown('<div class="side-title">How it works</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="side-text">The message is lowercased, split into words, stripped of '
        "stop words and stemmed. TF-IDF turns it into numbers, and a Naive Bayes model "
        "estimates the chance that it is spam.</div>",
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------ hero
st.markdown(
    h("""
    <div class="hero">
      <div class="hero-copy">
        <div class="brand"><span class="logo">🛡️</span><span>SpamGuard</span></div>
        <div class="hero-title">Check any SMS<br>before you tap.</div>
        <div class="hero-sub">Paste a message and get a clear verdict, plus the exact words and patterns that gave it away.</div>
      </div>
      <div class="phone">
        <div class="bubble">Your account is blocked. Verify now at <u>sbi-kyc-update.in</u> to avoid closure.</div>
        <span class="stamp">Spam 96%</span>
      </div>
    </div>
    """),
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ composer
with st.container(key="composer"):
    st.text_area(
        "Message",
        key="msg",
        height=130,
        placeholder="Paste the SMS you received here…",
        label_visibility="collapsed",
    )
    b1, b2, _ = st.columns([1.3, 0.8, 2.6])
    check = b1.button("Check message", type="primary", use_container_width=True)
    b2.button("Clear", on_click=clear_all, use_container_width=True)

    st.markdown('<div class="hint">No message handy? Try an example.</div>', unsafe_allow_html=True)
    cols = st.columns(len(SAMPLES))
    for col, (name, text) in zip(cols, SAMPLES.items()):
        col.button(name, key=f"s_{name}", on_click=use_sample, args=(text,), use_container_width=True)

if check or st.session_state.pop("run", False):
    text = st.session_state.msg.strip()
    if not text:
        st.warning("Type or paste a message first.")
    else:
        prob, cleaned, stems = spam_probability(text)
        st.session_state.result = {
            "prob": prob,
            "words": influential_words(cleaned, stems),
            "checks": quick_checks(text),
        }
        st.session_state.history.insert(
            0,
            {
                "time": datetime.now().strftime("%H:%M"),
                "message": text if len(text) <= 70 else text[:67] + "…",
                "prob": prob,
                "state": classify(prob, threshold),
            },
        )
        del st.session_state.history[10:]

# ------------------------------------------------------------------ result
res = st.session_state.result
if res:
    prob = res["prob"]
    state = classify(prob, threshold)
    title, advice, _label = STATES[state]
    pct = round(prob * 100)

    st.markdown(
        h(f"""
        <div class="verdict {state}">
          <div class="ring-wrap">
            <div class="ring" style="--target:{prob * 100:.1f}"><div class="ring-in"><div class="ring-num">{pct}%</div></div></div>
            <div class="ring-cap">chance of spam</div>
          </div>
          <div style="flex:1;min-width:0">
            <div class="v-title">{title}</div>
            <div class="v-advice">{advice}</div>
            <div class="scale"><div class="scale-fill" style="width:{max(prob * 100, 2):.1f}%"></div><div class="scale-tick" style="left:{threshold * 100:.0f}%"></div></div>
            <div class="scale-note">The dark tick marks your threshold ({threshold:.0%}).</div>
          </div>
        </div>
        """),
        unsafe_allow_html=True,
    )

    if res["words"]:
        words_html = "".join(
            f'<span class="chip {"up" if s > 0 else "down"}">{html.escape(w)}</span>' for w, s in res["words"]
        )
        words_html = (
            f'<div class="chips">{words_html}</div>'
            '<div class="legend">Red words pushed the score towards spam. Green words pushed it towards a normal message.</div>'
        )
    else:
        words_html = '<div class="empty">None of the words in this message were found in the model\'s vocabulary.</div>'

    checks_html = "".join(
        f'<li class="{"hit" if hit else "ok"}">{yes if hit else no}</li>' for yes, no, hit in res["checks"]
    )

    st.markdown(
        h(f"""
        <div class="details">
          <div class="panel"><div class="panel-title">Words that influenced the result</div>{words_html}</div>
          <div class="panel"><div class="panel-title">Quick checks</div><ul class="checks">{checks_html}</ul>
          <div class="legend">These explain the message. The verdict itself comes from the model.</div></div>
        </div>
        """),
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------ history
if st.session_state.history:
    with st.expander("Recent checks"):
        rows = "".join(
            f'<tr><td>{r["time"]}</td><td>{html.escape(r["message"])}</td>'
            f'<td><span class="pill {r["state"]}">{STATES[r["state"]][2]}</span></td>'
            f'<td>{r["prob"]:.0%}</td></tr>'
            for r in st.session_state.history
        )
        st.markdown(
            h(f'<table class="hist"><tr><th>Time</th><th>Message</th><th>Result</th><th>Spam chance</th></tr>{rows}</table>'),
            unsafe_allow_html=True,
        )

st.markdown(
    '<div class="footer">Built with Python, scikit-learn, NLTK and Streamlit.</div>',
    unsafe_allow_html=True,
)