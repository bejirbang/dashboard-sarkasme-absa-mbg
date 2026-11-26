import streamlit as st

from inti import grafik as g
from inti.data import muat_data, muat_ringkasan, seri_bulanan, tanggal_id
from inti.tampilan import judul_kartu, kartu, kepala_halaman

TANPA_BAR = {"displayModeBar": False}

df = muat_data()
ringkasan = muat_ringkasan()
skor = ringkasan["run"][ringkasan["run_utama"]]

kepala_halaman(
    "Ringkasan",
    ":material/dashboard:",
    "Gambaran penelitian dalam satu layar: data, komposisi label, dan skor model. Angka di halaman ini memakai seluruh data.",
)

with st.grid(4, gap="medium", min_column_width=200):
    st.metric(
        "Jumlah komentar",
        g.angka(len(df)),
        icon=":material/forum:",
        border=True,
        height="stretch",
        chart_data=seri_bulanan(df, len),
        chart_type="bar",
        help="Grafik mini: jumlah komentar per bulan.",
    )
    st.metric(
        "Periode data",
        f"{df['tanggal'].dt.to_period('M').nunique()} bulan",
        f"{tanggal_id(df['tanggal'].min())} – {tanggal_id(df['tanggal'].max())}",
        delta_color="off",
        delta_arrow="off",
        icon=":material/date_range:",
        border=True,
        height="stretch",
    )
    st.metric("Jumlah aspek", df["aspect"].nunique(), icon=":material/category:", border=True, height="stretch")
    st.metric(
        "Komentar sarkasme",
        g.persen((df["sarcasm"] == "sarkasme").mean()),
        icon=":material/theater_comedy:",
        border=True,
        height="stretch",
        chart_data=seri_bulanan(df, lambda b: (b["sarcasm"] == "sarkasme").mean() * 100),
        chart_type="area",
        help="Grafik mini: persentase sarkasme per bulan.",
    )

per_aspek = df.groupby("aspect").agg(
    jumlah=("id", "size"),
    negatif=("sentimen", lambda s: (s == "negatif").mean()),
    positif=("sentimen", lambda s: (s == "positif").mean()),
    sarkasme=("sarcasm", lambda s: (s == "sarkasme").mean()),
)
terbanyak = per_aspek["jumlah"].idxmax()
paling_negatif = per_aspek["negatif"].idxmax()
paling_sarkas = per_aspek["sarkasme"].idxmax()
st.space("small")
with st.grid(3, gap="medium", min_column_width=240):
    for ikon, judul, aspek, isi in (
        (":material/forum:", "Paling banyak dibahas", terbanyak, f"{g.angka(per_aspek.loc[terbanyak, 'jumlah'])} komentar ({g.persen(per_aspek.loc[terbanyak, 'jumlah'] / len(df))})"),
        (":material/sentiment_dissatisfied:", "Paling negatif", paling_negatif, f"{g.persen(per_aspek.loc[paling_negatif, 'negatif'])} komentar bersentimen negatif"),
        (":material/theater_comedy:", "Paling sarkastis", paling_sarkas, f"{g.persen(per_aspek.loc[paling_sarkas, 'sarkasme'])} komentar sarkasme"),
    ):
        with kartu(height="stretch"):
            st.caption(f"{ikon} {judul}")
            st.markdown(f"### {g.rapikan(aspek)}")
            st.caption(isi)

st.space("small")
st.subheader("Komposisi label", icon=":material/donut_large:", divider="gray")
st.caption(
    "Distribusi menggambarkan data penelitian, termasuk data tambahan yang dikumpulkan untuk kelas minoritas, "
    "sehingga tidak mewakili proporsi opini publik secara keseluruhan."
)
kiri, kanan = st.columns([3, 2], gap="medium")
with kartu(induk=kiri, height="stretch"):
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        judul_kartu("Komentar per aspek", ":material/category:")
        tampil = st.segmented_control(
            "Tampilan aspek",
            ["Jumlah", "Sentimen"],
            default="Jumlah",
            key="ringkas_aspek",
            label_visibility="collapsed",
            required=True,
        )
    if tampil == "Sentimen":
        st.plotly_chart(g.bar_bertumpuk(df, "aspect", "sentimen", "jumlah", tinggi=560), config=TANPA_BAR, alt="Jumlah komentar per aspek menurut sentimen")
    else:
        st.plotly_chart(g.bar_jumlah(df, "aspect", tinggi=560), config=TANPA_BAR, alt="Jumlah komentar per aspek")
with kanan:
    with kartu():
        judul_kartu("Sentimen", ":material/sentiment_satisfied:")
        st.plotly_chart(g.donat(df, "sentimen", tinggi=250), config=TANPA_BAR, alt="Proporsi sentimen")
    with kartu():
        judul_kartu("Sarkasme", ":material/theater_comedy:")
        st.plotly_chart(g.donat(df, "sarcasm", tinggi=250), config=TANPA_BAR, alt="Proporsi komentar sarkasme")

st.space("small")
with kartu():
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        judul_kartu("Performa model (stratified 5-fold)", ":material/insights:")
        st.page_link("halaman/performa_model.py", label="Lihat detail", icon=":material/arrow_forward:")
    st.caption("Rata-rata ± simpangan baku skor uji 5 fold, class weight pada ketiga label, threshold sarkasme 0,5.")
    with st.grid(4, gap="medium", min_column_width=180):
        for kunci, judul, ikon in (
            ("aspect_f1_macro_t05", "F1 macro aspek", ":material/category:"),
            ("sentimen_f1_macro_t05", "F1 macro sentimen", ":material/sentiment_satisfied:"),
            ("sarcasm_f1_macro_t05", "F1 macro sarkasme", ":material/theater_comedy:"),
            ("sarkasme_f1_t05", "F1 kelas sarkasme", ":material/target:"),
        ):
            st.metric(
                judul,
                g.angka(skor[kunci]["rata"], 3),
                f"± {g.angka(skor[kunci]['sd'], 3)}",
                delta_color="off",
                delta_arrow="off",
                icon=ikon,
                border=True,
            )
