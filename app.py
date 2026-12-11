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
# 2. LOAD MODEL MACHINE LEARNING
# ==================================================

@st.cache_resource
def load_model():
    return joblib.load("model_status_pinjaman.pkl")


# ==================================================
# 3. FUNGSI BANTU
# ==================================================

def format_usd(nilai):
    return "$" + f"{nilai:,.2f}"


def format_persen(nilai):
    return f"{nilai:.2f}%".replace(".", ",")


def bar_atas():
    kiri, kanan = st.columns([3, 1])

    with kiri:
        st.markdown("### 🏦 Prediksi Status Pinjaman")

    with kanan:
        st.caption("Seluruh nilai dalam USD")

    st.divider()


# ==================================================
# 4. HALAMAN BERANDA
# ==================================================

def halaman_beranda():
    bar_atas()

    st.write("")
    st.write("")

    st.title("Prediksi Status Pinjaman")

    st.subheader(
        "Perkirakan hasil pengajuan pinjaman sebelum Anda mengajukannya."
    )

    st.write(
        "Masukkan data pemohon dan rincian pinjaman. Model akan memperkirakan "
        "apakah pengajuan diterima atau ditolak, dilengkapi peluang prediksi "
        "serta simulasi angsuran bulanan."
    )

    st.write("")

    if st.button(
        "Mulai Prediksi",
        type="primary",
        use_container_width=True
    ):
        pindah_halaman("prediksi")
        st.rerun()

    st.write("")
    st.divider()

    st.subheader("Cara Kerja Sistem")

    langkah = st.columns(3)

    with langkah[0]:
        st.markdown("#### 1. Isi Data")
        st.write(
            "Lengkapi profil pemohon, riwayat kredit, dan informasi pinjaman."
        )

    with langkah[1]:
        st.markdown("#### 2. Periksa Angsuran")
        st.write(
            "Sistem menghitung total bunga dan estimasi angsuran bulanan "
            "menggunakan metode bunga flat."
        )

    with langkah[2]:
        st.markdown("#### 3. Lihat Hasil")
        st.write(
            "Model menampilkan prediksi pinjaman diterima atau ditolak "
            "beserta persentase peluangnya."
        )

    st.divider()

    st.subheader("Data yang Dinilai Model")

    data_model = st.columns(2)

    with data_model[0]:
        st.markdown("**Pendapatan dan pekerjaan**")
        st.caption(
            "Usia, status pekerjaan, lama bekerja, dan pendapatan tahunan."
        )

        st.markdown("**Skor dan riwayat kredit**")
        st.caption("Skor kredit dan lama riwayat kredit.")

        st.markdown("**Tabungan dan hutang**")
        st.caption("Aset tabungan dan hutang yang sedang berjalan.")

    with data_model[1]:
        st.markdown("**Catatan pembayaran**")
        st.caption(
            "Gagal bayar, tunggakan dua tahun terakhir, dan catatan negatif."
        )

        st.markdown("**Rincian pinjaman**")
        st.caption(
            "Tipe produk, tujuan, jumlah pinjaman, dan suku bunga."
        )

        st.markdown("**Rasio beban**")
        st.caption(
            "Perbandingan hutang dan pinjaman terhadap pendapatan."
        )

    st.info(
        "Hasil prediksi merupakan estimasi berdasarkan pola data yang "
        "digunakan untuk melatih model, bukan keputusan resmi pemberi pinjaman."
    )


# ==================================================
# 5. HALAMAN PREDIKSI
# ==================================================

def halaman_prediksi():
    bar_atas()

    if st.button("← Kembali ke Beranda"):
        pindah_halaman("beranda")
        st.rerun()

    st.title("Data Pengajuan")
    st.write("Lengkapi data berikut, kemudian jalankan prediksi.")

    try:
        model = load_model()

    except Exception as e:
        st.error(f"Gagal memuat model: {e}")
        st.stop()

    # --------------------------------------------------
    # DATA PEMOHON
    # --------------------------------------------------

    st.subheader("1. Data Pemohon")

    st.caption(
        "Profil, penghasilan, dan kondisi keuangan pemohon."
    )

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
            ["Bekerja", "Mahasiswa", "Wiraswasta"]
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

    st.divider()

    # --------------------------------------------------
    # INFORMASI PINJAMAN
    # --------------------------------------------------

    st.subheader("2. Informasi Pinjaman")

    st.caption("Masukkan rincian pinjaman yang diajukan.")

    col3, col4 = st.columns(2)

    with col3:
        tipe_produk = st.selectbox(
            "Tipe Produk",
            ["Kartu Kredit", "Kredit Berjalan", "Pinjaman Pribadi"]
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

    st.divider()

    # --------------------------------------------------
    # SIMULASI ANGSURAN (BUNGA FLAT)
    # --------------------------------------------------

    st.subheader("3. Simulasi Angsuran")

    st.caption(
        "Perhitungan menggunakan metode bunga flat berdasarkan jumlah, "
        "suku bunga, dan tenor pinjaman."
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

    total_pembayaran = jumlah_pinjaman + bunga_total

    angsuran_pokok = jumlah_pinjaman / tenor_pinjaman

    angsuran_bunga = bunga_total / tenor_pinjaman

    angsuran_bulanan = angsuran_pokok + angsuran_bunga

    m1, m2, m3, m4 = st.columns(4)

    m1.metric("Total Bunga", format_usd(bunga_total))

    m2.metric("Total Pembayaran", format_usd(total_pembayaran))

    m3.metric("Angsuran Pokok/Bulan", format_usd(angsuran_pokok))

    m4.metric("Angsuran Bulanan", format_usd(angsuran_bulanan))

    st.divider()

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
    # TOMBOL PREDIKSI DAN HASIL
    # --------------------------------------------------

    if st.button(
        "Prediksi Status Pinjaman",
        type="primary",
        use_container_width=True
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

                prob_ditolak = probabilitas_kelas.get(0, 0) * 100

                prob_diterima = probabilitas_kelas.get(1, 0) * 100

            else:
                prob_ditolak = None
                prob_diterima = None

            st.divider()

            st.subheader("Hasil Prediksi")

            if diterima:
                st.success("## Pinjaman Diterima")

                st.write(
                    "Berdasarkan data yang dimasukkan, model memperkirakan "
                    "pengajuan ini disetujui."
                )

            else:
                st.error("## Pinjaman Ditolak")

                st.write(
                    "Berdasarkan data yang dimasukkan, model memperkirakan "
                    "pengajuan ini tidak disetujui."
                )

            if prob_diterima is not None:

                kiri, kanan = st.columns(2)

                with kiri:
                    st.metric(
                        "Peluang Pinjaman Diterima",
                        format_persen(prob_diterima)
                    )

                with kanan:
                    st.metric(
                        "Peluang Pinjaman Ditolak",
                        format_persen(prob_ditolak)
                    )

                # Diagram batang horizontal
                chart_data = pd.DataFrame(
                    {
                        "Persentase": [
                            prob_ditolak,
                            prob_diterima
                        ]
                    },
                    index=[
                        "Pinjaman Ditolak",
                        "Pinjaman Diterima"
                    ]
                )

                st.markdown("#### Perbandingan Peluang")

                st.bar_chart(
                    chart_data,
                    horizontal=True,
                    x_label="Persentase",
                    y_label="Status Pinjaman",
                    height=260
                )

            else:
                st.info(
                    "Model ini tidak menyediakan probabilitas prediksi, "
                    "sehingga persentase peluang tidak dapat ditampilkan."
                )

            st.caption(
                "Hasil prediksi merupakan estimasi berdasarkan pola data "
                "yang digunakan untuk melatih model, bukan keputusan resmi "
                "dari pemberi pinjaman."
            )

        except Exception as e:
            st.error(
                f"Terjadi kesalahan saat melakukan prediksi: {e}"
            )


# ==================================================
# 6. NAVIGASI HALAMAN
# ==================================================

if st.session_state.halaman == "beranda":
    halaman_beranda()

else:
    halaman_prediksi()
