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
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@500;600&display=swap');

:root {
    --bg: #0E1621;
    --surface: #152030;
    --surface-2: #1B2A3D;
    --line: #25364A;
    --text: #E8EEF5;
    --muted: #93A6BA;
    --gold: #C9A24B;
    --ok: #3E8E6A;
    --bad: #C0675A;
}

html, body, .stApp, .stApp * {
    font-family: 'IBM Plex Sans', sans-serif;
}
.stApp { background: var(--bg); }

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

.block-container {
    max-width: 1080px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 4rem !important;
}

h1, h2, h3, .serif {
    font-family: 'IBM Plex Serif', serif !important;
    letter-spacing: -0.01em;
}

/* ---------- Bar atas ---------- */
.topbar {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px 0 18px 0;
    border-bottom: 1px solid var(--line);
    margin-bottom: 8px;
}
.topbar .brand-mark {
    width: 32px; height: 32px;
    border-radius: 8px;
    background: var(--gold);
    color: #0E1621;
    display: flex; align-items: center; justify-content: center;
    font-weight: 600; font-size: 15px;
}
.topbar .brand-name { font-weight: 600; font-size: 1.05rem; color: var(--text); }
.topbar .brand-sub { color: var(--muted); font-size: 0.85rem; margin-left: 6px; }

/* ---------- Hero ---------- */
.hero-title {
    font-family: 'IBM Plex Serif', serif !important;
    font-size: 2.9rem;
    line-height: 1.12;
    font-weight: 600;
    color: var(--text);
    margin: 2.2rem 0 1rem 0;
}
.hero-text {
    color: var(--muted);
    font-size: 1.1rem;
    line-height: 1.65;
    max-width: 34rem;
    margin-bottom: 1.6rem;
}

.preview {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 22px 24px;
    margin-top: 2.2rem;
}
.preview .p-head {
    display: flex; justify-content: space-between; align-items: center;
    color: var(--muted); font-size: 0.85rem; margin-bottom: 14px;
}
.preview .p-tag {
    border: 1px solid var(--line); border-radius: 999px;
    padding: 2px 10px; font-size: 0.78rem; color: var(--muted);
}
.preview .p-status {
    font-family: 'IBM Plex Serif', serif;
    font-size: 1.5rem; font-weight: 600; color: var(--text);
    margin-bottom: 4px;
}
.preview .p-note { color: var(--muted); font-size: 0.9rem; margin-bottom: 18px; }
.bar-row { margin-bottom: 12px; }
.bar-label {
    display: flex; justify-content: space-between;
    font-size: 0.88rem; color: var(--text); margin-bottom: 5px;
}
.bar-track { height: 8px; background: var(--surface-2); border-radius: 999px; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 999px; }

/* ---------- Bagian umum ---------- */
.section-title {
    font-family: 'IBM Plex Serif', serif;
    font-size: 1.55rem; font-weight: 600;
    color: var(--text);
    margin: 3.2rem 0 0.4rem 0;
}
.section-sub { color: var(--muted); margin-bottom: 1.4rem; max-width: 40rem; line-height: 1.6; }

.step {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 20px 22px;
    height: 100%;
}
.step .num {
    width: 30px; height: 30px; border-radius: 50%;
    border: 1px solid var(--gold); color: var(--gold);
    display: flex; align-items: center; justify-content: center;
    font-weight: 600; font-size: 0.9rem; margin-bottom: 12px;
}
.step .st-title { font-weight: 600; color: var(--text); margin-bottom: 4px; }
.step .st-text { color: var(--muted); font-size: 0.93rem; line-height: 1.55; }

.factors {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0;
    border: 1px solid var(--line);
    border-radius: 12px;
    overflow: hidden;
    background: var(--surface);
}
.factor { padding: 20px 22px; border-right: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.factor:nth-child(3n) { border-right: none; }
.factor:nth-last-child(-n+3) { border-bottom: none; }
.factor .f-title { font-weight: 600; color: var(--text); margin-bottom: 4px; }
.factor .f-text { color: var(--muted); font-size: 0.9rem; line-height: 1.55; }

.note {
    margin-top: 3rem;
    padding-top: 1.2rem;
    border-top: 1px solid var(--line);
    color: var(--muted);
    font-size: 0.85rem;
    line-height: 1.6;
}

@media (max-width: 800px) {
    .hero-title { font-size: 2.1rem; }
    .factors { grid-template-columns: 1fr; }
    .factor { border-right: none !important; border-bottom: 1px solid var(--line) !important; }
    .factor:last-child { border-bottom: none !important; }
}

/* ---------- Halaman prediksi ---------- */
.page-title {
    font-family: 'IBM Plex Serif', serif;
    font-size: 2rem; font-weight: 600; color: var(--text);
    margin: 1.6rem 0 0.3rem 0;
}
.page-sub { color: var(--muted); margin-bottom: 1.4rem; }

[class*="st-key-card"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 22px 24px 14px 24px;
    margin-bottom: 14px;
}
.card-title {
    font-family: 'IBM Plex Serif', serif;
    font-size: 1.15rem; font-weight: 600; color: var(--text);
    margin-bottom: 2px;
}
.card-sub { color: var(--muted); font-size: 0.88rem; margin-bottom: 14px; }

[data-testid="stMetric"] {
    background: var(--surface-2);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 12px 16px;
}
[data-testid="stMetricLabel"] p { color: var(--muted); font-size: 0.85rem; }

button[data-testid="stBaseButton-primary"],
button[kind="primary"] {
    background: var(--gold) !important;
    color: #0E1621 !important;
    border: none !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
    padding: 0.6rem 1.2rem !important;
}
button[data-testid="stBaseButton-primary"]:hover,
button[kind="primary"]:hover { filter: brightness(1.08); }
button[data-testid="stBaseButton-secondary"],
button[kind="secondary"] {
    background: transparent !important;
    border: 1px solid var(--line) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}
button[data-testid="stBaseButton-secondary"]:hover,
button[kind="secondary"]:hover { border-color: var(--gold) !important; color: var(--gold) !important; }

.verdict {
    border: 1px solid var(--line);
    border-left: 5px solid var(--ok);
    background: var(--surface);
    border-radius: 12px;
    padding: 20px 24px;
    margin: 6px 0 16px 0;
}
.verdict.bad { border-left-color: var(--bad); }
.verdict .v-label { color: var(--muted); font-size: 0.85rem; margin-bottom: 4px; }
.verdict .v-title { font-family: 'IBM Plex Serif', serif; font-size: 1.7rem; font-weight: 600; color: var(--text); }
.verdict .v-text { color: var(--muted); font-size: 0.92rem; margin-top: 4px; }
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
        "<div class='brand-mark'>P</div>"
        "<span class='brand-name'>Prediksi Pinjaman</span>"
        "<span class='brand-sub'>Penilaian awal status pengajuan</span>"
        "</div>",
        unsafe_allow_html=True
    )


# ==================================================
# 6. HALAMAN BERANDA
# ==================================================

def halaman_beranda():

    bar_atas()

    kiri, kanan = st.columns([1.15, 1], gap="large")

    with kiri:
        st.markdown(
            "<div class='hero-title'>Ketahui peluang pinjaman diterima sebelum mengajukan</div>"
            "<div class='hero-text'>Masukkan data pemohon dan rincian pinjaman. "
            "Model machine learning menghitung perkiraan status pengajuan "
            "beserta probabilitasnya, dilengkapi simulasi angsuran bulanan.</div>",
            unsafe_allow_html=True
        )

        st.button(
            "Mulai prediksi",
            type="primary",
            on_click=pindah_halaman,
            args=("prediksi",)
        )

    with kanan:
        st.markdown(
            "<div class='preview'>"
            "<div class='p-head'><span>Hasil prediksi</span>"
            "<span class='p-tag'>Contoh tampilan</span></div>"
            "<div class='p-status'>Pinjaman diterima</div>"
            "<div class='p-note'>Peluang diterima lebih tinggi daripada ditolak.</div>"
            "<div class='bar-row'>"
            "<div class='bar-label'><span>Diterima</span><span>78,4%</span></div>"
            "<div class='bar-track'><div class='bar-fill' style='width:78.4%; background:#3E8E6A;'></div></div>"
            "</div>"
            "<div class='bar-row'>"
            "<div class='bar-label'><span>Ditolak</span><span>21,6%</span></div>"
            "<div class='bar-track'><div class='bar-fill' style='width:21.6%; background:#C0675A;'></div></div>"
            "</div>"
            "</div>",
            unsafe_allow_html=True
        )

    # ---------- Cara kerja ----------
    st.markdown(
        "<div class='section-title'>Cara kerja</div>"
        "<div class='section-sub'>Tiga langkah, tanpa perlu membuat akun.</div>",
        unsafe_allow_html=True
    )

    s1, s2, s3 = st.columns(3, gap="medium")

    with s1:
        st.markdown(
            "<div class='step'><div class='num'>1</div>"
            "<div class='st-title'>Isi data</div>"
            "<div class='st-text'>Data pemohon seperti pendapatan, skor kredit, dan riwayat "
            "kredit, lalu jumlah, bunga, dan tujuan pinjaman.</div></div>",
            unsafe_allow_html=True
        )

    with s2:
        st.markdown(
            "<div class='step'><div class='num'>2</div>"
            "<div class='st-title'>Cek simulasi angsuran</div>"
            "<div class='st-text'>Total bunga, total pembayaran, dan angsuran per bulan "
            "dihitung otomatis dengan bunga flat.</div></div>",
            unsafe_allow_html=True
        )

    with s3:
        st.markdown(
            "<div class='step'><div class='num'>3</div>"
            "<div class='st-title'>Lihat hasil prediksi</div>"
            "<div class='st-text'>Status diterima atau ditolak, ditampilkan bersama "
            "persentase probabilitas dan diagram.</div></div>",
            unsafe_allow_html=True
        )

    # ---------- Data yang dinilai ----------
    st.markdown(
        "<div class='section-title'>Data yang dinilai model</div>"
        "<div class='section-sub'>Prediksi didasarkan pada gabungan profil pemohon, "
        "riwayat kredit, dan rincian pinjaman yang diajukan.</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='factors'>"
        "<div class='factor'><div class='f-title'>Pendapatan dan pekerjaan</div>"
        "<div class='f-text'>Usia, status pekerjaan, lama bekerja, dan pendapatan tahunan.</div></div>"
        "<div class='factor'><div class='f-title'>Skor dan riwayat kredit</div>"
        "<div class='f-text'>Skor kredit dan lama riwayat kredit pemohon.</div></div>"
        "<div class='factor'><div class='f-title'>Tabungan dan hutang</div>"
        "<div class='f-text'>Aset tabungan dan hutang yang sedang berjalan.</div></div>"
        "<div class='factor'><div class='f-title'>Catatan pembayaran</div>"
        "<div class='f-text'>Gagal bayar, tunggakan 2 tahun terakhir, dan catatan negatif.</div></div>"
        "<div class='factor'><div class='f-title'>Rincian pinjaman</div>"
        "<div class='f-text'>Tipe produk, tujuan, jumlah pinjaman, dan suku bunga.</div></div>"
        "<div class='factor'><div class='f-title'>Rasio beban</div>"
        "<div class='f-text'>Perbandingan hutang dan pinjaman terhadap pendapatan.</div></div>"
        "</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='note'>Hasil prediksi adalah estimasi berdasarkan pola data yang "
        "digunakan untuk melatih model. Hasil ini bukan keputusan resmi dari pemberi "
        "pinjaman. Seluruh nilai dalam USD.</div>",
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
        "<div class='page-title'>Prediksi status pinjaman</div>"
        "<div class='page-sub'>Lengkapi data di bawah ini, lalu jalankan prediksi.</div>",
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
        "Prediksi status pinjaman",
        type="primary",
        width="stretch"
    ):

        try:

            hasil = model.predict(data)[0]

            diterima = int(hasil) == 1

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
                + "</div></div>",
                unsafe_allow_html=True
            )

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

                kiri, kanan = st.columns([1, 1.2], gap="large")

                with kiri:

                    st.metric(
                        label="Probabilitas diterima",
                        value=f"{prob_diterima:.2f}%"
                    )

                    st.metric(
                        label="Probabilitas ditolak",
                        value=f"{prob_ditolak:.2f}%"
                    )

                with kanan:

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
                                        "#C0675A",
                                        "#3E8E6A"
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
