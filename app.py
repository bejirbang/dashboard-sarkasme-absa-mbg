import streamlit as st

st.set_page_config(page_title="Respons Masyarakat terhadap MBG", page_icon=":material/restaurant:", layout="wide")

halaman = st.navigation(
    [
        st.Page(
            "halaman/ringkasan.py",
            title="Ringkasan",
            icon=":material/home:",
            default=True,
            help="Gambaran singkat penelitian: jumlah data, distribusi label, dan skor model hasil evaluasi 5-fold.",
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
halaman.run()
