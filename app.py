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
@import url('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&display=swap');

:root {
    --paper: #EEF1EA;
    --sheet: #F9FAF6;
    --ink: #101B33;
    --muted: #55607A;
    --rule: #C5CDBF;
    --ok: #1F6F4A;
    --bad: #B8321F;
}

html, body, .stApp, .stApp * {
    font-family: 'Archivo', 'Helvetica Neue', Arial, sans-serif;
}
.stApp {
    background-color: var(--paper);
    background-image: repeating-linear-gradient(
        to bottom, transparent 0, transparent 31px,
        rgba(16, 27, 51, 0.045) 31px, rgba(16, 27, 51, 0.045) 32px
    );
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

.block-container {
    max-width: 1080px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 4rem !important;
}

h1, h2, h3 { color: var(--ink); }

/* ---------- Bar atas ---------- */
.topbar {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
    padding-bottom: 10px;
    border-bottom: 3px double var(--ink);
    margin-bottom: 14px;
}
.topbar .brand {
    font-weight: 800;
    font-stretch: 112%;
    font-size: 1.05rem;
    color: var(--ink);
}
.topbar .topnote { color: var(--muted); font-size: 0.85rem; }

/* ---------- Hero ---------- */
.hero-title {
    font-weight: 800;
    font-stretch: 112%;
    font-size: 3.1rem;
    line-height: 1.04;
    letter-spacing: -0.02em;
    color: var(--ink);
    margin: 2.6rem 0 1.2rem 0;
}
.hero-text {
    color: var(--muted);
    font-size: 1.08rem;
    line-height: 1.6;
    max-width: 30rem;
    margin-bottom: 1.8rem;
}

/* ---------- Lembar contoh ---------- */
.slip {
    position: relative;
    background: var(--sheet);
    border: 1px solid rgba(16, 27, 51, 0.35);
    border-radius: 2px;
    padding: 20px 24px 86px 24px;
    margin-top: 2.2rem;
}
.slip-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-weight: 700;
    font-stretch: 108%;
    color: var(--ink);
    padding-bottom: 8px;
    margin-bottom: 8px;
    border-bottom: 3px double var(--ink);
}
.slip-head .tag { font-weight: 500; font-stretch: 100%; font-size: 0.8rem; color: var(--muted); }

.lr {
    display: flex;
    align-items: baseline;
    padding: 7px 0;
    color: var(--ink);
    font-size: 0.97rem;
}
.lr i {
    flex: 1;
    border-bottom: 1px dotted rgba(16, 27, 51, 0.55);
    margin: 0 8px;
    transform: translateY(-3px);
}
.lr b { font-weight: 700; font-variant-numeric: tabular-nums; }
.lr.total { font-weight: 700; }

/* ---------- Cap ---------- */
.stamp {
    display: inline-block;
    border: 4px double var(--c, var(--ok));
    color: var(--c, var(--ok));
    padding: 4px 18px;
    font-weight: 800;
    font-stretch: 125%;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    font-size: 1.9rem;
    line-height: 1.2;
    transform: rotate(-6deg);
    mix-blend-mode: multiply;
    opacity: 0.92;
    border-radius: 3px;
}
.stamp.bad { --c: var(--bad); }
.stamp.slam { animation: slam 0.45s cubic-bezier(.2, .9, .3, 1.15) both; }
@keyframes slam {
    0%   { transform: rotate(-14deg) scale(1.9); opacity: 0; }
    55%  { opacity: 1; }
    100% { transform: rotate(-6deg) scale(1); opacity: 0.92; }
}
@media (prefers-reduced-motion: reduce) { .stamp.slam { animation: none; } }

.slip .stamp-pos { position: absolute; right: 22px; bottom: 18px; }

/* ---------- Bagian umum ---------- */
.sec {
    font-weight: 800;
    font-stretch: 110%;
    font-size: 1.35rem;
    color: var(--ink);
    border-top: 3px double var(--ink);
    padding-top: 10px;
    margin: 3.4rem 0 0.6rem 0;
}
.sec-sub { color: var(--muted); margin-bottom: 0.6rem; }

.lg-row {
    display: grid;
    grid-template-columns: 2.2rem 1fr 1.8fr;
    gap: 0 16px;
    padding: 14px 0;
    border-bottom: 1px solid var(--rule);
    align-items: baseline;
}
.lg-row.plain { grid-template-columns: 1fr 1.8fr; }
.lg-row .no { font-weight: 800; font-stretch: 112%; font-variant-numeric: tabular-nums; }
.lg-row .lg-t { font-weight: 700; color: var(--ink); }
.lg-row .lg-d { color: var(--muted); line-height: 1.5; }

.note {
    margin-top: 3rem;
    color: var(--muted);
    font-size: 0.85rem;
    line-height: 1.6;
    max-width: 44rem;
}

@media (max-width: 800px) {
    .topbar .topnote { display: none; }
    .hero-title { font-size: 2.3rem; }
    .lg-row, .lg-row.plain { grid-template-columns: 1fr; gap: 2px; }
}

/* ---------- Halaman prediksi ---------- */
.page-title {
    font-weight: 800;
    font-stretch: 112%;
    font-size: 2.2rem;
    letter-spacing: -0.015em;
    color: var(--ink);
    margin: 1.4rem 0 0.2rem 0;
}
.page-sub { color: var(--muted); margin-bottom: 1.2rem; }

[class*="st-key-card"] {
    background: var(--sheet);
    border: 1px solid rgba(16, 27, 51, 0.35);
    border-radius: 2px;
    padding: 18px 24px 12px 24px;
    margin-bottom: 14px;
}
.card-title {
    font-weight: 800;
    font-stretch: 110%;
    font-size: 1.1rem;
    color: var(--ink);
    padding-bottom: 6px;
    margin-bottom: 4px;
    border-bottom: 3px double var(--ink);
}
.card-sub { color: var(--muted); font-size: 0.88rem; margin: 8px 0 14px 0; }

[data-testid="stWidgetLabel"] p { font-weight: 600; color: var(--ink); font-size: 0.9rem; }

[data-testid="stNumberInputContainer"],
[data-testid="stTextInputRootElement"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div:first-child,
[data-testid="stSelectbox"] .react-aria-ComboBox > div[role="group"] {
    background: #FFFFFF !important;
    border: 1px solid rgba(16, 27, 51, 0.6) !important;
    border-radius: 2px !important;
}

[data-testid="stMetric"] {
    background: transparent;
    border: none;
    border-bottom: 1px dotted rgba(16, 27, 51, 0.55);
    border-radius: 0;
    padding: 6px 0 8px 0;
}
[data-testid="stMetricLabel"] p { color: var(--muted); font-size: 0.85rem; font-weight: 500; }
[data-testid="stMetricValue"] { font-weight: 800; font-size: 1.55rem; font-variant-numeric: tabular-nums; color: var(--ink); }
[data-testid="stMetricValue"] * { overflow: visible !important; text-overflow: clip !important; }

button[data-testid="stBaseButton-primary"],
button[kind="primary"] {
    background: var(--ink) !important;
    color: var(--sheet) !important;
    border: 1px solid var(--ink) !important;
    border-radius: 2px !important;
    font-weight: 700 !important;
    padding: 0.65rem 1.4rem !important;
}
button[data-testid="stBaseButton-primary"]:hover,
button[kind="primary"]:hover { opacity: 0.88; }
button[data-testid="stBaseButton-secondary"],
button[kind="secondary"] {
    background: transparent !important;
    border: 1px solid var(--ink) !important;
    color: var(--ink) !important;
    border-radius: 2px !important;
    font-weight: 600 !important;
}

.verdict {
    margin-top: 10px;
    background: var(--sheet);
    border: 1px solid rgba(16, 27, 51, 0.35);
    border-radius: 2px;
    padding: 20px 24px 22px 24px;
}
.verdict .v-head {
    font-weight: 800;
    font-stretch: 110%;
    padding-bottom: 6px;
    margin-bottom: 22px;
    border-bottom: 3px double var(--ink);
    color: var(--ink);
}
.verdict .v-stamp { margin: 4px 0 18px 6px; }
.verdict .v-text { color: var(--muted); font-size: 0.92rem; line-height: 1.5; margin-bottom: 12px; }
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

    kiri, kanan = st.columns([1.1, 1], gap="large")

    with kiri:
        st.markdown(
            "<div class='hero-title'>Cek dulu, baru ajukan pinjaman.</div>"
            "<div class='hero-text'>Isi data pemohon dan rincian pinjaman. "
            "Model memberi putusan diterima atau ditolak, lengkap dengan "
            "persentase peluang dan simulasi angsuran bulanan.</div>",
            unsafe_allow_html=True
        )

        st.button(
            "Isi lembar penilaian",
            type="primary",
            on_click=pindah_halaman,
            args=("prediksi",)
        )

    with kanan:
        st.markdown(
            "<div class='slip'>"
            "<div class='slip-head'><span>Lembar penilaian kredit</span>"
            "<span class='tag'>Contoh</span></div>"
            "<div class='lr'><span>Pendapatan tahunan</span><i></i><b>$50,000.00</b></div>"
            "<div class='lr'><span>Skor kredit</span><i></i><b>643</b></div>"
            "<div class='lr'><span>Jumlah pinjaman</span><i></i><b>$10,000.00</b></div>"
            "<div class='lr'><span>Suku bunga</span><i></i><b>15,0%</b></div>"
            "<div class='lr'><span>Tunggakan 2 tahun terakhir</span><i></i><b>0</b></div>"
            "<div class='lr total'><span>Peluang diterima</span><i></i><b>78,4%</b></div>"
            "<div class='stamp-pos'><span class='stamp'>Diterima</span></div>"
            "</div>",
            unsafe_allow_html=True
        )

    st.markdown(
        "<div class='sec'>Langkahnya</div>"
        "<div class='lg-row'><b class='no'>1</b>"
        "<span class='lg-t'>Isi lembar data</span>"
        "<span class='lg-d'>Profil pemohon, riwayat kredit, lalu jumlah, bunga, dan tujuan pinjaman.</span></div>"
        "<div class='lg-row'><b class='no'>2</b>"
        "<span class='lg-t'>Periksa angsuran</span>"
        "<span class='lg-d'>Total bunga dan angsuran bulanan dihitung otomatis dengan bunga flat.</span></div>"
        "<div class='lg-row'><b class='no'>3</b>"
        "<span class='lg-t'>Baca putusannya</span>"
        "<span class='lg-d'>Hasil dicap diterima atau ditolak, disertai persentase dan diagram.</span></div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='sec'>Yang diperiksa model</div>"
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
        "<div class='note'>Putusan adalah estimasi berdasarkan pola data yang dipakai "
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
        "<div class='page-title'>Lembar penilaian kredit</div>"
        "<div class='page-sub'>Isi semua kolom, lalu minta putusan di bagian bawah.</div>",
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
        "Minta putusan",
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

            kiri, kanan = st.columns([1, 1.1], gap="large")

            with kiri:

                baris_prob = ""

                if prob_diterima is not None:
                    baris_prob = (
                        "<div class='lr'><span>Peluang diterima</span><i></i><b>"
                        + persen(prob_diterima) + "</b></div>"
                        "<div class='lr'><span>Peluang ditolak</span><i></i><b>"
                        + persen(prob_ditolak) + "</b></div>"
                    )

                st.markdown(
                    "<div class='verdict'>"
                    "<div class='v-head'>Putusan</div>"
                    "<div class='v-stamp'><span class='stamp slam"
                    + ("" if diterima else " bad")
                    + "'>"
                    + ("Diterima" if diterima else "Ditolak")
                    + "</span></div>"
                    "<div class='v-text'>"
                    + (
                        "Berdasarkan data yang dimasukkan, model memperkirakan pengajuan ini disetujui."
                        if diterima else
                        "Berdasarkan data yang dimasukkan, model memperkirakan pengajuan ini tidak disetujui."
                    )
                    + "</div>"
                    + baris_prob
                    + "</div>",
                    unsafe_allow_html=True
                )

            with kanan:

                if prob_diterima is not None:

                    chart_data = pd.DataFrame({
                        "Status Pinjaman": [
                            "Pinjaman Ditolak",
                            "Pinjaman Diterima"
                        ],
                        "Persentase": [
                            prob_ditolak,
                            prob_diterima
                        ]
                    })

                    donut_chart = {
                        "mark": {
                            "type": "arc",
                            "innerRadius": 75,
                            "outerRadius": 120
                        },
                        "encoding": {
                            "theta": {
                                "field": "Persentase",
                                "type": "quantitative"
                            },
                            "color": {
                                "field": "Status Pinjaman",
                                "type": "nominal",
                                "scale": {
                                    "domain": [
                                        "Pinjaman Ditolak",
                                        "Pinjaman Diterima"
                                    ],
                                    "range": [
                                        "#B8321F",
                                        "#1F6F4A"
                                    ]
                                },
                                "legend": {
                                    "title": None,
                                    "orient": "bottom"
                                }
                            },
                            "tooltip": [
                                {
                                    "field": "Status Pinjaman",
                                    "type": "nominal"
                                },
                                {
                                    "field": "Persentase",
                                    "type": "quantitative",
                                    "format": ".2f"
                                }
                            ]
                        },
                        "view": {
                            "stroke": None
                        }
                    }

                    st.vega_lite_chart(
                        chart_data,
                        donut_chart,
                        width="stretch"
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
