from pathlib import Path

import pandas as pd
import streamlit as st

from inti.grafik import URUTAN, angka, rapikan

# False jika dashboard sudah final: banner dan badge tahap pengembangan hilang.
TAHAP_PENGEMBANGAN = True

# Isian kosong tidak ditampilkan.
IDENTITAS = {
    "nama": "Christian Toga Raja Pasaribu",
    "nim": "",
    "prodi": "",
    "kampus": "",
    "tahun": 2026,
}
JUDUL_PENELITIAN = "Analisis Sentimen Berbasis Aspek dan Deteksi Sarkasme pada Respons Masyarakat terhadap Program Makan Bergizi Gratis"
MEDIA = ["X", "TikTok", "Threads"]


def _simpan(kunci: str):
    st.session_state[f"simpan_{kunci}"] = st.session_state[kunci]


def _filter_popover(df: pd.DataFrame) -> pd.DataFrame:
    awal, akhir = df["tanggal"].min().date(), df["tanggal"].max().date()
    bawaan = {"f_media": MEDIA, "f_tanggal": (awal, akhir), "f_aspek": URUTAN["aspect"]}
    for kunci, nilai in bawaan.items():
        st.session_state.setdefault(f"simpan_{kunci}", nilai)
        st.session_state[kunci] = st.session_state[f"simpan_{kunci}"]

    def atur_ulang():
        for kunci, nilai in bawaan.items():
            st.session_state[kunci] = nilai
            st.session_state[f"simpan_{kunci}"] = nilai

    aktif = sum(
        [
            set(st.session_state["f_media"]) not in (set(), set(MEDIA)),
            tuple(st.session_state["f_tanggal"]) != (awal, akhir),
            set(st.session_state["f_aspek"]) not in (set(), set(URUTAN["aspect"])),
        ]
    )
    label = f"Filter · {aktif}" if aktif else "Filter"
    with st.popover(label, icon=":material/tune:", type="primary" if aktif else "secondary"):
        st.multiselect("Media", MEDIA, key="f_media", on_change=_simpan, args=("f_media",), placeholder="Semua media")
        st.date_input("Rentang tanggal", min_value=awal, max_value=akhir, key="f_tanggal", format="DD/MM/YYYY", on_change=_simpan, args=("f_tanggal",))
        st.multiselect("Aspek", URUTAN["aspect"], format_func=rapikan, key="f_aspek", on_change=_simpan, args=("f_aspek",), placeholder="Semua aspek")
        st.button("Atur ulang filter", on_click=atur_ulang, icon=":material/restart_alt:", width="stretch", key="f_reset", disabled=not aktif)

    media = st.session_state["f_media"] or MEDIA
    aspek = st.session_state["f_aspek"] or URUTAN["aspect"]
    rentang = st.session_state["f_tanggal"]
    mulai, selesai = rentang if isinstance(rentang, (tuple, list)) and len(rentang) == 2 else (awal, akhir)
    return df[
        df["media"].isin(media)
        & df["tanggal"].between(pd.Timestamp(mulai), pd.Timestamp(selesai))
        & df["aspect"].isin(aspek)
    ]


def _chip_filter(df_semua: pd.DataFrame, df: pd.DataFrame):
    awal, akhir = df_semua["tanggal"].min().date(), df_semua["tanggal"].max().date()
    media = st.session_state.get("f_media") or MEDIA
    aspek = st.session_state.get("f_aspek") or URUTAN["aspect"]
    rentang = st.session_state.get("f_tanggal", (awal, akhir))
    chip = [f":blue-badge[:material/database: {angka(len(df))} dari {angka(len(df_semua))} komentar]"]
    chip.append(f":gray-badge[:material/public: {', '.join(media) if len(media) < len(MEDIA) else 'Semua media'}]")
    if isinstance(rentang, (tuple, list)) and len(rentang) == 2:
        chip.append(f":gray-badge[:material/date_range: {rentang[0]:%d/%m/%Y} – {rentang[1]:%d/%m/%Y}]")
    teks_aspek = ", ".join(rapikan(a) for a in aspek) if len(aspek) < len(URUTAN["aspect"]) else "Semua aspek"
    chip.append(f":gray-badge[:material/category: {teks_aspek}]")
    st.markdown(" ".join(chip))


def kepala_halaman(judul: str, ikon: str, deskripsi: str, df: pd.DataFrame | None = None) -> pd.DataFrame | None:
    hasil = None
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.title(judul, icon=ikon)
        if df is not None:
            hasil = _filter_popover(df)
    st.caption(deskripsi)
    if df is not None:
        _chip_filter(df, hasil)
    return hasil


def _tutup_banner():
    st.session_state["banner_ditutup"] = True


def banner_pengembangan():
    if not TAHAP_PENGEMBANGAN or st.session_state.get("banner_ditutup"):
        return
    with st.container(horizontal=True, vertical_alignment="center", gap="small", width="stretch"):
        st.warning(
            "Dashboard ini masih dalam **tahap pengembangan**. Tampilan belum final, "
            "jadi mungkin masih ada bagian yang belum sesuai.",
            icon=":material/construction:",
        )
        st.button(
            "Tutup",
            icon=":material/close:",
            type="tertiary",
            on_click=_tutup_banner,
            key="tutup_banner",
            help="Sembunyikan pemberitahuan ini sampai halaman dimuat ulang.",
        )


def judul_kartu(teks: str, ikon: str | None = None):
    st.markdown(f"**{ikon + ' ' if ikon else ''}{teks}**")


def footer():
    st.space("large")
    st.divider()
    detail = " · ".join(v for v in (IDENTITAS["nim"], IDENTITAS["prodi"], IDENTITAS["kampus"]) if v)
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        versi = " · Versi pengembangan" if TAHAP_PENGEMBANGAN else ""
        st.caption(f"© {IDENTITAS['tahun']} **{IDENTITAS['nama']}**{' · ' + detail if detail else ''} · Tugas Akhir{versi}. Hak cipta dilindungi.")
        st.caption(f":material/code: Dibuat dengan Streamlit · Model IndoBERTweet multi-task")


def mulai_halaman():
    st.session_state["_n_kartu"] = 0


# Key otomatis (kartu_1, kartu_2, ...) menjadi target CSS .st-key-kartu_* di file tema.
def kartu(induk=None, **kwargs):
    st.session_state["_n_kartu"] = st.session_state.get("_n_kartu", 0) + 1
    wadah = induk if induk is not None else st
    return wadah.container(border=True, key=f"kartu_{st.session_state['_n_kartu']}", **kwargs)


# Tema merah (gaya Persona 5) adalah bawaan; tema biru (gaya Persona 3 Reload) pilihan.
TEMA = {
    "merah": (":material/local_fire_department: Merah", "tema_p5.css"),
    "biru": (":material/water_drop: Biru", "tema_p3r.css"),
}
TEMA_BAWAAN = "merah"


# Dibaca dari kunci simpanan, bukan kunci widget, agar tetap benar saat st.switch_page.
def tema_aktif() -> str:
    return st.session_state.get("simpan_tema") or TEMA_BAWAAN


def pasang_tema():
    folder = Path(__file__).resolve().parent
    st.html(FILE_CSS_DASAR.read_text(encoding="utf-8"))
    st.html((folder / TEMA[tema_aktif()][1]).read_text(encoding="utf-8"))
    # Transisi antar menu dan efek klik. Skrip milik sendiri (tanpa input pengguna); tema ikut
    # disisipkan agar skrip dijalankan ulang saat tema berganti.
    with st.container(key="efek"):
        skrip = (folder / "efek.js").read_text(encoding="utf-8").replace("__TEMA__", tema_aktif())
        st.html(f"<script>{skrip}</script>", unsafe_allow_javascript=True)


def baris_atas():
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        banner_pengembangan()
        st.session_state["tema"] = tema_aktif()
        st.segmented_control(
            "Tema",
            list(TEMA),
            format_func=lambda k: TEMA[k][0],
            key="tema",
            required=True,
            on_change=_simpan,
            args=("tema",),
            label_visibility="collapsed",
        )


FILE_CSS_DASAR = Path(__file__).resolve().parent / "dasar.css"
FILE_MASKOT = Path(__file__).resolve().parent / "maskot.svg"
# True untuk menampilkan maskot di panduan (hanya di tema merah).
TAMPILKAN_MASKOT = False

# (pertanyaan, jawaban, halaman tujuan atau None, label tombol[, tab yang dibuka di halaman Performa])
PANDUAN = [
    ("Melihat gambaran singkat penelitian", "Halaman **Ringkasan** merangkum jumlah data, komposisi label, aspek yang menonjol, dan skor model dalam satu layar.", "halaman/ringkasan.py", "Buka ringkasan"),
    ("Mengetahui aspek yang paling banyak dibahas", "Di **Distribusi respons**, lihat kartu *Jumlah komentar per aspek*. Kartu sorotan di **Ringkasan** juga menyebut aspek terbanyak.", "halaman/distribusi_respons.py", "Buka distribusi respons"),
    ("Melihat sentimen dan sarkasme tiap aspek", "Di **Distribusi respons** ada grafik *Sentimen per aspek*, *Proporsi sarkasme per aspek*, dan tabel silang. Gunakan tombol **Filter** untuk memilih media, tanggal, atau aspek.", "halaman/distribusi_respons.py", "Buka distribusi respons"),
    ("Membaca contoh komentar asli", "Di bagian paling bawah **Distribusi respons**, pilih aspek, sentimen, dan sarkasme. Tekan *Acak ulang* untuk contoh lain.", "halaman/distribusi_respons.py", "Buka contoh komentar"),
    ("Mengetahui seberapa akurat model", "Halaman **Performa model** menampilkan F1 macro tiap label (rata-rata ± sd 5 fold), classification report, confusion matrix, dan skor per fold.", "halaman/performa_model.py", "Buka performa model"),
    ("Melihat komentar yang salah diprediksi", "Di **Performa model**, buka tab *Salah prediksi*, lalu pilih label serta kombinasi label manual dan prediksi.", "halaman/performa_model.py", "Buka tab salah prediksi", ":material/error_outline: Salah prediksi"),
    ("Membandingkan metode penanganan imbalance", "Di **Performa model**, buka tab *Metode imbalance* untuk melihat skor enam metode beserta simpangan bakunya.", "halaman/performa_model.py", "Buka tab metode imbalance", ":material/compare_arrows: Metode imbalance"),
    ("Mencoba model dengan kalimat sendiri", "Di **Coba model**, tulis komentar atau pilih salah satu contoh, lalu tekan *Prediksi*.", "halaman/coba_model.py", "Buka coba model"),
    ("Memprediksi banyak komentar dari file CSV", "Di bagian bawah **Coba model**, unggah CSV berkolom `text` (maks. 500 baris), tekan *Prediksi semua baris*, lalu unduh hasilnya.", "halaman/coba_model.py", "Buka coba model"),
    ("Memahami istilah (F1 macro, OOF, fold, threshold)", "Daftar istilah dan arti tiap aspek ada di halaman **Selamat datang**, bagian *Istilah*.", "halaman/selamat_datang.py", "Buka daftar istilah"),
    ("Mengetahui asal data dan alur penelitian", "Bagian *Alur penelitian* di halaman **Selamat datang** menjelaskan pengumpulan data, pelabelan, pelatihan model, dan evaluasi.", "halaman/selamat_datang.py", "Buka alur penelitian"),
    ("Mengganti tema tampilan", "Pilih **Merah** (bawaan) atau **Biru** di tombol tema kanan atas halaman. Pilihan tetap tersimpan saat pindah halaman.", None, None),
]


def _isi_panduan():
    if TAMPILKAN_MASKOT and tema_aktif() == "merah":
        with st.container(horizontal=True, vertical_alignment="center", gap="small", key="panduan_kepala"):
            st.image(str(FILE_MASKOT), width=104)
            st.markdown("**Yo! Mau ngapain hari ini?**  \nPilih tujuanmu, nanti kuantar ke menunya.")
    else:
        st.markdown("**:material/explore: Panduan**")
        st.caption("Pilih yang ingin kamu lakukan, nanti diarahkan ke menu yang tepat.")

    pilih = st.selectbox(
        "Mau ngapain?",
        range(len(PANDUAN)),
        format_func=lambda i: PANDUAN[i][0],
        index=None,
        placeholder="Pilih tujuan…",
        key="panduan_pilih",
    )
    if pilih is not None:
        _, jawaban, halaman, label, *tab = PANDUAN[pilih]
        st.markdown(jawaban)
        if halaman and tab:
            # st.button (bukan page_link) agar tab tujuan bisa diset sebelum pindah halaman.
            if st.button(label, icon=":material/arrow_forward:", width="stretch", key="panduan_buka"):
                st.session_state["tab_tujuan"] = tab[0]
                st.switch_page(halaman)
        elif halaman:
            st.page_link(halaman, label=label, icon=":material/arrow_forward:", width="stretch")

    st.caption("Atau langsung ke menu:")
    with st.container(horizontal=True, gap="xsmall"):
        for halaman, ikon, nama in (
            ("halaman/selamat_datang.py", ":material/waving_hand:", "Selamat datang"),
            ("halaman/ringkasan.py", ":material/dashboard:", "Ringkasan"),
            ("halaman/distribusi_respons.py", ":material/bar_chart:", "Distribusi"),
            ("halaman/performa_model.py", ":material/analytics:", "Performa"),
            ("halaman/coba_model.py", ":material/edit_note:", "Coba model"),
        ):
            st.page_link(halaman, label=nama, icon=ikon)


def tombol_panduan():
    with st.container(key="panduan", width="content"):
        if TAMPILKAN_MASKOT and tema_aktif() == "merah":
            with st.container(horizontal=True, vertical_alignment="bottom", gap="xsmall", key="panduan_maskot", width="content"):
                st.markdown("**Butuh panduan?**")
                st.image(str(FILE_MASKOT), width=128)
        with st.popover("Panduan", icon=":material/help:", type="primary", key="panduan_tombol"):
            _isi_panduan()
