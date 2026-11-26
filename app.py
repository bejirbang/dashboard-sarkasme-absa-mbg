import streamlit as st

from inti.tampilan import baris_atas, footer, mulai_halaman, pasang_tema, tombol_panduan

st.set_page_config(page_title="Respons Masyarakat terhadap MBG", page_icon=":material/restaurant:", layout="wide")

halaman = st.navigation(
    [
        st.Page(
            "halaman/selamat_datang.py",
            title="Selamat datang",
            icon=":material/waving_hand:",
            default=True,
            help="Pengantar penelitian, alur kerja, panduan tiap menu, dan daftar istilah.",
        ),
        st.Page(
            "halaman/ringkasan.py",
            title="Ringkasan",
            icon=":material/dashboard:",
            help="Gambaran singkat: jumlah data, distribusi label, dan skor model hasil evaluasi 5-fold.",
        ),
        st.Page(
            "halaman/distribusi_respons.py",
            title="Distribusi respons",
            icon=":material/bar_chart:",
            help="Distribusi aspek, sentimen, dan sarkasme pada data berlabel, tren per bulan, dan contoh komentar.",
        ),
        st.Page(
            "halaman/performa_model.py",
            title="Performa model",
            icon=":material/analytics:",
            help="Hasil evaluasi 5-fold: metrik, confusion matrix, skor per fold, perbandingan metode imbalance, dan contoh salah prediksi.",
        ),
        st.Page(
            "halaman/coba_model.py",
            title="Coba model",
            icon=":material/edit_note:",
            help="Prediksi aspek, sentimen, dan sarkasme untuk kalimat baru dengan model final.",
        ),
    ],
    position="top",
)

mulai_halaman()
pasang_tema()
baris_atas()
tombol_panduan()

try:
    with st.container(key="tema_alt"):
        halaman.run()
finally:
    footer()
