import streamlit as st

from inti import grafik as g
from inti.data import muat_data, muat_ringkasan, tanggal_id


df = muat_data()
ringkasan = muat_ringkasan()
skor = ringkasan["run"][ringkasan["run_utama"]]

st.title("Respons Masyarakat terhadap Program Makan Bergizi Gratis")
st.markdown(
    "Dashboard ini menyajikan hasil penelitian analisis sentimen berbasis aspek dan deteksi sarkasme "
    "pada komentar media sosial (X, TikTok, dan Threads) tentang program Makan Bergizi Gratis (MBG). "
    "Setiap komentar diberi tiga label secara manual: **aspek** yang dibahas, **sentimen**, dan **sarkasme**. "
    "Model IndoBERTweet multi-task kemudian dilatih untuk memprediksi ketiga label sekaligus."
)

with st.container(horizontal=True):
    st.metric("Jumlah komentar", g.angka(len(df)), border=True)
    st.metric("Periode data", f"{tanggal_id(df['tanggal'].min())} – {tanggal_id(df['tanggal'].max())}", border=True)
    st.metric("Jumlah aspek", df["aspect"].nunique(), border=True)
    st.metric("Komentar sarkasme", g.persen((df["sarcasm"] == "sarkasme").mean()), border=True)

st.subheader("Distribusi label")
st.caption(
    "Distribusi menggambarkan data penelitian, termasuk data tambahan yang dikumpulkan untuk kelas minoritas, "
    "sehingga tidak mewakili proporsi opini publik secara keseluruhan."
)
kiri, tengah, kanan = st.columns(3)
with kiri.container(border=True):
    st.markdown("**Aspek**")
    st.plotly_chart(g.bar_jumlah(df, "aspect", tinggi=300), width="stretch", config={"displayModeBar": False})
with tengah.container(border=True):
    st.markdown("**Sentimen**")
    st.plotly_chart(g.bar_jumlah(df, "sentimen", tinggi=300, urut=False), width="stretch", config={"displayModeBar": False})
with kanan.container(border=True):
    st.markdown("**Sarkasme**")
    st.plotly_chart(g.bar_jumlah(df, "sarcasm", tinggi=300, urut=False), width="stretch", config={"displayModeBar": False})

st.subheader("Performa model")
st.caption("Rata-rata dan simpangan baku skor uji 5-fold stratified (konfigurasi class weight pada ketiga label), threshold sarkasme 0,5.")
with st.container(horizontal=True):
    for kunci, judul in (
        ("aspect_f1_macro_t05", "F1 macro aspek"),
        ("sentimen_f1_macro_t05", "F1 macro sentimen"),
        ("sarcasm_f1_macro_t05", "F1 macro sarkasme"),
        ("sarkasme_f1_t05", "F1 kelas sarkasme"),
    ):
        st.metric(judul, g.angka(skor[kunci]["rata"], 3), f"± {g.angka(skor[kunci]['sd'], 3)}", delta_color="off", delta_arrow="off", border=True)

st.page_link("halaman/distribusi_respons.py", label="Lihat distribusi respons per aspek", icon=":material/bar_chart:")
st.page_link("halaman/performa_model.py", label="Lihat detail performa model", icon=":material/analytics:")
st.page_link("halaman/coba_model.py", label="Coba model pada kalimat baru", icon=":material/edit_note:")
