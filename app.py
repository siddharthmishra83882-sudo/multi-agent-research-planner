import base64
import os
import traceback
import uuid
import streamlit as st
import streamlit.components.v1 as components
from graph import research_graph

st.set_page_config(
    page_title="Research Paper & Experiment Planner",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Mountain + Horizon Sun SVG scene
MOUNTAIN_HORIZON_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 540" preserveAspectRatio="xMidYMax slice">
  <defs>
    <linearGradient id="horizonSky" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#071021"/>
      <stop offset="48%" stop-color="#152c4e"/>
      <stop offset="82%" stop-color="#2c537e"/>
      <stop offset="100%" stop-color="#d97757"/>
    </linearGradient>
    <linearGradient id="sunGlow" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.95"/>
      <stop offset="60%" stop-color="#fb923c" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#ea580c" stop-opacity="0.15"/>
    </linearGradient>
    <linearGradient id="farPeak" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#3b5b82"/>
      <stop offset="100%" stop-color="#111d33"/>
    </linearGradient>
    <linearGradient id="midRidge" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1e3554"/>
      <stop offset="100%" stop-color="#091120"/>
    </linearGradient>
    <linearGradient id="frontValley" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#102136"/>
      <stop offset="100%" stop-color="#050912"/>
    </linearGradient>
  </defs>

  <!-- Sky & Horizon -->
  <rect width="1440" height="540" fill="url(#horizonSky)"/>

  <!-- Soft halo & Horizon Sun -->
  <circle cx="960" cy="275" r="155" fill="#fdba74" fill-opacity="0.16"/>
  <circle cx="960" cy="275" r="95" fill="#fde047" fill-opacity="0.28"/>
  <circle cx="960" cy="275" r="54" fill="url(#sunGlow)"/>

  <!-- Distant mountain peaks -->
  <path d="M0 345 L210 190 L460 325 L740 165 L1040 310 L1290 195 L1440 275 L1440 540 L0 540 Z" fill="url(#farPeak)"/>

  <!-- Mid-ground mountain ridge -->
  <path d="M0 390 L310 250 L620 375 L920 245 L1220 365 L1440 265 L1440 540 L0 540 Z" fill="url(#midRidge)"/>

  <!-- Foreground dark silhouette -->
  <path d="M0 445 L280 355 L590 435 L890 360 L1180 425 L1440 370 L1440 540 L0 540 Z" fill="url(#frontValley)"/>
</svg>
""".strip()

SCENERY_B64_URL = (
    f"data:image/svg+xml;base64,{base64.b64encode(MOUNTAIN_HORIZON_SVG.encode('utf-8')).decode('ascii')}"
)

CUSTOM_CSS = f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    code, pre, .mono {{
        font-family: 'JetBrains Mono', monospace !important;
    }}

    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    ::-webkit-scrollbar-track {{
        background: #060a13;
    }}
    ::-webkit-scrollbar-thumb {{
        background: rgba(251, 146, 60, 0.30);
        border-radius: 999px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: rgba(251, 191, 36, 0.55);
    }}

    /* Full-page Mountain + Horizon Sun scenery with readable dark scrim */
    [data-testid="stAppViewContainer"] {{
        background-image:
            linear-gradient(180deg, rgba(6, 10, 20, 0.74) 0%, rgba(6, 10, 20, 0.62) 50%, rgba(6, 10, 20, 0.90) 100%),
            url("{SCENERY_B64_URL}") !important;
        background-position: center bottom, center bottom !important;
        background-size: cover, cover !important;
        background-repeat: no-repeat, no-repeat !important;
        background-attachment: fixed, fixed !important;
    }}

    [data-testid="stHeader"] {{
        background: transparent !important;
    }}

    .block-container {{
        padding-top: 1.35rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }}

    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, rgba(9, 15, 29, 0.95) 0%, rgba(6, 10, 19, 0.98) 100%) !important;
        border-right: 1px solid rgba(251, 146, 60, 0.20) !important;
    }}
    section[data-testid="stSidebar"] .stTextArea textarea,
    section[data-testid="stSidebar"] .stTextInput input {{
        background-color: rgba(15, 23, 42, 0.88) !important;
        border: 1px solid rgba(148, 163, 184, 0.24) !important;
        border-radius: 12px !important;
        color: #f8fafc !important;
    }}

    /* Hero banner over mountain & horizon sun */
    .scenery-hero {{
        position: relative;
        overflow: hidden;
        background-image:
            linear-gradient(110deg, rgba(6, 10, 20, 0.84) 0%, rgba(20, 32, 56, 0.54) 55%, rgba(6, 10, 20, 0.78) 100%),
            url("{SCENERY_B64_URL}");
        background-position: center, center bottom;
        background-size: cover, cover;
        border: 1px solid rgba(251, 191, 36, 0.34);
        border-radius: 22px;
        padding: 1.85rem 2.1rem;
        margin-bottom: 1.05rem;
        box-shadow: 0 22px 52px rgba(0, 0, 0, 0.52);
    }}
    .scenery-hero > * {{
        position: relative;
        z-index: 2;
    }}

    .status-chip {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(6, 10, 20, 0.76);
        border: 1px solid rgba(251, 191, 36, 0.45);
        color: #fde68a;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 0.3rem 0.82rem;
        border-radius: 999px;
        margin-bottom: 0.72rem;
    }}
    .pulse-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #fbbf24;
        box-shadow: 0 0 10px #fbbf24;
        animation: pulseGlow 2.1s infinite;
    }}
    @keyframes pulseGlow {{
        0%, 100% {{ transform: scale(1); opacity: 1; }}
        50% {{ transform: scale(1.35); opacity: 0.6; }}
    }}
    .hero-title {{
        font-size: 1.88rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        color: #ffffff;
        text-shadow: 0 2px 16px rgba(0, 0, 0, 0.82);
        margin: 0 0 0.4rem 0;
    }}
    .hero-desc {{
        color: #f1f5f9;
        font-size: 0.96rem;
        max-width: 840px;
        text-shadow: 0 2px 12px rgba(0, 0, 0, 0.82);
        margin: 0;
        line-height: 1.6;
    }}

    div[data-testid="stMetric"] {{
        background: rgba(8, 14, 27, 0.82) !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 16px !important;
        padding: 1rem 1.15rem !important;
        backdrop-filter: blur(8px);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }}
    div[data-testid="stMetric"]:hover {{
        transform: translateY(-2px);
        border-color: rgba(251, 191, 36, 0.52) !important;
    }}
    div[data-testid="stMetric"] label {{
        color: #cbd5e1 !important;
        font-size: 0.75rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
    }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
        color: #ffffff !important;
        font-weight: 700 !important;
    }}

    button[data-baseweb="tab"] {{
        background: rgba(8, 14, 27, 0.80) !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 11px !important;
        padding: 0.5rem 1rem !important;
        color: #cbd5e1 !important;
        font-weight: 600 !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        background: linear-gradient(135deg, rgba(180, 83, 9, 0.58), rgba(37, 99, 235, 0.45)) !important;
        border-color: rgba(251, 191, 36, 0.75) !important;
        color: #ffffff !important;
    }}

    .paper-meta-bar {{
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        align-items: center;
        font-size: 0.84rem;
        color: #fef3c7;
        background: rgba(15, 23, 42, 0.76);
        border: 1px solid rgba(251, 191, 36, 0.28);
        padding: 0.5rem 0.8rem;
        border-radius: 10px;
        margin-bottom: 0.75rem;
    }}
    .paper-meta-bar a {{
        color: #fcd34d;
        text-decoration: none;
        font-weight: 600;
    }}

    .scenery-notice {{
        position: relative;
        overflow: hidden;
        background-image:
            linear-gradient(180deg, rgba(6, 10, 20, 0.85) 0%, rgba(6, 10, 20, 0.92) 100%),
            url("{SCENERY_B64_URL}");
        background-position: center, center bottom;
        background-size: cover, cover;
        border: 1px solid rgba(251, 191, 36, 0.26);
        border-radius: 18px;
        padding: 1.5rem 1.75rem;
        margin-top: 0.4rem;
    }}
    .scenery-notice > * {{
        position: relative;
        z-index: 2;
    }}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# --- Session State ---
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())[:8]
if "started" not in st.session_state:
    st.session_state.started = False
if "last_error" not in st.session_state:
    st.session_state.last_error = None
if "last_tb" not in st.session_state:
    st.session_state.last_tb = ""
if "topic_input" not in st.session_state:
    st.session_state.topic_input = "Early battery degradation prediction in electric vehicles"


def set_topic(new_topic: str) -> None:
    st.session_state.topic_input = new_topic


def reset_session() -> None:
    st.session_state.thread_id = str(uuid.uuid4())[:8]
    st.session_state.started = False
    st.session_state.last_error = None
    st.session_state.last_tb = ""


def resolve_gemini_api_key(user_key: str) -> str:
    cleaned_user = (user_key or "").strip()
    if cleaned_user:
        return cleaned_user
    try:
        secret_key = str(st.secrets.get("GOOGLE_API_KEY", "") or "").strip()
        if secret_key:
            return secret_key
    except Exception:
        pass
    return (os.getenv("GOOGLE_API_KEY") or "").strip()


# --- Sidebar Controls ---
with st.sidebar:
    st.markdown("## ⚡ Control Deck")
    st.caption("Choose a preset or enter a research topic.")

    p1, p2 = st.columns(2)
    with p1:
        st.button(
            "🔋 EV Battery",
            use_container_width=True,
            on_click=set_topic,
            args=("Early battery degradation prediction in electric vehicles",),
        )
    with p2:
        st.button(
            "🧠 RAG Agents",
            use_container_width=True,
            on_click=set_topic,
            args=("Self-reflective retrieval augmented generation with multi-agent verification",),
        )

    topic = st.text_area(
        "Research Topic",
        key="topic_input",
        height=95,
    )

    max_papers = st.slider("ArXiv Papers Limit", min_value=1, max_value=6, value=3)

    st.divider()
    st.markdown("## 🔑 Gemini API Key")
    user_api_key = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="Paste your Gemini API key",
        help="Used only for your current browser session and never stored.",
        label_visibility="collapsed",
    )
    active_api_key = resolve_gemini_api_key(user_api_key)
    if active_api_key:
        os.environ["GOOGLE_API_KEY"] = active_api_key
        st.caption("API key active for this session." if user_api_key.strip() else "Using environment/secret API key.")
    else:
        st.caption("Enter your Gemini API key above to run LLM nodes.")

    st.divider()
    b1, b2 = st.columns(2)
    with b1:
        run_clicked = st.button("🚀 Run Agent", type="primary", use_container_width=True)
    with b2:
        st.button("🔄 Reset", use_container_width=True, on_click=reset_session)

    st.divider()
    st.markdown("**🎧 Ambient Calm Sound**")
    components.html(
        """
        <div style="display:flex;align-items:center;gap:8px;font-family:Inter,sans-serif;">
            <button id="calmToggleBtn" style="
                background: linear-gradient(135deg, rgba(217,119,6,0.35), rgba(37,99,235,0.35));
                color: #fef3c7;
                border: 1px solid rgba(251,191,36,0.5);
                border-radius: 10px;
                padding: 7px 12px;
                font-size: 12.5px;
                font-weight: 600;
                cursor: pointer;
                width: 100%;
            ">▶ Play Calm Breeze</button>
        </div>
        <script>
            (function() {
                const win = window.parent;
                const btn = document.getElementById('calmToggleBtn');

                function syncLabel() {
                    if (!btn) return;
                    btn.textContent = win.__calmPlaying ? '⏸ Mute Calm Breeze' : '▶ Play Calm Breeze';
                }

                function startCalmAudio() {
                    const AudioCtx = win.AudioContext || win.webkitAudioContext;
                    if (!AudioCtx) return;

                    if (!win.__calmCtx) {
                        const ctx = new AudioCtx();
                        const bufferSize = ctx.sampleRate * 4;
                        const noiseBuffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
                        const output = noiseBuffer.getChannelData(0);

                        // Soft brown/pink-ish breeze noise
                        let lastOut = 0.0;
                        for (let i = 0; i < bufferSize; i++) {
                            const white = Math.random() * 2 - 1;
                            output[i] = (lastOut + 0.02 * white) / 1.02;
                            lastOut = output[i];
                            output[i] *= 0.22;
                        }

                        const whiteNoise = ctx.createBufferSource();
                        whiteNoise.buffer = noiseBuffer;
                        whiteNoise.loop = true;

                        const filter = ctx.createBiquadFilter();
                        filter.type = 'lowpass';
                        filter.frequency.value = 340;

                        // Gentle warm harmonic pad
                        const osc1 = ctx.createOscillator();
                        const osc2 = ctx.createOscillator();
                        osc1.type = 'sine';
                        osc2.type = 'sine';
                        osc1.frequency.value = 174.61; // F3 calm tone
                        osc2.frequency.value = 261.63; // C4 fifth

                        const padGain = ctx.createGain();
                        padGain.gain.value = 0.025;

                        const masterGain = ctx.createGain();
                        masterGain.gain.value = 0.45;

                        whiteNoise.connect(filter);
                        filter.connect(masterGain);

                        osc1.connect(padGain);
                        osc2.connect(padGain);
                        padGain.connect(masterGain);

                        masterGain.connect(ctx.destination);

                        whiteNoise.start(0);
                        osc1.start(0);
                        osc2.start(0);

                        win.__calmCtx = ctx;
                        win.__calmGain = masterGain;
                        win.__calmPlaying = true;
                    } else {
                        if (win.__calmCtx.state === 'suspended') {
                            win.__calmCtx.resume();
                        }
                        win.__calmPlaying = !win.__calmPlaying;
                        win.__calmGain.gain.setTargetAtTime(
                            win.__calmPlaying ? 0.45 : 0.0,
                            win.__calmCtx.currentTime,
                            0.15
                        );
                    }
                    syncLabel();
                }

                syncLabel();
                if (btn) {
                    btn.addEventListener('click', startCalmAudio);
                }
            })();
        </script>
        """,
        height=44,
    )

    st.divider()
    st.markdown(f"**Session Thread:** `{st.session_state.thread_id}`")
    st.caption("Tip: Press `Ctrl + Enter` to run agent")

if run_clicked:
    if not active_api_key:
        st.session_state.last_error = "ValueError: Please enter your Gemini API Key in the sidebar before running the agent."
        st.session_state.last_tb = ""
        st.session_state.started = True
    else:
        os.environ["GOOGLE_API_KEY"] = active_api_key
        st.session_state.thread_id = str(uuid.uuid4())[:8]
        st.session_state.last_error = None
        st.session_state.last_tb = ""
        st.session_state.started = True
        run_config = {"configurable": {"thread_id": st.session_state.thread_id}}

        with st.spinner("Running LangGraph pipeline..."):
            try:
                for _ in research_graph.stream(
                    {
                        "topic": topic.strip(),
                        "papers": [],
                        "research_gaps": "",
                        "experiment_plan": "",
                        "human_feedback": None,
                        "revision_count": 0,
                    },
                    run_config,
                ):
                    pass
            except Exception as exc:
                st.session_state.last_error = f"{type(exc).__name__}: {exc}"
                st.session_state.last_tb = traceback.format_exc()

config = {"configurable": {"thread_id": st.session_state.thread_id}}
snapshot = research_graph.get_state(config) if st.session_state.started else None
values = (snapshot.values or {}) if snapshot else {}
papers = values.get("papers") or []
gaps = values.get("research_gaps") or ""
plan = values.get("experiment_plan") or ""
revisions = values.get("revision_count", 0)
awaiting_review = bool(snapshot and snapshot.next)

stage_search = "done" if len(papers) > 0 else ("active" if st.session_state.started else "idle")
stage_gaps = "done" if bool(gaps) else ("active" if len(papers) > 0 and not st.session_state.last_error else "idle")
stage_plan = "done" if bool(plan) else ("active" if bool(gaps) else "idle")
stage_hitl = "active" if awaiting_review else ("done" if (st.session_state.started and not awaiting_review and not st.session_state.last_error) else "idle")

# --- Mountain + Horizon Sun Hero Banner ---
HERO_HTML = """
<div class="scenery-hero">
    <div class="status-chip"><span class="pulse-dot"></span> Autonomous Research Workbench</div>
    <h1 class="hero-title">Multi-Agent Research Paper &amp; Experiment Planner</h1>
    <p class="hero-desc">
        Literature discovery on ArXiv, structured research gap synthesis, experiment blueprints, and human-in-the-loop review powered by LangGraph.
    </p>
</div>
"""
st.markdown(HERO_HTML, unsafe_allow_html=True)

# --- Interactive JS Pipeline Stepper + Keyboard Shortcut ---
STEPPER_HTML = f"""
<style>
    .stepper-wrap {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 10px;
        font-family: 'Inter', system-ui, sans-serif;
        padding: 2px 0;
    }}
    .step-card {{
        background: rgba(8, 14, 27, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 14px;
        padding: 11px 13px;
        color: #cbd5e1;
        transition: all 0.2s ease;
        cursor: pointer;
    }}
    .step-card:hover {{
        transform: translateY(-2px);
        border-color: rgba(251, 191, 36, 0.6);
    }}
    .step-card.done {{
        border-color: rgba(52, 211, 153, 0.5);
        background: rgba(6, 78, 59, 0.35);
        color: #d1fae5;
    }}
    .step-card.active {{
        border-color: rgba(251, 191, 36, 0.8);
        background: rgba(146, 64, 14, 0.42);
        color: #ffffff;
    }}
    .step-top {{
        display: flex;
        justify-content: space-between;
        font-size: 0.71rem;
        font-weight: 700;
        text-transform: uppercase;
        margin-bottom: 4px;
    }}
    .step-name {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.84rem;
        font-weight: 600;
    }}
    .step-note {{
        font-size: 0.74rem;
        opacity: 0.85;
        margin-top: 2px;
    }}
    @media (max-width: 768px) {{
        .stepper-wrap {{ grid-template-columns: repeat(2, 1fr); }}
    }}
</style>
<div class="stepper-wrap">
    <div class="step-card {stage_search}" data-tab="0">
        <div class="step-top"><span>01</span><span>{stage_search.upper()}</span></div>
        <div class="step-name">searcher</div>
        <div class="step-note">ArXiv literature scan</div>
    </div>
    <div class="step-card {stage_gaps}" data-tab="1">
        <div class="step-top"><span>02</span><span>{stage_gaps.upper()}</span></div>
        <div class="step-name">gap_finder</div>
        <div class="step-note">Research gaps</div>
    </div>
    <div class="step-card {stage_plan}" data-tab="2">
        <div class="step-top"><span>03</span><span>{stage_plan.upper()}</span></div>
        <div class="step-name">experiment_designer</div>
        <div class="step-note">Baseline plan</div>
    </div>
    <div class="step-card {stage_hitl}" data-tab="3">
        <div class="step-top"><span>04</span><span>{stage_hitl.upper()}</span></div>
        <div class="step-name">human_review</div>
        <div class="step-note">Feedback &amp; state</div>
    </div>
</div>
<script>
    (function() {{
        const parentDoc = window.parent.document;

        document.querySelectorAll('.step-card').forEach(card => {{
            card.addEventListener('click', () => {{
                const tabIdx = parseInt(card.getAttribute('data-tab'), 10);
                const tabs = parentDoc.querySelectorAll('button[data-baseweb="tab"]');
                if (tabs && tabs[tabIdx]) {{
                    tabs[tabIdx].click();
                }}
            }});
        }});

        if (!window.parent.__agentShortcutBound) {{
            window.parent.__agentShortcutBound = true;
            parentDoc.addEventListener('keydown', (e) => {{
                if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {{
                    const buttons = Array.from(parentDoc.querySelectorAll('button'));
                    const runBtn = buttons.find(b => b.innerText && b.innerText.includes('Run Agent'));
                    if (runBtn) {{
                        e.preventDefault();
                        runBtn.click();
                    }}
                }}
            }});
        }}
    }})();
</script>
"""
components.html(STEPPER_HTML, height=98)

if st.session_state.last_error:
    st.error(f"**Execution Error:** {st.session_state.last_error}")
    if st.session_state.last_tb:
        with st.expander("Traceback Details"):
            st.code(st.session_state.last_tb, language="python")

if not st.session_state.started:
    st.markdown(
        """
        <div class="scenery-notice">
            <div style="font-size: 1.06rem; font-weight: 700; color: #ffffff; margin-bottom: 0.35rem;">
                Ready to start your literature-to-experiment run
            </div>
            <div style="color: #e2e8f0; font-size: 0.92rem;">
                Enter your Gemini API key and pick a preset or topic in the left sidebar, then click <b>🚀 Run Agent</b> (or press <code>Ctrl + Enter</code>).
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    status_label = (
        "Awaiting Review"
        if awaiting_review
        else ("Error / Halted" if st.session_state.last_error else "Completed")
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("ArXiv Papers", len(papers))
    c2.metric("Gap Synthesis", "Ready" if gaps else "Pending")
    c3.metric("Revisions", revisions)
    c4.metric("Pipeline Status", status_label)

    st.write("")

    tab_papers, tab_gaps, tab_plan, tab_state = st.tabs(
        ["📚 ArXiv Papers", "🧩 Research Gaps", "🧪 Experiment Plan", "🗂️ Graph State"]
    )

    with tab_papers:
        if not papers:
            st.caption("No papers retrieved yet.")
        for idx, paper in enumerate(papers[:max_papers], start=1):
            with st.expander(f"**{idx}. {paper.get('title', 'Untitled')}**", expanded=(idx == 1)):
                meta_html = (
                    f'<div class="paper-meta-bar">'
                    f'<span>📅 Published: <b>{paper.get("published", "N/A")}</b></span>'
                    f'<span>•</span>'
                    f'<a href="{paper.get("url", "#")}" target="_blank">View on ArXiv ↗</a>'
                    f'</div>'
                )
                st.markdown(meta_html, unsafe_allow_html=True)
                st.write(paper.get("summary", ""))

    with tab_gaps:
        if gaps:
            st.markdown(gaps)
            st.download_button(
                "⬇️ Download Research Gaps (.md)",
                data=gaps,
                file_name="research_gaps.md",
                mime="text/markdown",
            )
        else:
            st.caption("Research gaps will appear here once the gap_finder node completes.")

    with tab_plan:
        if plan:
            st.markdown(plan)
            st.download_button(
                "⬇️ Download Experiment Plan (.md)",
                data=plan,
                file_name="experiment_plan.md",
                mime="text/markdown",
            )
        else:
            st.caption("Experiment plan will appear here once the experiment_designer node completes.")

    with tab_state:
        st.json(
            {
                "thread_id": st.session_state.thread_id,
                "topic": values.get("topic"),
                "next_nodes": list(snapshot.next or []) if snapshot else [],
                "revision_count": revisions,
                "human_feedback": values.get("human_feedback"),
                "papers_count": len(papers),
            }
        )

    if awaiting_review:
        st.divider()
        st.markdown("### ✍️ Human-in-the-Loop Feedback")
        st.caption("Enter feedback to refine the experiment plan, or type `approve` to finalize.")
        feedback = st.text_area(
            "Feedback / Approval",
            placeholder="Example: Add PyTorch LSTM baseline and evaluate using RMSE...",
            label_visibility="collapsed",
        )
        if st.button("Submit Feedback", type="primary"):
            research_graph.update_state(config, {"human_feedback": feedback})
            try:
                with st.spinner("Updating experiment plan..."):
                    for _ in research_graph.stream(None, config):
                        pass
                st.session_state.last_error = None
                st.session_state.last_tb = ""
            except Exception as exc:
                st.session_state.last_error = f"{type(exc).__name__}: {exc}"
                st.session_state.last_tb = traceback.format_exc()
            st.rerun()