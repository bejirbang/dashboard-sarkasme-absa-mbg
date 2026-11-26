import pandas as pd
import streamlit as st

from inti import grafik as g
from inti.prediksi import prediksi, threshold_sarkasme

TANPA_BAR = {"displayModeBar": False}
AKTIFKAN_UNGGAH_CSV = True
BATAS_CSV = 500

CONTOH = {
    "Keracunan": "Puluhan siswa keracunan lagi setelah makan MBG, dapurnya jorok dan tidak pernah diawasi",
    "Anggaran": "Anggaran MBG triliunan rupiah tapi gaji guru honorer masih kecil",
    "Gizi": "Menunya sudah ada sayur, lauk, buah, dan susu. Gizinya cukup untuk anak sekolah",
    "Pujian": "Terima kasih program MBG, anak-anak di desa kami jadi semangat sekolah",
    "Sarkasme": "Wah hebat banget MBG, menunya nasi sama tempe sepotong, gizinya pasti luar biasa sampai anak-anak kenyang angin",
}

st.title("Coba Model")
st.caption(
    "Prediksi model, bukan label manual; model dilatih dari data X, TikTok, dan Threads periode Jan 2025–Nov 2026."
)

if "teks_coba" not in st.session_state:
    st.session_state["teks_coba"] = ""


def isi_contoh(teks: str):
    st.session_state["teks_coba"] = teks
    st.session_state["jalankan"] = True


st.markdown("**Contoh kalimat**")
with st.container(horizontal=True):
    for nama, teks in CONTOH.items():
        st.button(nama, on_click=isi_contoh, args=(teks,), key=f"contoh_{nama}")

with st.form("form_prediksi", border=False):
    teks = st.text_area("Tulis komentar tentang MBG", key="teks_coba", height=110, max_chars=1000, placeholder="Contoh: Programnya bagus tapi makanannya sering basi...")
    kirim = st.form_submit_button("Prediksi", type="primary", icon=":material/play_arrow:")

jalankan = kirim or st.session_state.pop("jalankan", False)
if jalankan and not teks.strip():
    st.warning("Tulis komentar terlebih dahulu.")
elif jalankan:
    hasil = prediksi([teks])[0]
    t = threshold_sarkasme()
    with st.container(border=True):
        st.markdown("**Teks setelah preprocessing** (masukan model)")
        st.code(hasil["text_model"] or "(kosong)", language=None, wrap_lines=True)
        kolom = st.columns(3)
        for wadah, label in zip(kolom, g.URUTAN):
            with wadah:
                st.metric(g.NAMA_LABEL[label], g.rapikan(hasil[label]))
                st.plotly_chart(
                    g.bar_probabilitas(hasil[f"prob_{label}"], label, garis=t if label == "sarcasm" else None),
                    width="stretch",
                    config=TANPA_BAR,
                    key=f"prob_{label}",
                )
        st.caption(f"Sarkasme diputuskan jika probabilitas kelas sarkasme ≥ {g.angka(t, 2)} (threshold dari validasi model final), bukan 0,5.")

if AKTIFKAN_UNGGAH_CSV:
    st.divider()
    st.subheader("Prediksi banyak komentar (CSV)")
    st.caption(f"Unggah CSV dengan kolom `text`, maksimal {g.angka(BATAS_CSV)} baris. Hasil bisa diunduh sebagai CSV.")
    berkas = st.file_uploader("Unggah CSV", type=["csv"], label_visibility="collapsed")
    if berkas is not None:
        try:
            data = pd.read_csv(berkas)
        except Exception as e:
            st.error(f"File tidak bisa dibaca sebagai CSV: {e}")
            st.stop()
        if "text" not in data.columns:
            st.error("CSV harus punya kolom `text`.")
            st.stop()
        if len(data) > BATAS_CSV:
            st.warning(f"File berisi {g.angka(len(data))} baris; hanya {g.angka(BATAS_CSV)} baris pertama yang diproses.")
            data = data.head(BATAS_CSV)
        data = data.copy()
        data["text"] = data["text"].fillna("").astype(str)
        if st.button("Prediksi semua baris", type="primary"):
            bar = st.progress(0.0, text="Memprediksi...")
            hasil = prediksi(data["text"].tolist(), progres=lambda p: bar.progress(p, text=f"Memprediksi... {g.persen(p, 0)}"))
            bar.empty()
            data["text_model"] = [h["text_model"] for h in hasil]
            data["pred_aspect"] = [h["aspect"] for h in hasil]
            data["pred_sentimen"] = [h["sentimen"] for h in hasil]
            data["pred_sarcasm"] = [h["sarcasm"] for h in hasil]
            data["prob_sarkasme"] = [round(h["prob_sarkasme"], 4) for h in hasil]
            st.session_state["hasil_csv"] = (berkas.file_id, data)
        tersimpan = st.session_state.get("hasil_csv")
        if tersimpan is not None and tersimpan[0] == berkas.file_id:
            hasil_csv = tersimpan[1]
            st.dataframe(hasil_csv, hide_index=True, width="stretch", column_config={"prob_sarkasme": st.column_config.ProgressColumn("prob_sarkasme", min_value=0.0, max_value=1.0, format="percent")})
            st.download_button("Unduh hasil (CSV)", hasil_csv.to_csv(index=False).encode("utf-8"), file_name="hasil_prediksi_mbg.csv", mime="text/csv", icon=":material/download:")
