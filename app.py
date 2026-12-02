import os
import streamlit as st

# Load Streamlit Cloud secrets for answer.py
try:
    for key in (
        "GROQ_API_KEY",
        "GEMINI_API_KEY",
        "LLM_PROVIDER",
        "GROQ_MODELS",
        "GEMINI_MODELS",
    ):
        if key in st.secrets:
            os.environ[key] = str(st.secrets[key])
except Exception:
    pass

from answer import answer_question
from calculator import (
    solve_ohms_law,
    solve_power,
    series_resistance,
    parallel_resistance,
    rc_time_constant,
    jfet_drain_current,
    jfet_common_source_gain,
)

st.set_page_config(
    page_title="E-Book Assistant",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- VISUAL STYLE --------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    .stApp {
        background:
            radial-gradient(circle at 8% 0%, rgba(59,130,246,.10), transparent 28%),
            radial-gradient(circle at 92% 5%, rgba(16,185,129,.08), transparent 25%),
            var(--background-color);
    }
    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    .hero {
        padding: 1.6rem 1.8rem;
        border: 1px solid rgba(128,128,128,.22);
        border-radius: 22px;
        background: linear-gradient(120deg, rgba(37,99,235,.13), rgba(16,185,129,.09));
        margin-bottom: 1.25rem;
    }
    .hero-kicker {
        text-transform: uppercase;
        letter-spacing: .12em;
        font-size: .72rem;
        font-weight: 800;
        opacity: .7;
        margin-bottom: .45rem;
    }
    .hero h1 {
        font-size: clamp(1.8rem, 4vw, 2.65rem);
        line-height: 1.12;
        margin: 0 0 .55rem 0;
        font-weight: 800;
    }
    .hero p {
        font-size: 1rem;
        opacity: .78;
        margin: 0;
        max-width: 720px;
    }
    div[data-testid="stTabs"] button {
        font-weight: 700;
        padding-top: .8rem;
        padding-bottom: .8rem;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        border-bottom-width: 3px;
    }
    .section-heading {
        font-size: 1.25rem;
        font-weight: 800;
        margin: .2rem 0 .25rem 0;
    }
    .section-sub {
        opacity: .7;
        font-size: .92rem;
        margin-bottom: 1rem;
    }
    .feature-card {
        border: 1px solid rgba(128,128,128,.22);
        border-radius: 16px;
        padding: 1rem 1.1rem;
        min-height: 112px;
        background: rgba(128,128,128,.045);
    }
    .feature-icon {
        font-size: 1.45rem;
        margin-bottom: .35rem;
    }
    .feature-title {
        font-weight: 750;
        margin-bottom: .2rem;
    }
    .feature-copy {
        font-size: .82rem;
        opacity: .72;
    }
    .stChatMessage {
        border: 1px solid rgba(128,128,128,.16);
        border-radius: 16px;
        padding: .25rem .55rem;
        margin-bottom: .7rem;
    }
    div.stButton > button, div.stFormSubmitButton > button {
        border-radius: 11px;
        font-weight: 700;
        min-height: 2.7rem;
    }
    div[data-testid="stExpander"] {
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,.2);
    }
    .footer-note {
        text-align: center;
        opacity: .55;
        font-size: .78rem;
        padding-top: 1.6rem;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- HEADER --------------------
st.markdown("""
<div class="hero">
  <div class="hero-kicker">EDIO Labs · Electronics Learning</div>
  <h1>📘 E-Book Assistant</h1>
  <p>Your study companion for the Fiore electronics textbooks — ask questions, verify textbook sources, and solve circuit calculations.</p>
</div>
""", unsafe_allow_html=True)

# Feature strip
f1, f2, f3 = st.columns(3)
with f1:
    st.markdown('<div class="feature-card"><div class="feature-icon">📚</div><div class="feature-title">Textbook Q&A</div><div class="feature-copy">Answers grounded in the supplied books.</div></div>', unsafe_allow_html=True)
with f2:
    st.markdown('<div class="feature-card"><div class="feature-icon">🔎</div><div class="feature-title">Page references</div><div class="feature-copy">Check the cited book and PDF page.</div></div>', unsafe_allow_html=True)
with f3:
    st.markdown('<div class="feature-card"><div class="feature-icon">🧮</div><div class="feature-title">Electronics calculator</div><div class="feature-copy">Calculate common circuit quantities.</div></div>', unsafe_allow_html=True)

st.write("")

chat_tab, calculator_tab = st.tabs(["💬  Book Chat", "🧮  Calculator"])

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown("## ⚙️ Assistant")
    st.caption("Electronics study workspace")
    st.divider()
    st.markdown("**📖 Knowledge base**")
    st.write("• DC Electrical Circuit Analysis")
    st.write("• Semiconductor Devices")
    st.divider()
    st.markdown("**💡 Quick tips**")
    st.caption("Ask focused questions and check the PDF page references in each answer.")
    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# -------------------- BOOK CHAT --------------------
with chat_tab:
    st.markdown('<div class="section-heading">💬 Ask your textbooks</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Ask a concept question or request an explanation from the supplied Fiore books.</div>', unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if not st.session_state.messages:
        st.info("👋 Welcome! Try asking: **What is Ohm's law?**")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("sources"):
                with st.expander("📑 View textbook sources"):
                    for i, source in enumerate(message["sources"], 1):
                        st.markdown(
                            f"**[{i}] {source.get('book', 'Textbook')}** · "
                            f"PDF page **{source.get('page', '?')}**"
                        )
                        if source.get("section"):
                            st.caption(source["section"])
                        if source.get("text"):
                            st.write(source["text"])

    question = st.chat_input("✍️  Ask an electronics question...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("🔎 Searching the textbooks..."):
                try:
                    result = answer_question(question)
                    if isinstance(result, tuple) and len(result) >= 2:
                        answer_text, sources = result[0], result[1]
                    elif isinstance(result, dict):
                        answer_text = result.get("answer", result.get("text", str(result)))
                        sources = result.get("sources", [])
                    else:
                        answer_text, sources = str(result), []

                    st.markdown(answer_text)
                    if sources:
                        with st.expander("📑 View textbook sources"):
                            for i, source in enumerate(sources, 1):
                                st.markdown(
                                    f"**[{i}] {source.get('book', 'Textbook')}** · "
                                    f"PDF page **{source.get('page', '?')}**"
                                )
                                if source.get("section"):
                                    st.caption(source["section"])
                                if source.get("text"):
                                    st.write(source["text"])

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": str(answer_text),
                        "sources": sources or [],
                    })
                except Exception as exc:
                    error_text = f"Something went wrong: {exc}"
                    st.error(error_text)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_text,
                        "sources": [],
                    })

# -------------------- CALCULATOR --------------------
with calculator_tab:
    st.markdown('<div class="section-heading">🧮 Electronics calculator</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Choose a formula, enter the known values, and calculate the result.</div>', unsafe_allow_html=True)

    calculation = st.selectbox(
        "⚡ Select a calculation",
        [
            "Ohm's law",
            "Electrical power",
            "Series resistance",
            "Parallel resistance",
            "RC time constant",
            "JFET drain current",
            "JFET common-source voltage gain",
        ],
    )

    def optional_number(label, key):
        raw = st.text_input(label, key=key, placeholder="Leave blank if unknown")
        if not raw.strip():
            return None
        try:
            return float(raw)
        except ValueError:
            st.error(f"{label}: please enter a valid number.")
            st.stop()

    with st.container(border=True):
        st.markdown(f"**🛠️ {calculation}**")
        with st.form("calculator_form"):
            values = {}
            if calculation == "Ohm's law":
                values["voltage"] = optional_number("Voltage (V)", "ohm_v")
                values["current"] = optional_number("Current (A)", "ohm_i")
                values["resistance"] = optional_number("Resistance (Ω)", "ohm_r")
                st.caption("Enter any two values; leave the unknown value blank.")
            elif calculation == "Electrical power":
                values["voltage"] = optional_number("Voltage (V)", "power_v")
                values["current"] = optional_number("Current (A)", "power_i")
                values["power"] = optional_number("Power (W)", "power_p")
                st.caption("Enter any two values; leave the unknown value blank.")
            elif calculation in ("Series resistance", "Parallel resistance"):
                raw = st.text_input("Resistances (Ω), comma-separated", key="resistors", placeholder="Example: 10, 20, 30")
                try:
                    values["resistances"] = [float(x.strip()) for x in raw.split(",") if x.strip()]
                except ValueError:
                    st.error("Enter resistances as numbers separated by commas.")
                    st.stop()
            elif calculation == "RC time constant":
                values["resistance_ohms"] = optional_number("Resistance (Ω)", "rc_r")
                values["capacitance_farads"] = optional_number("Capacitance (F)", "rc_c")
            elif calculation == "JFET drain current":
                values["idss_ma"] = optional_number("IDSS (mA)", "jfet_idss")
                values["vgs"] = optional_number("VGS (V)", "jfet_vgs")
                values["vgs_off"] = optional_number("VGS(off) (V)", "jfet_off")
            else:
                values["gm_s"] = optional_number("Transconductance gm (S)", "gain_gm")
                values["load_ohms"] = optional_number("Load resistance (Ω)", "gain_load")
                values["source_resistance_ohms"] = optional_number("Source resistance (Ω), optional", "gain_rs")
                if values["source_resistance_ohms"] is None:
                    values["source_resistance_ohms"] = 0.0

            submitted = st.form_submit_button("✨ Calculate result", use_container_width=True)

    if submitted:
        try:
            if calculation == "Ohm's law":
                result = solve_ohms_law(**values)
            elif calculation == "Electrical power":
                result = solve_power(**values)
            elif calculation == "Series resistance":
                result = series_resistance(values["resistances"])
            elif calculation == "Parallel resistance":
                result = parallel_resistance(values["resistances"])
            elif calculation == "RC time constant":
                result = rc_time_constant(**values)
            elif calculation == "JFET drain current":
                result = jfet_drain_current(**values)
            else:
                result = jfet_common_source_gain(**values)

            if isinstance(result, dict):
                st.markdown("### ✅ Calculation result")
                if result.get("formula"):
                    st.markdown(f"**Formula:** `{result['formula']}`")
                if result.get("substitution"):
                    st.write(f"**Working:** {result['substitution']}")
                value = result.get("result", result.get("value"))
                unit = result.get("unit", "")
                if value is not None:
                    st.success(f"Result: {value} {unit}")
                if result.get("source"):
                    st.caption(f"📖 Textbook source: {result['source']}")
                if not any(result.get(k) is not None for k in ("result", "value")):
                    st.json(result)
            else:
                st.markdown("### ✅ Calculation result")
                st.write(result)
        except Exception as exc:
            st.error(f"Could not calculate: {exc}")

st.markdown('<div class="footer-note">Built for the EDIO Labs AI & Research Internship Challenge · Fiore Electronics Textbooks</div>', unsafe_allow_html=True)
