import pandas as pd
import streamlit as st

from inti import grafik as g
from inti.data import muat_data, seri_bulanan
from inti.tampilan import judul_kartu, kartu, kepala_halaman

TANPA_BAR = {"displayModeBar": False}
GRAFIK, TABEL = ":material/bar_chart:", ":material/table:"

df = kepala_halaman(
    "Distribusi respons",
    ":material/bar_chart:",
    "Sebaran aspek, sentimen, dan sarkasme pada komentar berlabel manual. Data tambahan untuk kelas minoritas ikut dihitung, "
    "sehingga distribusi tidak mewakili proporsi opini publik secara keseluruhan.",
    muat_data(),
)
if df.empty:
    st.warning("Tidak ada komentar yang sesuai filter. Ubah atau atur ulang filter di kanan atas.", icon=":material/filter_alt_off:")
    st.stop()


def persen_kelas(kolom: str, kelas: str):
    return lambda b: (b[kolom] == kelas).mean() * 100


with st.grid(5, gap="medium", min_column_width=170):
    st.metric("Komentar", g.angka(len(df)), icon=":material/forum:", border=True, height="stretch", chart_data=seri_bulanan(df, len), chart_type="bar")
    for judul, kolom, kelas, ikon in (
        ("Negatif", "sentimen", "negatif", ":material/sentiment_dissatisfied:"),
        ("Netral", "sentimen", "netral", ":material/sentiment_neutral:"),
        ("Positif", "sentimen", "positif", ":material/sentiment_satisfied:"),
        ("Sarkasme", "sarcasm", "sarkasme", ":material/theater_comedy:"),
    ):
        st.metric(
            judul,
            g.persen((df[kolom] == kelas).mean()),
            icon=ikon,
            border=True,
            height="stretch",
            chart_data=seri_bulanan(df, persen_kelas(kolom, kelas)),
            chart_type="area",
        )
st.caption("Grafik mini di tiap kartu: nilai per bulan.")


def tabel_jumlah(data: pd.DataFrame, label: str) -> pd.DataFrame:
    hit = data[label].value_counts().reindex(g.URUTAN[label], fill_value=0)
    return pd.DataFrame({"Kelas": [g.rapikan(k) for k in hit.index], "Jumlah": hit.map(g.angka).values, "Persen": (hit / max(hit.sum(), 1)).map(g.persen).values})


st.space("small")
kiri, kanan = st.columns(2, gap="medium")
with kartu(induk=kiri, height="stretch"):
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        judul_kartu("Jumlah komentar per aspek", ":material/category:")
        mode_aspek = st.segmented_control("Tampilan jumlah aspek", [GRAFIK, TABEL], default=GRAFIK, key="tampil_aspek", label_visibility="collapsed", required=True)
    if mode_aspek == TABEL:
        st.table(tabel_jumlah(df, "aspect"), hide_index=True, alt="Jumlah komentar per aspek")
    else:
        st.plotly_chart(g.bar_jumlah(df, "aspect", tinggi=360), config=TANPA_BAR, alt="Jumlah komentar per aspek, diurutkan")
with kartu(induk=kanan, height="stretch"):
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        judul_kartu("Proporsi sarkasme per aspek", ":material/theater_comedy:")
        mode_sarkas = st.segmented_control("Tampilan sarkasme", [GRAFIK, TABEL], default=GRAFIK, key="tampil_sarkas", label_visibility="collapsed", required=True)
    if mode_sarkas == TABEL:
        tab = df.groupby("aspect")["sarcasm"].agg(jumlah="size", sarkasme=lambda s: (s == "sarkasme").sum()).reindex(g.URUTAN["aspect"]).dropna()
        st.table(
            pd.DataFrame(
                {
                    "Aspek": [g.rapikan(k) for k in tab.index],
                    "Sarkasme": tab["sarkasme"].map(g.angka).values,
                    "Total": tab["jumlah"].map(g.angka).values,
                    "Proporsi": (tab["sarkasme"] / tab["jumlah"]).map(g.persen).values,
                }
            ),
            hide_index=True,
            alt="Proporsi sarkasme per aspek",
        )
    else:
        st.plotly_chart(g.bar_proporsi(df, "aspect", "sarcasm", "sarkasme", tinggi=360), config=TANPA_BAR, alt="Persentase komentar sarkasme di tiap aspek")

with kartu():
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        judul_kartu("Sentimen per aspek", ":material/stacked_bar_chart:")
        mode = st.segmented_control("Isi grafik sentimen", ["Persen", "Jumlah"], default="Persen", key="mode_sentimen", label_visibility="collapsed", required=True)
    st.plotly_chart(g.bar_bertumpuk(df, "aspect", "sentimen", "jumlah" if mode == "Jumlah" else "persen"), config=TANPA_BAR, alt="Komposisi sentimen di tiap aspek")

with kartu():
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        judul_kartu("Tren jumlah komentar per bulan", ":material/trending_up:")
        warna = st.segmented_control("Warnai tren menurut", ["Sentimen", "Aspek"], default="Sentimen", key="warna_tren", label_visibility="collapsed", required=True)
    st.plotly_chart(g.tren_bulanan(df, "aspect" if warna == "Aspek" else "sentimen"), config=TANPA_BAR, alt="Jumlah komentar per bulan")
    st.caption("Jumlah per bulan mengikuti waktu pengumpulan data, bukan volume percakapan sebenarnya.")

with kartu():
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        judul_kartu("Tabel silang aspek × sentimen", ":material/table_chart:")
        with st.container(horizontal=True, vertical_alignment="center", width="content"):
            sertakan = st.toggle("Pisahkan sarkasme", key="silang_sarkasme")
            isi = st.segmented_control("Isi sel", ["Jumlah", "Persen per baris"], default="Jumlah", key="silang_isi", label_visibility="collapsed", required=True)
    kolom = [df["sentimen"].map(g.rapikan)]
    if sertakan:
        kolom.append(df["sarcasm"].map(g.rapikan))
    tab = pd.crosstab(df["aspect"].map(g.rapikan), kolom, margins=True, margins_name="Total")
    urut = [g.rapikan(k) for k in g.URUTAN["aspect"] if g.rapikan(k) in tab.index] + ["Total"]
    tab = tab.reindex(urut)
    tab.index.name = "Aspek"
    tampil = tab.div(tab["Total"], axis=0).map(g.persen) if isi == "Persen per baris" else tab.map(g.angka)
    if sertakan:
        tampil.columns = [" · ".join(c).strip(" ·") if isinstance(c, tuple) else c for c in tampil.columns]
    st.table(tampil, alt="Tabel silang aspek dan sentimen")

with kartu():
    judul_kartu("Contoh komentar", ":material/format_quote:")
    with st.container(horizontal=True, vertical_alignment="bottom", gap="small"):
        aspek = st.selectbox("Aspek", g.URUTAN["aspect"], format_func=g.rapikan, key="contoh_aspek")
        sentimen = st.selectbox("Sentimen", ["semua"] + g.URUTAN["sentimen"], format_func=lambda x: "Semua" if x == "semua" else g.rapikan(x), key="contoh_sentimen")
        sarkasme = st.selectbox("Sarkasme", ["semua"] + g.URUTAN["sarcasm"], format_func=lambda x: "Semua" if x == "semua" else g.rapikan(x), key="contoh_sarkasme")
        if "acak" not in st.session_state:
            st.session_state["acak"] = 42
        if st.button("Acak ulang", icon=":material/shuffle:", key="acak_ulang"):
            st.session_state["acak"] += 1
    pilih = df[df["aspect"] == aspek]
    if sentimen != "semua":
        pilih = pilih[pilih["sentimen"] == sentimen]
    if sarkasme != "semua":
        pilih = pilih[pilih["sarcasm"] == sarkasme]
    st.caption(f"{g.angka(len(pilih))} komentar cocok; ditampilkan maksimal 10 secara acak.")
    if pilih.empty:
        st.caption("Tidak ada komentar dengan kombinasi label ini.")
    else:
        contoh = pilih.sample(min(10, len(pilih)), random_state=st.session_state["acak"])
        st.table(
            pd.DataFrame(
                {
                    "Komentar": contoh["text"].values,
                    "Media": contoh["media"].values,
                    "Tanggal": contoh["tanggal"].dt.strftime("%d/%m/%Y").values,
                    "Sentimen": contoh["sentimen"].map(g.rapikan).values,
                    "Sarkasme": contoh["sarcasm"].map(g.rapikan).values,
                }
            ),
            hide_index=True,
            border="horizontal",
            alt="Contoh komentar sesuai pilihan label",
        )
