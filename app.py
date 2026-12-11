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
/* Jangan timpa font ikon bawaan Streamlit */
[data-testid="stIconMaterial"],
.material-symbols-rounded,
span[class*="material-symbols"] {
    font-family: 'Material Symbols Rounded', 'Material Symbols Outlined' !important;
}
:root, html { color-scheme: light; }
.stApp { background: var(--bg); color: var(--ink); }

/* Warna eksplisit agar tetap terbaca di tema gelap maupun terang */
input, textarea {
    color: var(--ink) !important;
    -webkit-text-fill-color: var(--ink) !important;
    caret-color: var(--ink);
}
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label { color: var(--ink) !important; }
[data-testid="stNumberInputContainer"] button {
    background: transparent !important;
    color: var(--ink) !important;
}
[data-testid="stNumberInputContainer"] button svg,
[data-testid="stSelectbox"] svg { fill: var(--ink) !important; color: var(--ink) !important; }
[data-testid="stSelectbox"] * { color: var(--ink) !important; }
[role="listbox"],
[role="listbox"] [role="option"],
div[data-baseweb="popover"] > div {
    background: #FFFFFF !important;
    color: var(--ink) !important;
}
[role="listbox"] [role="option"] * { color: var(--ink) !important; }
[role="listbox"] [role="option"]:hover { background: var(--bg) !important; }
[data-testid="stMetricLabel"] * { color: var(--muted) !important; }
[data-testid="stMetricValue"] * { color: var(--ink) !important; }
button p { color: inherit !important; }

[data-testid="stExpander"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 8px;
}
[data-testid="stExpander"] details { border: none !important; background: var(--surface) !important; }
[data-testid="stExpander"] summary { background: var(--surface) !important; border-radius: 8px; }
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary * { color: var(--ink) !important; }

/* ---------- Grafik batang ---------- */
.bar {
    display: flex;
    height: 10px;
    border-radius: 5px;
    overflow: hidden;
    background: var(--line);
    margin: 6px 0 14px 0;
}
.bar-ok { background: var(--ok); }
.bar-bad { background: var(--bad); }
.bar-pokok { background: #3B4A5E; }
.bar-bunga { background: #A9B4C2; }
.comp-label { font-size: 0.85rem; color: var(--muted); margin: 14px 0 0 0; }
.legend { display: flex; gap: 22px; flex-wrap: wrap; font-size: 0.86rem; color: var(--ink); margin: 0 0 12px 0; }
.sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 6px; }
.sw.pokok { background: #3B4A5E; }
.sw.bunga { background: #A9B4C2; }

.sched { max-height: 320px; overflow: auto; }
.sched table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
.sched th {
    position: sticky; top: 0;
    background: var(--surface);
    text-align: right; color: var(--muted); font-weight: 500;
    padding: 8px 10px; border-bottom: 1px solid var(--line-strong);
}
.sched td {
    text-align: right; padding: 7px 10px;
    border-bottom: 1px solid var(--line);
    font-variant-numeric: tabular-nums; color: var(--ink);
}
.sched th:first-child, .sched td:first-child { text-align: left; }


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
    grid-template-columns: 2rem 14rem 1fr;
    gap: 0 16px;
    padding: 14px 0;
    border-top: 1px solid var(--line);
    align-items: baseline;
}
.lg-row.plain { grid-template-columns: 14rem 1fr; }
.lg-row:last-of-type { border-bottom: 1px solid var(--line); }
.lg-row .no { color: var(--muted); font-weight: 500; font-variant-numeric: tabular-nums; }
.lg-row .lg-t { font-weight: 600; color: var(--ink); }
.lg-row .lg-d { color: var(--muted); line-height: 1.5; }

.note {
    margin-top: 3.5rem;
    color: var(--muted);
    font-size: 0.85rem;
    line-height: 1.6;
    max-width: 40rem;
}

@media (max-width: 800px) {
    .topbar .topnote { display: none; }
    .hero-title { font-size: 2.2rem; margin-top: 2.5rem; }
    .lg-row, .lg-row.plain { grid-template-columns: 1fr; gap: 2px; }
}

/* ---------- Halaman prediksi ---------- */
.page-title {
    font-weight: 600;
    font-size: 2rem;
    letter-spacing: -0.02em;
    color: var(--ink);
    margin: 1.6rem 0 0.2rem 0;
}
.page-sub { color: var(--muted); margin-bottom: 1.4rem; }

[class*="st-key-card"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 20px 24px 12px 24px;
    margin-bottom: 14px;
}
.card-title { font-weight: 600; font-size: 1.05rem; color: var(--ink); }
.card-sub { color: var(--muted); font-size: 0.88rem; margin: 2px 0 16px 0; }

[data-testid="stWidgetLabel"] p { font-weight: 500; color: var(--ink); font-size: 0.9rem; }

[data-testid="stNumberInputContainer"],
[data-testid="stTextInputRootElement"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div:first-child,
[data-testid="stSelectbox"] .react-aria-ComboBox > div[role="group"] {
    background: #FFFFFF !important;
    border: 1px solid var(--line-strong) !important;
    border-radius: 6px !important;
}

[data-testid="stMetric"] {
    background: transparent;
    border: none;
    padding: 4px 0 8px 0;
}
[data-testid="stMetricLabel"] p { color: var(--muted); font-size: 0.85rem; font-weight: 400; }
[data-testid="stMetricValue"] { font-weight: 600; font-size: 1.5rem; font-variant-numeric: tabular-nums; color: var(--ink); }
[data-testid="stMetricValue"] * { overflow: visible !important; text-overflow: clip !important; }

button[data-testid="stBaseButton-primary"],
button[kind="primary"] {
    background: var(--ink) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--ink) !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    padding: 0.65rem 1.4rem !important;
}
button[data-testid="stBaseButton-primary"]:hover,
button[kind="primary"]:hover { opacity: 0.88; }
button[data-testid="stBaseButton-secondary"],
button[kind="secondary"] {
    background: transparent !important;
    border: 1px solid var(--line-strong) !important;
    color: var(--ink) !important;
    border-radius: 6px !important;
    font-weight: 500 !important;
}

.verdict {
    margin-top: 10px;
    background: var(--surface);
    border: 1px solid var(--line);
    border-left: 4px solid var(--ok);
    border-radius: 8px;
    padding: 22px 26px;
}
.verdict.bad { border-left-color: var(--bad); }
.verdict .v-label { color: var(--muted); font-size: 0.85rem; }
.verdict .v-title { font-weight: 600; font-size: 2rem; letter-spacing: -0.02em; color: var(--ok); margin: 2px 0 6px 0; }
.verdict.bad .v-title { color: var(--bad); }
.verdict .v-text { color: var(--muted); font-size: 0.93rem; line-height: 1.5; margin-bottom: 16px; }
.verdict .pr {
    display: flex;
    justify-content: space-between;
    padding: 9px 0;
    border-top: 1px solid var(--line);
    color: var(--ink);
}
.verdict .pr b { font-weight: 600; font-variant-numeric: tabular-nums; }
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# ==================================================
# 3. LOAD MODEL MACHINE LEARNING
# ==================================================

@st.cache_resource
def load_model():
    return joblib.load("model_status_pinjaman.pkl")


# ==================================================
# 4. FORMAT DOLLAR AMERIKA (USD)
# ==================================================

def format_usd(nilai):
    return "$" + f"{nilai:,.2f}"


# ==================================================
# 5. BAR ATAS
# ==================================================

def bar_atas():
    st.markdown(
        "<div class='topbar'>"
        "<span class='brand'>Prediksi status pinjaman</span>"
        "<span class='topnote'>Seluruh nilai dalam USD</span>"
        "</div>",
        unsafe_allow_html=True
    )


# ==================================================
# 6. HALAMAN BERANDA
# ==================================================

def halaman_beranda():

    bar_atas()

    st.markdown(
        "<div class='hero-title'>Perkirakan hasil pengajuan pinjaman sebelum Anda mengajukannya.</div>"
        "<div class='hero-text'>Masukkan data pemohon dan rincian pinjaman. "
        "Model memperkirakan apakah pengajuan diterima atau ditolak, "
        "lengkap dengan peluangnya dan simulasi angsuran bulanan.</div>",
        unsafe_allow_html=True
    )

    st.button(
        "Mulai prediksi",
        type="primary",
        on_click=pindah_halaman,
        args=("prediksi",)
    )

    st.markdown(
        "<div class='sec'>Cara kerja</div>"
        "<div class='lg-row'><span class='no'>1</span>"
        "<span class='lg-t'>Isi data</span>"
        "<span class='lg-d'>Profil pemohon, riwayat kredit, lalu jumlah, bunga, dan tujuan pinjaman.</span></div>"
        "<div class='lg-row'><span class='no'>2</span>"
        "<span class='lg-t'>Periksa angsuran</span>"
        "<span class='lg-d'>Total bunga, angsuran bulanan, komposisi pembayaran, dan jadwal angsuran dihitung otomatis dengan bunga flat.</span></div>"
        "<div class='lg-row'><span class='no'>3</span>"
        "<span class='lg-t'>Baca hasilnya</span>"
        "<span class='lg-d'>Status diterima atau ditolak, disertai persentase peluangnya.</span></div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='sec'>Data yang dinilai model</div>"
        "<div class='lg-row plain'><span class='lg-t'>Pendapatan dan pekerjaan</span>"
        "<span class='lg-d'>Usia, status pekerjaan, lama bekerja, pendapatan tahunan.</span></div>"
        "<div class='lg-row plain'><span class='lg-t'>Skor dan riwayat kredit</span>"
        "<span class='lg-d'>Skor kredit dan lama riwayat kredit.</span></div>"
        "<div class='lg-row plain'><span class='lg-t'>Tabungan dan hutang</span>"
        "<span class='lg-d'>Aset tabungan dan hutang yang sedang berjalan.</span></div>"
        "<div class='lg-row plain'><span class='lg-t'>Catatan pembayaran</span>"
        "<span class='lg-d'>Gagal bayar, tunggakan 2 tahun terakhir, catatan negatif.</span></div>"
        "<div class='lg-row plain'><span class='lg-t'>Rincian pinjaman</span>"
        "<span class='lg-d'>Tipe produk, tujuan, jumlah pinjaman, suku bunga.</span></div>"
        "<div class='lg-row plain'><span class='lg-t'>Rasio beban</span>"
        "<span class='lg-d'>Hutang dan pinjaman dibandingkan dengan pendapatan.</span></div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='note'>Hasil adalah estimasi berdasarkan pola data yang dipakai "
        "melatih model. Ini bukan keputusan resmi pemberi pinjaman.</div>",
        unsafe_allow_html=True
    )


# ==================================================
# 7. HALAMAN PREDIKSI
# ==================================================

def halaman_prediksi():

    bar_atas()

    st.button(
        "Kembali ke beranda",
        on_click=pindah_halaman,
        args=("beranda",)
    )

    st.markdown(
        "<div class='page-title'>Data pengajuan</div>"
        "<div class='page-sub'>Isi semua kolom, lalu jalankan prediksi di bagian bawah.</div>",
        unsafe_allow_html=True
    )

    try:
        model = load_model()

    except Exception as e:
        st.error(f"Gagal memuat model: {e}")
        st.stop()

    # --------------------------------------------------
    # DATA PEMOHON
    # --------------------------------------------------

    with st.container(key="card_pemohon"):

        st.markdown(
            "<div class='card-title'>Data pemohon</div>"
            "<div class='card-sub'>Profil, penghasilan, dan kondisi keuangan pemohon.</div>",
            unsafe_allow_html=True
        )

        col1, col2 = st.columns(2, gap="large")

        with col1:

            usia = st.number_input(
                "Usia",
                min_value=18,
                max_value=70,
                value=30,
                step=1
            )

            status_pekerjaan = st.selectbox(
                "Status Pekerjaan",
                [
                    "Bekerja",
                    "Mahasiswa",
                    "Wiraswasta"
                ]
            )

            lama_bekerja_tahun = st.number_input(
                "Lama Bekerja (Tahun)",
                min_value=0.0,
                max_value=39.9,
                value=5.0,
                step=0.5
            )

            pendapatan_tahunan = st.number_input(
                "Pendapatan Tahunan (USD)",
                min_value=15000,
                max_value=250000,
                value=50000,
                step=1000
            )

            skor_kredit = st.number_input(
                "Skor Kredit",
                min_value=348,
                max_value=850,
                value=643,
                step=1
            )

            lama_riwayat_kredit_tahun = st.number_input(
                "Lama Riwayat Kredit (Tahun)",
                min_value=0.0,
                max_value=30.0,
                value=5.0,
                step=0.5
            )

        with col2:

            aset_tabungan = st.number_input(
                "Aset Tabungan (USD)",
                min_value=0,
                max_value=300000,
                value=10000,
                step=1000
            )

            hutang_saat_ini = st.number_input(
                "Hutang Saat Ini (USD)",
                min_value=60,
                max_value=163344,
                value=5000,
                step=500
            )

            gagal_bayar_tercatat = st.selectbox(
                "Pernah Gagal Bayar?",
                [0, 1],
                format_func=lambda x: "Tidak" if x == 0 else "Ya"
            )

            tunggakan_2thn_terakhir = st.number_input(
                "Jumlah Tunggakan 2 Tahun Terakhir",
                min_value=0,
                max_value=9,
                value=0,
                step=1
            )

            catatan_negatif = st.number_input(
                "Jumlah Catatan Negatif",
                min_value=0,
                max_value=4,
                value=0,
                step=1
            )

    # --------------------------------------------------
    # INFORMASI PINJAMAN
    # --------------------------------------------------

    with st.container(key="card_pinjaman"):

        st.markdown(
            "<div class='card-title'>Informasi pinjaman</div>"
            "<div class='card-sub'>Rincian pinjaman yang diajukan.</div>",
            unsafe_allow_html=True
        )

        col3, col4 = st.columns(2, gap="large")

        with col3:

            tipe_produk = st.selectbox(
                "Tipe Produk",
                [
                    "Kartu Kredit",
                    "Kredit Berjalan",
                    "Pinjaman Pribadi"
                ]
            )

            tujuan_pinjaman = st.selectbox(
                "Tujuan Pinjaman",
                [
                    "Bisnis",
                    "Konsolidasi Hutang",
                    "Medis",
                    "Pendidikan",
                    "Pribadi",
                    "Renovasi Rumah"
                ]
            )

        with col4:

            jumlah_pinjaman = st.number_input(
                "Jumlah Pinjaman (USD)",
                min_value=500,
                max_value=100000,
                value=10000,
                step=500
            )

            suku_bunga = st.number_input(
                "Suku Bunga (%)",
                min_value=6.0,
                max_value=23.0,
                value=15.0,
                step=0.5
            )

    # --------------------------------------------------
    # SIMULASI ANGSURAN (BUNGA FLAT)
    # --------------------------------------------------

    with st.container(key="card_simulasi"):

        st.markdown(
            "<div class='card-title'>Simulasi angsuran</div>"
            "<div class='card-sub'>Dihitung dengan bunga flat berdasarkan jumlah, bunga, dan tenor.</div>",
            unsafe_allow_html=True
        )

        tenor_pinjaman = st.number_input(
            "Tenor Pinjaman (Bulan)",
            min_value=1,
            value=12,
            step=1
        )

        bunga_total = (
            jumlah_pinjaman
            * (suku_bunga / 100)
            * (tenor_pinjaman / 12)
        )

        total_pembayaran = (
            jumlah_pinjaman + bunga_total
        )

        angsuran_pokok = (
            jumlah_pinjaman / tenor_pinjaman
        )

        angsuran_bunga = (
            bunga_total / tenor_pinjaman
        )

        angsuran_bulanan = (
            angsuran_pokok + angsuran_bunga
        )

        m1, m2, m3, m4 = st.columns(4)

        m1.metric("Total Bunga", format_usd(bunga_total))
        m2.metric("Total Pembayaran", format_usd(total_pembayaran))
        m3.metric("Angsuran Pokok/Bulan", format_usd(angsuran_pokok))
        m4.metric("Angsuran Bulanan", format_usd(angsuran_bulanan))

        pct_pokok = (
            jumlah_pinjaman / total_pembayaran * 100
            if total_pembayaran > 0 else 0
        )
        pct_bunga = 100 - pct_pokok

        st.markdown(
            "<div class='comp-label'>Komposisi total pembayaran</div>"
            "<div class='bar'>"
            "<div class='bar-pokok' style='width:" + f"{pct_pokok:.2f}" + "%'></div>"
            "<div class='bar-bunga' style='width:" + f"{pct_bunga:.2f}" + "%'></div>"
            "</div>"
            "<div class='legend'>"
            "<span><i class='sw pokok'></i>Pokok " + format_usd(jumlah_pinjaman) + "</span>"
            "<span><i class='sw bunga'></i>Bunga " + format_usd(bunga_total) + "</span>"
            "</div>",
            unsafe_allow_html=True
        )

        with st.expander("Lihat jadwal angsuran"):

            baris = ""
            sisa = float(jumlah_pinjaman)

            for bulan in range(1, int(tenor_pinjaman) + 1):
                sisa = max(sisa - angsuran_pokok, 0.0)
                baris += (
                    "<tr><td>" + str(bulan) + "</td>"
                    "<td>" + format_usd(angsuran_pokok) + "</td>"
                    "<td>" + format_usd(angsuran_bunga) + "</td>"
                    "<td>" + format_usd(angsuran_bulanan) + "</td>"
                    "<td>" + format_usd(sisa) + "</td></tr>"
                )

            st.markdown(
                "<div class='sched'><table>"
                "<thead><tr><th>Bulan</th><th>Pokok</th><th>Bunga</th>"
                "<th>Angsuran</th><th>Sisa pokok</th></tr></thead>"
                "<tbody>" + baris + "</tbody></table></div>",
                unsafe_allow_html=True
            )

    # --------------------------------------------------
    # PERHITUNGAN RASIO
    # --------------------------------------------------

    rasio_hutang_terhadap_pendapatan = (
        hutang_saat_ini / pendapatan_tahunan
        if pendapatan_tahunan > 0 else 0
    )

    rasio_pinjaman_terhadap_pendapatan = (
        jumlah_pinjaman / pendapatan_tahunan
        if pendapatan_tahunan > 0 else 0
    )

    rasio_pembayaran_terhadap_pendapatan = (
        jumlah_pinjaman / (3 * pendapatan_tahunan)
        if pendapatan_tahunan > 0 else 0
    )

    # --------------------------------------------------
    # INDIKATOR RIWAYAT BERMASALAH
    # --------------------------------------------------

    indikator_riwayat_bermasalah = int(
        gagal_bayar_tercatat > 0
        or tunggakan_2thn_terakhir > 0
        or catatan_negatif > 0
    )

    # --------------------------------------------------
    # DATA UNTUK PREDIKSI
    # --------------------------------------------------

    data = pd.DataFrame([{

        "usia": usia,
        "status_pekerjaan": status_pekerjaan,
        "lama_bekerja_tahun": lama_bekerja_tahun,
        "pendapatan_tahunan": pendapatan_tahunan,
        "skor_kredit": skor_kredit,
        "lama_riwayat_kredit_tahun": lama_riwayat_kredit_tahun,
        "aset_tabungan": aset_tabungan,
        "hutang_saat_ini": hutang_saat_ini,
        "gagal_bayar_tercatat": gagal_bayar_tercatat,
        "tunggakan_2thn_terakhir": tunggakan_2thn_terakhir,
        "catatan_negatif": catatan_negatif,
        "tipe_produk": tipe_produk,
        "tujuan_pinjaman": tujuan_pinjaman,
        "jumlah_pinjaman": jumlah_pinjaman,
        "suku_bunga": suku_bunga,
        "rasio_hutang_terhadap_pendapatan": rasio_hutang_terhadap_pendapatan,
        "rasio_pinjaman_terhadap_pendapatan": rasio_pinjaman_terhadap_pendapatan,
        "rasio_pembayaran_terhadap_pendapatan": rasio_pembayaran_terhadap_pendapatan,
        "indikator_riwayat_bermasalah": indikator_riwayat_bermasalah

    }])

    # --------------------------------------------------
    # TOMBOL PREDIKSI
    # --------------------------------------------------

    if st.button(
        "Prediksi status pinjaman",
        type="primary",
        width="stretch"
    ):

        try:

            hasil = model.predict(data)[0]

            diterima = int(hasil) == 1

            if hasattr(model, "predict_proba"):

                probabilitas = model.predict_proba(data)[0]

                probabilitas_kelas = {
                    int(kelas): float(nilai)
                    for kelas, nilai in zip(
                        model.classes_,
                        probabilitas
                    )
                }

                prob_ditolak = (
                    probabilitas_kelas.get(0, 0) * 100
                )

                prob_diterima = (
                    probabilitas_kelas.get(1, 0) * 100
                )

            else:
                prob_ditolak = None
                prob_diterima = None

            def persen(x):
                return f"{x:.2f}%".replace(".", ",")

            if prob_diterima is not None:
                bar_peluang = (
                    "<div class='bar'>"
                    "<div class='bar-ok' style='width:" + f"{prob_diterima:.2f}" + "%'></div>"
                    "<div class='bar-bad' style='width:" + f"{prob_ditolak:.2f}" + "%'></div>"
                    "</div>"
                    "<div class='pr'><span>Peluang diterima</span><b>"
                    + persen(prob_diterima) + "</b></div>"
                    "<div class='pr'><span>Peluang ditolak</span><b>"
                    + persen(prob_ditolak) + "</b></div>"
                )
            else:
                bar_peluang = ""

            st.markdown(
                "<div class='verdict"
                + ("" if diterima else " bad")
                + "'>"
                "<div class='v-label'>Hasil prediksi</div>"
                "<div class='v-title'>"
                + ("Pinjaman diterima" if diterima else "Pinjaman ditolak")
                + "</div>"
                "<div class='v-text'>"
                + (
                    "Berdasarkan data yang dimasukkan, model memperkirakan pengajuan ini disetujui."
                    if diterima else
                    "Berdasarkan data yang dimasukkan, model memperkirakan pengajuan ini tidak disetujui."
                )
                + "</div>"
                + bar_peluang
                + "</div>",
                unsafe_allow_html=True
            )

            st.markdown(
                "<div class='note'>Hasil prediksi merupakan estimasi berdasarkan "
                "pola data yang digunakan untuk melatih model, bukan keputusan resmi "
                "dari pemberi pinjaman.</div>",
                unsafe_allow_html=True
            )

        except Exception as e:

            st.error(
                f"Terjadi kesalahan saat melakukan prediksi: {e}"
            )


# ==================================================
# 8. NAVIGASI HALAMAN
# ==================================================

if st.session_state.halaman == "beranda":
    halaman_beranda()
else:
    halaman_prediksi()
