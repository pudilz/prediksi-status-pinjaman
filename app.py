import streamlit as st
import pandas as pd
import joblib


# ==================================================
# 1. KONFIGURASI HALAMAN
# ==================================================

st.set_page_config(
    page_title="Prediksi Status Pinjaman",
    page_icon="🏦",
    layout="wide"
)

if "halaman" not in st.session_state:
    st.session_state.halaman = "beranda"


def pindah_halaman(nama):
    st.session_state.halaman = nama


# ==================================================
# 2. TAMPILAN (CSS)
# ==================================================

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #F6F7F9;
    --surface: #FFFFFF;
    --ink: #14181F;
    --muted: #5F6B7A;
    --line: #E1E5EA;
    --line-strong: #C9D0D8;
    --ok: #2E7D5B;
    --bad: #B54A3C;
}

html, body, .stApp, .stApp * {
    font-family: 'Hanken Grotesk', 'Helvetica Neue', Arial, sans-serif;
}
.stApp { background: var(--bg); }

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

.block-container {
    max-width: 1000px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 4rem !important;
}

/* ---------- Bar atas ---------- */
.topbar {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
    padding-bottom: 14px;
    margin-bottom: 14px;
    border-bottom: 1px solid var(--line);
}
.topbar .brand { font-weight: 600; font-size: 1rem; color: var(--ink); }
.topbar .topnote { color: var(--muted); font-size: 0.85rem; }

/* ---------- Beranda ---------- */
.hero-title {
    font-weight: 600;
    font-size: 3rem;
    line-height: 1.08;
    letter-spacing: -0.03em;
    color: var(--ink);
    max-width: 38rem;
    margin: 4.5rem 0 1.2rem 0;
}
.hero-text {
    color: var(--muted);
    font-size: 1.1rem;
    line-height: 1.65;
    max-width: 34rem;
    margin-bottom: 2rem;
}

.sec {
    font-weight: 600;
    font-size: 1.1rem;
    color: var(--ink);
    margin: 5rem 0 0.6rem 0;
}

.lg-row {
    display: grid;
