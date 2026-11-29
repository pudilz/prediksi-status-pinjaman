import streamlit as st
import pandas as pd
import joblib


# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="Prediksi Status Pinjaman",
    page_icon="🏦",
    layout="centered"
)

st.title("🏦 PREDIKSI STATUS PINJAMAN")

st.write(
    "Aplikasi ini digunakan untuk memprediksi "
    "status pinjaman berdasarkan data pemohon."
)


# ==========================================
# 2. KONFIGURASI KURS
# ==========================================

# Kurs contoh, sesuaikan dengan kurs yang digunakan
# pada tanggal pengujian aplikasi.
KURS_USD_IDR = 18375


# ==========================================
# 3. LOAD MODEL
# ==========================================
@st.cache_resource
def load_model():
    return joblib.load("model_status_pinjaman.pkl")


try:
    model = load_model()

except Exception as e:
    st.error(f"Gagal memuat model: {e}")
    st.stop()


# ==========================================
# 4. FORMAT RUPIAH
# ==========================================
def format_rupiah(nilai):
    return "Rp" + f"{nilai:,.0f}".replace(",", ".")


# ==========================================
# 5. DATA PEMOHON
# ==========================================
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

    # Pendapatan dalam Rupiah
    pendapatan_tahunan = st.number_input(
        "Pendapatan Tahunan (Rp)",
        min_value=15000 * KURS_USD_IDR,
        max_value=250000 * KURS_USD_IDR,
        value=50000 * KURS_USD_IDR,
        step=1000000,
        format="%d"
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

    # Aset tabungan dalam Rupiah
    aset_tabungan = st.number_input(
        "Aset Tabungan (Rp)",
        min_value=0,
        max_value=300000 * KURS_USD_IDR,
        value=10000 * KURS_USD_IDR,
        step=1000000,
        format="%d"
    )

    # Hutang dalam Rupiah
    hutang_saat_ini = st.number_input(
        "Hutang Saat Ini (Rp)",
        min_value=60 * KURS_USD_IDR,
        max_value=163344 * KURS_USD_IDR,
        value=5000 * KURS_USD_IDR,
        step=500000,
        format="%d"
    )

    gagal_bayar_tercatat = st.selectbox(
        "Pernah Gagal Bayar?",
        [0, 1],
        format_func=lambda x:
            "Tidak" if x == 0 else "Ya"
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


# ==========================================
# 6. INFORMASI PINJAMAN
# ==========================================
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

    # Jumlah pinjaman dalam Rupiah
    jumlah_pinjaman = st.number_input(
        "Jumlah Pinjaman (Rp)",
        min_value=500 * KURS_USD_IDR,
        max_value=100000 * KURS_USD_IDR,
        value=10000 * KURS_USD_IDR,
        step=500000,
        format="%d"
    )

    suku_bunga = st.number_input(
        "Suku Bunga (%)",
        min_value=6.0,
        max_value=23.0,
        value=15.0,
        step=0.5
    )


# ==========================================
# 7. SIMULASI ANGSURAN
# ==========================================
st.header("Simulasi Angsuran")

tenor_pinjaman = st.number_input(
    "Tenor Pinjaman (Bulan)",
    min_value=1,
    value=12,
    step=1
)


# Perhitungan bunga flat dalam Rupiah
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
        format_rupiah(bunga_total)
    )

    st.metric(
        "Total Pembayaran",
        format_rupiah(total_pembayaran)
    )


with col6:

    st.metric(
        "Angsuran Pokok/Bulan",
        format_rupiah(angsuran_pokok)
    )

    st.metric(
        "Angsuran Bulanan",
        format_rupiah(angsuran_bulanan)
    )


# ==========================================
# 8. KONVERSI IDR KE USD
# ==========================================

pendapatan_usd = (
    pendapatan_tahunan / KURS_USD_IDR
)

aset_tabungan_usd = (
    aset_tabungan / KURS_USD_IDR
)

hutang_saat_ini_usd = (
    hutang_saat_ini / KURS_USD_IDR
)

jumlah_pinjaman_usd = (
    jumlah_pinjaman / KURS_USD_IDR
)


# ==========================================
# 9. PERHITUNGAN RASIO
# ==========================================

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


# ==========================================
# 10. INDIKATOR RIWAYAT BERMASALAH
# ==========================================

indikator_riwayat_bermasalah = int(
    gagal_bayar_tercatat > 0
    or tunggakan_2thn_terakhir > 0
    or catatan_negatif > 0
)


# ==========================================
# 11. DATA UNTUK PREDIKSI
# ==========================================

data = pd.DataFrame([{

    "usia": usia,
    "status_pekerjaan": status_pekerjaan,
    "lama_bekerja_tahun": lama_bekerja_tahun,

    # Menggunakan USD untuk model
    "pendapatan_tahunan": pendapatan_usd,

    "skor_kredit": skor_kredit,
    "lama_riwayat_kredit_tahun": lama_riwayat_kredit_tahun,

    "aset_tabungan": aset_tabungan_usd,
    "hutang_saat_ini": hutang_saat_ini_usd,

    "gagal_bayar_tercatat": gagal_bayar_tercatat,
    "tunggakan_2thn_terakhir": tunggakan_2thn_terakhir,
    "catatan_negatif": catatan_negatif,

    "tipe_produk": tipe_produk,
    "tujuan_pinjaman": tujuan_pinjaman,

    # Menggunakan USD untuk model
    "jumlah_pinjaman": jumlah_pinjaman_usd,

    "suku_bunga": suku_bunga,

    "rasio_hutang_terhadap_pendapatan":
        rasio_hutang_terhadap_pendapatan,

    "rasio_pinjaman_terhadap_pendapatan":
        rasio_pinjaman_terhadap_pendapatan,

    "rasio_pembayaran_terhadap_pendapatan":
        rasio_pembayaran_terhadap_pendapatan,

    "indikator_riwayat_bermasalah":
        indikator_riwayat_bermasalah

}])


# ==========================================
# 12. TOMBOL PREDIKSI
# ==========================================

st.divider()

if st.button(
    "Prediksi Status Pinjaman",
    use_container_width=True
):

    try:

        hasil = model.predict(data)[0]

        label_kelas = {
            0: "Pinjaman Ditolak",
            1: "Pinjaman Diterima"
        }

        hasil_label = label_kelas.get(
            int(hasil),
            "Status Tidak Diketahui"
        )

        st.header("Hasil Prediksi")

        if int(hasil) == 1:

            st.success(hasil_label)

        elif int(hasil) == 0:

            st.error(hasil_label)

        else:

            st.warning(hasil_label)


        # ==================================
        # 13. PROBABILITAS PREDIKSI
        # ==================================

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


            # ==================================
            # 14. KARTU PROBABILITAS
            # ==================================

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


            # ==================================
            # 15. DIAGRAM DONAT
            # ==================================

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
                                "#FF0000",
                                "#008000"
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


        # ==================================
        # 16. KETERANGAN
        # ==================================

        st.caption(
            "Hasil prediksi merupakan estimasi berdasarkan "
            "pola data yang digunakan untuk melatih model."
        )

    except Exception as e:

        st.error(
            f"Terjadi kesalahan saat melakukan prediksi: {e}"
        )


# ==========================================
# 17. INFORMASI APLIKASI
# ==========================================

st.divider()

st.caption(
    "Aplikasi Prediksi Status Pinjaman"
)    "#2A9D8F"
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


        # ==================================
        # 14. KETERANGAN
        # ==================================
        st.caption(
            "Hasil prediksi merupakan estimasi berdasarkan pola data yang digunakan untuk melatih model."
        )


    except Exception as e:

        st.error(
            f"Terjadi kesalahan saat melakukan prediksi: {e}"
        )


# ==========================================
# 15. INFORMASI APLIKASI
# ==========================================
st.divider()

st.caption(
    "Aplikasi Prediksi Status Pinjaman"
  )
