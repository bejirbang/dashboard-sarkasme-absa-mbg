import pandas as pd
import streamlit as st

from inti import grafik as g
from inti.prediksi import prediksi, threshold_sarkasme
from inti.tampilan import judul_kartu, kartu, kepala_halaman

TANPA_BAR = {"displayModeBar": False}
AKTIFKAN_UNGGAH_CSV = True
BATAS_CSV = 500

CONTOH = {
    "Keracunan": (":material/health_and_safety:", "Puluhan siswa keracunan lagi setelah makan MBG, dapurnya jorok dan tidak pernah diawasi"),
    "Anggaran": (":material/payments:", "Anggaran MBG triliunan rupiah tapi gaji guru honorer masih kecil"),
    "Gizi": (":material/nutrition:", "Menunya sudah ada sayur, lauk, buah, dan susu. Gizinya cukup untuk anak sekolah"),
    "Pujian": (":material/thumb_up:", "Terima kasih program MBG, anak-anak di desa kami jadi semangat sekolah"),
    "Sarkasme": (":material/theater_comedy:", "Wah hebat banget MBG, menunya nasi sama tempe sepotong, gizinya pasti luar biasa sampai anak-anak kenyang angin"),
}
IKON_LABEL = {"aspect": ":material/category:", "sentimen": ":material/sentiment_satisfied:", "sarcasm": ":material/theater_comedy:"}

kepala_halaman(
    "Coba model",
    ":material/edit_note:",
    "Prediksi model final, bukan label manual. Model dilatih dari data X, TikTok, dan Threads periode Jan 2025–Nov 2026.",
)

if "teks_coba" not in st.session_state:
    st.session_state["teks_coba"] = ""


def isi_contoh(teks: str):
    st.session_state["teks_coba"] = teks
    st.session_state["jalankan"] = True


kiri, kanan = st.columns([2, 3], gap="medium")
with kartu(induk=kiri, height="stretch"):
    judul_kartu("Masukan", ":material/keyboard:")
    st.caption("Pilih contoh atau tulis komentar sendiri.")
    with st.container(horizontal=True, gap="small"):
        for nama, (ikon, teks) in CONTOH.items():
            st.button(nama, icon=ikon, on_click=isi_contoh, args=(teks,), key=f"contoh_{nama}")
    with st.form("form_prediksi", border=False):
        teks = st.text_area(
            "Komentar",
            key="teks_coba",
            height=150,
            max_chars=1000,
            placeholder="Contoh: Programnya bagus tapi makanannya sering basi...",
        )
        kirim = st.form_submit_button("Prediksi", type="primary", icon=":material/play_arrow:", width="stretch")

jalankan = kirim or st.session_state.pop("jalankan", False)
if jalankan and teks.strip():
    st.session_state["hasil_coba"] = (teks, prediksi([teks])[0])

with kartu(induk=kanan, height="stretch"):
    judul_kartu("Hasil prediksi", ":material/auto_awesome:")
    if jalankan and not teks.strip():
        st.warning("Tulis komentar terlebih dahulu.", icon=":material/edit:")
    elif "hasil_coba" not in st.session_state:
        with st.container(height=360, border=False, horizontal_alignment="center", vertical_alignment="center", key="hasil_kosong"):
            st.markdown("## :material/psychology:", text_alignment="center")
            st.caption("Hasil akan muncul di sini setelah menekan **Prediksi** atau memilih contoh.", text_alignment="center")
    else:
        teks_hasil, hasil = st.session_state["hasil_coba"]
        t = threshold_sarkasme()
        st.caption(f"“{teks_hasil[:160]}{'…' if len(teks_hasil) > 160 else ''}”")
        with st.grid(3, gap="small", min_column_width=150):
            for label in g.URUTAN:
                with kartu(height="stretch"):
                    st.caption(f"{IKON_LABEL[label]} {g.NAMA_LABEL[label]}")
                    st.markdown(f"#### {g.rapikan(hasil[label])}")
                    st.plotly_chart(
                        g.bar_probabilitas(hasil[f"prob_{label}"], label, garis=t if label == "sarcasm" else None),
                        config=TANPA_BAR,
                        key=f"prob_{label}",
                        alt=f"Probabilitas tiap kelas {g.NAMA_LABEL[label].lower()}",
                    )
        with st.expander("Teks setelah preprocessing (masukan model)", icon=":material/text_fields:"):
            st.code(hasil["text_model"] or "(kosong)", language=None, wrap_lines=True)
        st.caption("Sarkasme diputuskan jika probabilitas kelas sarkasme ≥ 0,5, sama dengan threshold pada evaluasi model.")

if AKTIFKAN_UNGGAH_CSV:
    st.space("small")
    with kartu():
        judul_kartu("Prediksi banyak komentar (CSV)", ":material/upload_file:")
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
        if st.button("Prediksi semua baris", type="primary", icon=":material/play_arrow:", key="prediksi_csv"):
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
            st.dataframe(
                hasil_csv,
                hide_index=True,
                column_config={"prob_sarkasme": st.column_config.ProgressColumn("prob_sarkasme", min_value=0.0, max_value=1.0, format="percent")},
                alt="Hasil prediksi CSV",
            )
            st.download_button(
                "Unduh hasil (CSV)",
                hasil_csv.to_csv(index=False).encode("utf-8"),
                file_name="hasil_prediksi_mbg.csv",
                mime="text/csv",
                icon=":material/download:",
            )
