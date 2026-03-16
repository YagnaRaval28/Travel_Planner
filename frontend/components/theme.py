import streamlit as st


def render_light_theme() -> None:
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
  --tp-bg: #f7faf7;
  --tp-surface: #ffffff;
  --tp-text: #000000;
  --tp-muted: #000000;
  --tp-primary: #15744e;
  --tp-primary-soft: #e6f5ee;
  --tp-border: #dfe8e2;
  --tp-shadow: 0 12px 30px rgba(24, 70, 44, 0.08);
}

html, body, [class*="css"]  {
  font-family: 'Manrope', sans-serif;
  color: #000000 !important;
}

p, span, label, small, div, h1, h2, h3, h4, h5, h6 {
  color: #000000 !important;
}

[data-testid="stMarkdownContainer"] *,
[data-testid="stText"] *,
[data-testid="stCaptionContainer"] * {
  color: #000000 !important;
}

[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(1000px 450px at 90% -10%, #d8f4e7 0%, rgba(216, 244, 231, 0) 70%),
    radial-gradient(900px 420px at -10% 0%, #fff2dc 0%, rgba(255, 242, 220, 0) 68%),
    var(--tp-bg);
}

[data-testid="stHeader"] {
  background: transparent;
}

[data-testid="stSidebar"] {
  background: #f2f7f3;
  border-right: 1px solid var(--tp-border);
}

[data-testid="stForm"] {
  background: var(--tp-surface);
  border: 1px solid var(--tp-border);
  border-radius: 18px;
  padding: 1rem 1rem 0.5rem;
  box-shadow: var(--tp-shadow);
}

.tp-hero {
  background: linear-gradient(145deg, #ffffff 0%, #ecf8f2 100%);
  border: 1px solid #d7e9de;
  border-radius: 22px;
  padding: 1.2rem 1.4rem;
  box-shadow: var(--tp-shadow);
  margin-bottom: 0.9rem;
}

.tp-hero h1 {
  margin: 0 0 0.35rem 0;
  font-size: 2.05rem;
  font-weight: 800;
  color: var(--tp-text);
  letter-spacing: -0.02em;
}

.tp-hero p {
  margin: 0;
  color: #000000;
  font-size: 1rem;
}

.tp-chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-top: 0.8rem;
}

.tp-chip {
  padding: 0.24rem 0.62rem;
  border-radius: 999px;
  border: 1px solid #cde7d8;
  background: #f6fff9;
  color: #000000;
  font-size: 0.8rem;
  font-weight: 700;
}

div.stButton > button,
div.stFormSubmitButton > button {
  border-radius: 12px;
  border: 1px solid #000000;
  background: #f2f2f2;
  color: #000000;
  font-weight: 700;
  transition: all 0.2s ease;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
  transform: translateY(-1px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
}

div.stTextInput input,
div.stDateInput input,
div.stTextArea textarea,
div[data-baseweb="select"] > div {
  border-radius: 12px;
  border: 1px solid #d5e2d9 !important;
  background: #ffffff;
  color: #000000 !important;
}

div.stTextInput input::placeholder,
div.stTextArea textarea::placeholder {
  color: #000000 !important;
  opacity: 0.65;
}

a, a:visited, a:hover, a:active {
  color: #000000 !important;
}

div[data-testid="stMetric"] {
  background: #ffffff;
  border: 1px solid var(--tp-border);
  border-radius: 14px;
  padding: 0.5rem 0.65rem;
  box-shadow: 0 6px 18px rgba(15, 64, 42, 0.05);
}

div[data-baseweb="tab-list"] {
  background: #edf4ef;
  border-radius: 12px;
  padding: 0.2rem;
}

button[role="tab"] {
  border-radius: 10px !important;
}

.tp-card {
  border: 1px solid var(--tp-border);
  border-radius: 16px;
  padding: 0.9rem 1rem;
  background: #ffffff;
  box-shadow: 0 8px 20px rgba(17, 61, 40, 0.05);
}

.tp-section-title {
  font-size: 1.15rem;
  font-weight: 800;
  color: #000000;
  margin-bottom: 0.4rem;
}

.tp-subtle {
  color: #000000;
  font-size: 0.9rem;
}
</style>
        """,
        unsafe_allow_html=True,
    )
