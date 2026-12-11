import streamlit as st
import pandas as pd
import joblib


# ==================================================
# 1. KONFIGURASI HALAMAN
# ==================================================

st.set_page_config(
    page_title="Prediksi Status Pinjaman",
    page_icon="🏦",
    layout="centered"
)

if "halaman" not in st.session_state:
    st.session_state.halaman = "beranda"


def pindah_halaman(nama):
    st.session_state.halaman = nama


# ==================================================
# 2. LOAD MODEL MACHINE LEARNING
# ==================================================

@st.cache_resource
def load_model():
    return joblib.load("model_status_pinjaman.pkl")


# ==================================================
# 3. FORMAT DOLLAR AMERIKA (USD)
# ==================================================

def format_usd(nilai):
    return "$" + f"{nilai:,.2f}"



# ==================================================
# 4. HALAMAN BERANDA
# ==================================================

def halaman_beranda():

    st.markdown(
        "<h1 style='text-align:center;'>🏦 Prediksi Status Pinjaman</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center; font-size:1.15rem;'>"
        "Perkirakan peluang pengajuan pinjaman Anda diterima atau "
        "ditolak menggunakan model machine learning."
        "</p>",
        unsafe_allow_html=True
    )

    st.button(
        "Mulai Prediksi  ➜",
        type="primary",
        use_container_width=True,
        on_click=pindah_halaman,
        args=("prediksi",)
    )

    st.divider()

    st.header("Tentang Aplikasi")

    st.write(
        "Aplikasi ini memprediksi status pinjaman berdasarkan data "
        "pemohon, seperti pendapatan, skor kredit, riwayat kredit, "
        "dan informasi pinjaman yang diajukan. Model dilatih dari "
        "data historis pinjaman, sehingga hasilnya berupa estimasi "
        "berdasarkan pola data tersebut."
    )

    st.header("Cara Menggunakan")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.subheader("1️⃣ Isi Data")
        st.write("Masukkan data pemohon dan informasi pinjaman.")

    with c2:
        st.subheader("2️⃣ Simulasi")
        st.write("Lihat simulasi angsuran bunga flat per bulan.")

    with c3:
        st.subheader("3️⃣ Prediksi")
        st.write("Klik tombol prediksi untuk melihat hasil dan probabilitasnya.")

    st.header("Fitur Utama")

    f1, f2 = st.columns(2)

    with f1:
        st.info("**Prediksi Status**\n\nDiterima atau ditolak berdasarkan data pemohon.")
        st.info("**Simulasi Angsuran**\n\nTotal bunga, total pembayaran, dan angsuran bulanan.")

    with f2:
        st.info("**Probabilitas**\n\nPersentase peluang diterima dan ditolak.")
        st.info("**Visualisasi**\n\nDiagram donat untuk membaca hasil dengan cepat.")

    st.divider()

    st.caption("Aplikasi Prediksi Status Pinjaman (USD)")



# ==================================================
# 5. HALAMAN PREDIKSI
# ==================================================

def halaman_prediksi():

    st.button(
        "⬅ Kembali ke Beranda",
        on_click=pindah_halaman,
        args=("beranda",)
    )

    st.title("🏦 PREDIKSI STATUS PINJAMAN")

    st.write(
        "Isi data pemohon dan informasi pinjaman di bawah ini, "
        "lalu klik tombol prediksi."
    )

    try:
        model = load_model()

    except Exception as e:
        st.error(f"Gagal memuat model: {e}")
        st.stop()

    # ==================================================
    # 4. DATA PEMOHON
    # ==================================================

    st.header("Data Pemohon")

    col1, col2 = st.columns(2)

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


    # ==================================================
    # 5. INFORMASI PINJAMAN
    # ==================================================

    st.header("Informasi Pinjaman")

    col3, col4 = st.columns(2)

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


    # ==================================================
    # 6. SIMULASI BUNGA FLAT
    # ==================================================

    st.header("Simulasi Angsuran")

    tenor_pinjaman = st.number_input(
        "Tenor Pinjaman (Bulan)",
        min_value=1,
        value=12,
        step=1
    )

    # Perhitungan bunga flat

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


    # Menampilkan simulasi angsuran

    col5, col6 = st.columns(2)

    with col5:

        st.metric(
            "Total Bunga",
            format_usd(bunga_total)
        )

        st.metric(
            "Total Pembayaran",
            format_usd(total_pembayaran)
        )


    with col6:

        st.metric(
            "Angsuran Pokok/Bulan",
            format_usd(angsuran_pokok)
        )

        st.metric(
            "Angsuran Bulanan",
            format_usd(angsuran_bulanan)
        )


    # ==================================================
    # 7. PERHITUNGAN RASIO
    # ==================================================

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


    # ==================================================
    # 8. INDIKATOR RIWAYAT BERMASALAH
    # ==================================================

    indikator_riwayat_bermasalah = int(
        gagal_bayar_tercatat > 0
        or tunggakan_2thn_terakhir > 0
        or catatan_negatif > 0
    )


    # ==================================================
    # 9. DATA UNTUK PREDIKSI
    # ==================================================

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


    # ==================================================
    # 10. TOMBOL PREDIKSI
    # ==================================================

    st.divider()

    if st.button(
        "Prediksi Status Pinjaman",
        use_container_width=True
    ):

        try:

            # Melakukan prediksi
            hasil = model.predict(data)[0]

            # Pemetaan kelas prediksi
            label_kelas = {
                0: "Pinjaman Ditolak",
                1: "Pinjaman Diterima"
            }

            hasil_label = label_kelas.get(
                int(hasil),
                "Status Tidak Diketahui"
            )

            # Menampilkan hasil prediksi
            st.header("Hasil Prediksi")

            if int(hasil) == 1:
                st.success(hasil_label)

            elif int(hasil) == 0:
                st.error(hasil_label)

            else:
                st.warning(hasil_label)


            # ==================================================
            # 11. PROBABILITAS PREDIKSI
            # ==================================================

            if hasattr(model, "predict_proba"):

                probabilitas = model.predict_proba(data)[0]

                # Mengambil probabilitas berdasarkan kelas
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


                # ==================================================
                # 12. KARTU PROBABILITAS
                # ==================================================

                st.subheader("Probabilitas Prediksi")

                card1, card2 = st.columns(2)

                with card1:

                    st.metric(
                        label="Pinjaman Ditolak",
                        value=f"{prob_ditolak:.2f}%"
                    )

                with card2:

                    st.metric(
                        label="Pinjaman Diterima",
                        value=f"{prob_diterima:.2f}%"
                    )


                # ==================================================
                # 13. DIAGRAM DONAT
                # ==================================================

                st.subheader("Visualisasi Probabilitas")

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
                                "title": "Status Pinjaman",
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
                    use_container_width=True
                )


            # ==================================================
            # 14. KETERANGAN HASIL PREDIKSI
            # ==================================================

            st.caption(
                "Hasil prediksi merupakan estimasi berdasarkan "
                "pola data yang digunakan untuk melatih model."
            )


        except Exception as e:

            st.error(
                f"Terjadi kesalahan saat melakukan prediksi: {e}"
            )


    # ==================================================
    # 15. INFORMASI APLIKASI
    # ==================================================

    st.divider()

    st.caption(
        "Aplikasi Prediksi Status Pinjaman (USD)"
    )


# ==================================================
# 6. NAVIGASI HALAMAN
# ==================================================

if st.session_state.halaman == "beranda":
    halaman_beranda()
else:
    halaman_prediksi()
