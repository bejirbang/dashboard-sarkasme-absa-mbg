import pandas as pd
import streamlit as st

from inti import grafik as g
from inti.data import muat_data, tanggal_id
from inti.tampilan import IDENTITAS, JUDUL_PENELITIAN, TAHAP_PENGEMBANGAN, kartu

df = muat_data()

kiri, kanan = st.columns([3, 2], gap="large", vertical_alignment="center")
with kiri:
    st.markdown(
        ":blue-badge[:material/school: Tugas Akhir] "
        + (":orange-badge[:material/construction: Tahap pengembangan] " if TAHAP_PENGEMBANGAN else "")
        + ":gray-badge[X] :gray-badge[TikTok] :gray-badge[Threads]"
    )
    st.title("Selamat datang")
    st.markdown(f"#### {JUDUL_PENELITIAN}")
    st.markdown(
        "Dashboard ini menyajikan hasil penelitian tentang bagaimana masyarakat menanggapi program "
        "**Makan Bergizi Gratis (MBG)** di media sosial: aspek apa yang paling banyak dibicarakan, "
        "bagaimana sentimennya, seberapa sering komentar disampaikan secara sarkastis, dan seberapa baik "
        "model IndoBERTweet mengenali ketiganya secara otomatis."
    )
    with st.container(horizontal=True, gap="small"):
        st.page_link("halaman/ringkasan.py", label="Mulai dari ringkasan", icon=":material/arrow_forward:", width="content")
        st.page_link("halaman/coba_model.py", label="Langsung coba model", icon=":material/edit_note:", width="content")
with kartu(induk=kanan):
    st.markdown("**:material/database: Sekilas data**")
    with st.grid(2, gap="small"):
        st.metric("Komentar berlabel", g.angka(len(df)))
        st.metric("Aspek", df["aspect"].nunique())
        st.metric("Platform", df["media"].nunique())
        st.metric("Bulan data", df["tanggal"].dt.to_period("M").nunique())
    st.caption(f"Periode {tanggal_id(df['tanggal'].min())} – {tanggal_id(df['tanggal'].max())}")

st.space("medium")
st.subheader("Alur penelitian", icon=":material/route:", divider="gray")
LANGKAH = [
    (":material/looks_one:", "Pengumpulan data", "Komentar publik tentang MBG dari X, TikTok, dan Threads dikumpulkan, dibersihkan dari spam dan duplikat, dan nama akun diganti `@USER`."),
    (":material/looks_two:", "Pelabelan manual", "Setiap komentar diberi tiga label oleh peneliti mengikuti pedoman labeling: aspek (6 kategori), sentimen (3 kelas), dan sarkasme (ya/tidak)."),
    (":material/looks_3:", "Pelatihan model", "IndoBERTweet dilatih multi-task: satu encoder dengan tiga kepala klasifikasi, memakai class weight untuk menangani kelas minoritas."),
    (":material/looks_4:", "Evaluasi", "Stratified 5-fold: setiap komentar diuji tepat sekali oleh model yang tidak melihatnya saat latih, lalu dihitung F1 macro per label."),
]
with st.grid(4, gap="medium", min_column_width=220):
    for ikon, judul, isi in LANGKAH:
        with kartu(height="stretch"):
            st.markdown(f"**{ikon} {judul}**")
            st.caption(isi)

st.space("medium")
st.subheader("Isi dashboard", icon=":material/menu_book:", divider="gray")
st.caption("Menu ada di bagian atas halaman. Berikut isi dan kegunaan masing-masing.")
MENU = [
    (
        "halaman/ringkasan.py",
        ":material/dashboard:",
        "Ringkasan",
        "Gambaran penelitian dalam satu layar.",
        ["Jumlah komentar, periode, jumlah aspek, dan persentase sarkasme", "Komposisi aspek, sentimen, dan sarkasme", "Empat skor utama model"],
    ),
    (
        "halaman/distribusi_respons.py",
        ":material/bar_chart:",
        "Distribusi respons",
        "Inti hasil penelitian: bagaimana respons tersebar di tiap aspek.",
        ["Sentimen dan proporsi sarkasme per aspek", "Tren jumlah komentar per bulan", "Tabel silang dan contoh komentar asli", "Filter media, tanggal, dan aspek"],
    ),
    (
        "halaman/performa_model.py",
        ":material/analytics:",
        "Performa model",
        "Seberapa baik model mengenali aspek, sentimen, dan sarkasme.",
        ["Metrik rata-rata ± simpangan baku 5 fold", "Confusion matrix dan skor tiap fold", "Perbandingan 6 metode penanganan imbalance", "Contoh komentar yang salah diprediksi"],
    ),
    (
        "halaman/coba_model.py",
        ":material/edit_note:",
        "Coba model",
        "Uji model final pada kalimat buatan sendiri.",
        ["Tulis komentar atau pilih contoh", "Lihat label dan probabilitas tiap kelas", "Prediksi banyak komentar sekaligus dari file CSV"],
    ),
]
with st.grid(2, gap="medium", min_column_width=320):
    for halaman, ikon, judul, ringkas, poin in MENU:
        with kartu(height="stretch"):
            st.markdown(f"##### {ikon} {judul}")
            st.markdown(ringkas)
            st.markdown("\n".join(f"- {p}" for p in poin))
            st.page_link(halaman, label=f"Buka {judul.lower()}", icon=":material/arrow_forward:")

st.space("medium")
kiri, kanan = st.columns([2, 3], gap="large")
with kiri:
    st.subheader("Cara memakai", icon=":material/touch_app:", divider="gray")
    st.markdown(
        """
- **Filter**: tombol :material/tune: **Filter** di kanan atas halaman Distribusi dan Performa. Filter tetap berlaku saat pindah halaman.
- **Detail grafik**: arahkan kursor ke batang atau titik untuk melihat angka persisnya. Klik item di legenda untuk menyembunyikan atau menampilkan kelasnya.
- **Tema**: pilih :material/local_fire_department: **Merah** (bawaan) atau :material/water_drop: **Biru** di kanan atas halaman.
- **Angka** memakai format Indonesia: titik untuk ribuan, koma untuk desimal.
"""
    )
    st.info(
        "Sebagian data dikumpulkan khusus untuk menambah kelas minoritas (sarkasme, positif, netral, gizi), "
        "sehingga distribusi tidak mewakili proporsi opini publik secara keseluruhan.",
        icon=":material/info:",
        title="Catatan tentang distribusi",
    )
with kanan:
    st.subheader("Istilah", icon=":material/help:", divider="gray")
    ISTILAH = {
        "Aspek": "Topik utama yang dibahas komentar. Satu komentar satu aspek, yaitu yang paling ditekankan penulis.",
        "Sentimen": "Sikap penulis terhadap aspek utama (negatif, netral, positif), berdasarkan maksud sebenarnya, bukan makna literal.",
        "Sarkasme": "Makna literal berlawanan dengan maksud: penulis memuji atau pura-pura mendukung, padahal mengkritik.",
        "F1 macro": "Rata-rata skor F1 semua kelas dengan bobot sama, sehingga kelas kecil ikut dihitung adil. Rentang 0–1, makin tinggi makin baik.",
        "Stratified 5-fold": "Data dibagi 5 bagian dengan proporsi label yang sama; model dilatih 5 kali, tiap kali satu bagian dipakai untuk uji.",
        "Out-of-fold (OOF)": "Prediksi untuk setiap komentar dari model yang tidak melihat komentar itu saat latih.",
        "Threshold sarkasme": "Batas probabilitas untuk memutuskan sarkasme. Seluruh dashboard memakai 0,5, baik untuk evaluasi maupun menu Coba model.",
    }
    st.table(
        pd.DataFrame({"Istilah": list(ISTILAH), "Arti": list(ISTILAH.values())}),
        hide_index=True,
        border="horizontal",
        alt="Daftar istilah",
    )
    with st.expander("Arti tiap aspek", icon=":material/category:"):
        ASPEK = {
            "keamanan_pangan": "Risiko makanan bagi kesehatan: keracunan, basi/busuk, kontaminasi, dan kebersihan pengolahan.",
            "kualitas_makanan": "Mutu yang dirasakan penerima: rasa, tekstur, porsi, menu, tampilan, makanan tidak dimakan.",
            "gizi": "Kandungan gizi dan dampaknya pada kesehatan anak, termasuk stunting, standar gizi, dan peran ahli gizi.",
            "pelaksanaan": "Cara program dijalankan: dapur/SPPG, jam masak, distribusi, pekerja, sasaran penerima, dan pengawasan.",
            "anggaran": "Uang dalam program: besar dan sumber dana, korupsi, keuntungan mitra, dan dampak ekonomi.",
            "umum": "Penilaian program secara keseluruhan tanpa aspek tertentu, termasuk motif politik dan sindiran ke tokoh.",
        }
        st.table(
            pd.DataFrame({"Aspek": [g.rapikan(k) for k in ASPEK], "Cakupan": list(ASPEK.values())}),
            hide_index=True,
            border="horizontal",
            alt="Arti tiap aspek",
        )

st.space("medium")
with kartu():
    with st.container(horizontal=True, vertical_alignment="center", gap="medium", key="pembuat"):
        st.markdown("## :material/account_circle:")
        with st.container(gap="xxsmall"):
            st.caption("Disusun oleh")
            st.markdown(f"**{IDENTITAS['nama']}**")
            detail = " · ".join(v for v in (IDENTITAS["nim"], IDENTITAS["prodi"], IDENTITAS["kampus"]) if v)
            st.caption(detail or "Penulis Tugas Akhir")
