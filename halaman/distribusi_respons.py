import pandas as pd
import streamlit as st

from inti import grafik as g
from inti.data import filter_sidebar, muat_data

TANPA_BAR = {"displayModeBar": False}

st.title("Distribusi Respons per Aspek")
st.info(
    "Distribusi menggambarkan data penelitian, termasuk data tambahan yang dikumpulkan untuk kelas minoritas, "
    "sehingga tidak mewakili proporsi opini publik secara keseluruhan.",
    icon=":material/info:",
)

df = filter_sidebar(muat_data())
if df.empty:
    st.warning("Tidak ada komentar yang sesuai filter. Ubah filter di sidebar.")
    st.stop()

kiri, kanan = st.columns(2)
with kiri.container(border=True):
    st.markdown("**Jumlah komentar per aspek**")
    st.plotly_chart(g.bar_jumlah(df, "aspect", tinggi=360), width="stretch", config=TANPA_BAR)
with kanan.container(border=True):
    st.markdown("**Proporsi sarkasme per aspek**")
    st.plotly_chart(g.bar_proporsi(df, "aspect", "sarcasm", "sarkasme", tinggi=360), width="stretch", config=TANPA_BAR)

with st.container(border=True):
    judul, pilihan = st.columns([3, 1], vertical_alignment="center")
    judul.markdown("**Sentimen per aspek**")
    mode = pilihan.segmented_control("Tampilan", ["Persen", "Jumlah"], default="Persen", key="mode_sentimen", label_visibility="collapsed")
    st.plotly_chart(g.bar_bertumpuk(df, "aspect", "sentimen", "jumlah" if mode == "Jumlah" else "persen"), width="stretch", config=TANPA_BAR)

with st.container(border=True):
    judul, pilihan = st.columns([3, 1], vertical_alignment="center")
    judul.markdown("**Tren jumlah komentar per bulan**")
    warna = pilihan.segmented_control("Warnai menurut", ["Sentimen", "Aspek"], default="Sentimen", key="warna_tren", label_visibility="collapsed")
    st.plotly_chart(g.tren_bulanan(df, "aspect" if warna == "Aspek" else "sentimen"), width="stretch", config=TANPA_BAR)
    st.caption("Jumlah per bulan mengikuti waktu pengumpulan data, bukan volume percakapan sebenarnya.")

with st.container(border=True):
    st.markdown("**Tabel silang aspek × sentimen**")
    a, b = st.columns(2)
    sertakan = a.toggle("Pisahkan sarkasme", key="silang_sarkasme")
    isi = b.segmented_control("Isi sel", ["Jumlah", "Persen per baris"], default="Jumlah", key="silang_isi", label_visibility="collapsed")
    kolom = [df["sentimen"].map(g.rapikan)]
    if sertakan:
        kolom.append(df["sarcasm"].map(g.rapikan))
    tab = pd.crosstab(df["aspect"].map(g.rapikan), kolom, margins=True, margins_name="Total")
    urut = [g.rapikan(k) for k in g.URUTAN["aspect"] if g.rapikan(k) in tab.index] + ["Total"]
    tab = tab.reindex(urut)
    tab.index.name = "Aspek"
    if isi == "Persen per baris":
        tampil = tab.div(tab["Total"], axis=0).map(lambda x: g.persen(x))
    else:
        tampil = tab.map(lambda x: g.angka(x))
    if sertakan:
        tampil.columns = [" · ".join(c).strip(" ·") if isinstance(c, tuple) else c for c in tampil.columns]
    st.dataframe(tampil, width="stretch")

with st.container(border=True):
    st.markdown("**Contoh komentar**")
    a, b, c, d = st.columns([2, 2, 2, 1], vertical_alignment="bottom")
    aspek = a.selectbox("Aspek", g.URUTAN["aspect"], format_func=g.rapikan, key="contoh_aspek")
    sentimen = b.selectbox("Sentimen", ["semua"] + g.URUTAN["sentimen"], format_func=lambda x: "Semua" if x == "semua" else g.rapikan(x), key="contoh_sentimen")
    sarkasme = c.selectbox("Sarkasme", ["semua"] + g.URUTAN["sarcasm"], format_func=lambda x: "Semua" if x == "semua" else g.rapikan(x), key="contoh_sarkasme")
    if "acak" not in st.session_state:
        st.session_state["acak"] = 42
    if d.button("Acak ulang", icon=":material/shuffle:", width="stretch", key="acak_ulang"):
        st.session_state["acak"] += 1
    pilih = df[df["aspect"] == aspek]
    if sentimen != "semua":
        pilih = pilih[pilih["sentimen"] == sentimen]
    if sarkasme != "semua":
        pilih = pilih[pilih["sarcasm"] == sarkasme]
    st.caption(f"{g.angka(len(pilih))} komentar cocok; ditampilkan maksimal 10 secara acak.")
    if pilih.empty:
        st.write("Tidak ada komentar dengan kombinasi label ini.")
    else:
        contoh = pilih.sample(min(10, len(pilih)), random_state=st.session_state["acak"])
        tampil = pd.DataFrame(
            {
                "Komentar": contoh["text"],
                "Media": contoh["media"],
                "Tanggal": contoh["tanggal"].dt.strftime("%d/%m/%Y"),
                "Sentimen": contoh["sentimen"].map(g.rapikan),
                "Sarkasme": contoh["sarcasm"].map(g.rapikan),
            }
        )
        st.dataframe(tampil, hide_index=True, width="stretch", column_config={"Komentar": st.column_config.TextColumn(width="large")}, row_height=60)
