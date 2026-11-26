# Dashboard Respons Masyarakat terhadap Program MBG

Dashboard Streamlit untuk menyajikan hasil Tugas Akhir: distribusi respons per aspek, performa model (evaluasi 5-fold `cw_semua`), dan demo prediksi kalimat baru dengan model final IndoBERTweet multi-task.

Rencana lengkap: [rencana-dashboard.md](rencana-dashboard.md).

## Isi

| Halaman | File | Isi |
|---|---|---|
| Selamat datang | `halaman/selamat_datang.py` | Pengantar, alur penelitian, panduan tiap menu, cara memakai, daftar istilah, identitas pembuat |
| Ringkasan | `halaman/ringkasan.py` | Kartu KPI dengan sparkline, sorotan otomatis per aspek, komposisi label (bar + donat), skor model OOF 5-fold |
| Distribusi Respons | `halaman/distribusi_respons.py` | Jumlah per aspek, sentimen per aspek, sarkasme per aspek, tabel silang, tren bulanan, contoh komentar |
| Performa Model | `halaman/performa_model.py` | Metrik rata-rata ± sd, classification report OOF, confusion matrix, skor per fold, perbandingan 6 metode imbalance, contoh salah prediksi |
| Coba Model | `halaman/coba_model.py` | Prediksi satu kalimat dan unggah CSV (maks. 500 baris) |

`app.py` adalah titik masuk: mengatur navigasi (`st.navigation`, menu di atas) ke kelima halaman di folder `halaman/` dan menampilkan footer hak cipta di bawah setiap halaman. Folder ini sengaja tidak bernama `pages/` karena nama itu memicu mode multipage lama Streamlit.

Filter (media, rentang tanggal, aspek) ada di tombol **Filter** di kanan judul halaman Distribusi dan Performa, dengan ringkasan filter aktif di bawah judul. Filter tetap tersimpan saat pindah halaman. Di halaman Performa, filter hanya mengubah confusion matrix dan contoh salah prediksi; metrik utama selalu dari seluruh data.

Folder `inti/`:

- `data.py`: muat `data/` (di-cache) dan deret bulanan untuk sparkline.
- `tampilan.py`: identitas pembuat (`IDENTITAS`: nama, NIM, prodi, kampus; isian kosong tidak ditampilkan), kepala halaman dengan filter popover, judul kartu, dan footer.
- `grafik.py`: warna tetap per kelas (palet Nord), format angka Indonesia, fungsi grafik plotly.

Tema Nord terang/gelap diatur di `.streamlit/config.toml`; pengguna mengganti mode lewat menu ⋮ → Settings. Tombol **Ganti tema** di kanan atas menyalakan tema alternatif merah-hitam bergaya komik: CSS ada di `inti/tema_alternatif.css` dan hanya disisipkan saat tombol aktif; grafik plotly ikut menyesuaikan (teks putih, latar transparan) lewat `tema_alt()` di `inti/grafik.py`. CSS menargetkan kelas `.st-key-tema_alt` (pembungkus isi halaman) dan `.st-key-kartu_*`; karena itu setiap kartu dibuat dengan `kartu()` dari `inti/tampilan.py`, bukan `st.container(border=True)`. Banner tahap pengembangan bisa dimatikan dengan `TAHAP_PENGEMBANGAN = False` di file yang sama.

Tombol **Panduan** mengambang di kanan bawah setiap halaman (`tombol_panduan()` di `inti/tampilan.py`). Isinya pilihan "Mau ngapain?" (daftar `PANDUAN`): setiap tujuan berisi penjelasan singkat dan tombol ke menu yang tepat; tujuan yang menunjuk tab tertentu di halaman Performa langsung membuka tab itu. Posisi tombol diatur di `inti/dasar.css` (selalu dimuat). Maskot original `inti/maskot.svg` sedang dimatikan (`TAMPILKAN_MASKOT = False` di `inti/tampilan.py`) sampai desainnya final; jika dinyalakan, di tema alternatif maskot (versi chibi pembuat dashboard dengan syal merah, dibuat khusus untuk dashboard ini) muncul di atas tombol dan di dalam panduan. Tema alternatif juga punya efek klik, hover, dan perpindahan halaman; efek ini tidak tampil jika pengguna mengaktifkan pengaturan "kurangi animasi" di sistemnya.

Catatan pengembangan: setelah mengubah file di `inti/`, hentikan server (Ctrl+C) dan jalankan ulang `streamlit run app.py`, karena modul yang di-import tidak dimuat ulang otomatis. Layout mengikuti pola template dashboard Streamlit (`dashboard-metrics`, `dashboard-compute`) dan gaya dashboard Tremor/shadcn: judul dengan aksi di kanan, filter di popover, kartu KPI dengan sparkline, kartu berjudul dengan toolbar, dan tab untuk halaman panjang.
- `model_mtl.py`: salinan persis `LayerDrop` + `ModelMTL` dari `scripts/train_mtl_v2.py` repo TA.
- `preprocessing.py`: salinan persis `Preprocessor` dan konstanta regex dari `scripts/preprocessing_model.py` repo TA.
- `prediksi.py`: unduh model dari Hugging Face (`clashlayer/sarcasm-absa-mbg`), muat sekali per server, prediksi.

Jika kode model atau preprocessing di repo TA berubah, salin ulang ke `inti/` agar tetap sama.

## Data

Folder `data/` berisi hasil `scripts/ekspor_dashboard.py` di repo TA (lihat README repo TA bagian 3.19):

- `data_dashboard.csv`: 8.299 komentar berlabel + tanggal + prediksi out-of-fold.
- `ringkasan_model.json`: rata-rata ± sd metrik 6 run di `logs/training_kfold_v4/`.
- `hasil_per_fold.csv`, `laporan_oof.txt`: dari `logs/training_kfold_v4/cw_semua/`.

Memperbarui data: jalankan `python scripts/ekspor_dashboard.py` di repo TA, lalu salin isi `ekspor_dashboard/` ke `data/` di sini.

## Menjalankan lokal

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Model diunduh dari repo Hugging Face private, jadi butuh token. Buat file `.streamlit/secrets.toml` (sudah ada di `.gitignore`, jangan di-commit):

```toml
HF_TOKEN = "hf_..."
```

Token dibuat di https://huggingface.co/settings/tokens (tipe Read). Lalu:

```powershell
streamlit run app.py
```

Unduhan pertama ±440 MB (model final) + base model `indolem/indobertweet-base-uncased`; berikutnya memakai cache.

Uji lokal tanpa unduh: arahkan ke folder `model_final/` di repo TA (tokenizer di subfolder `tokenizer/` juga dikenali).

```powershell
$env:MODEL_DIR = "C:\path\ke\Tugas Akhir\model_final"
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)

1. Push repo ini ke GitHub (boleh private; akun gratis bisa satu app private).
2. Buka https://share.streamlit.io → **Create app** → pilih repo, branch, dan file `app.py`.
3. **Advanced settings**: Python 3.11 atau 3.12. Di kolom **Secrets** isi `HF_TOKEN = "hf_..."`.
4. Deploy. Pemuatan pertama halaman Coba Model butuh beberapa menit (unduh dan muat model).
5. Cek keempat halaman di versi online.

Batas RAM ±2,7 GB; torch CPU + model memakai ±1–1,5 GB. Jika kehabisan memori, alternatifnya Hugging Face Spaces (SDK Streamlit) dengan file yang sama dan secret `HF_TOKEN`.

## Privasi

- Data tidak memuat `source_id`, username, atau `keyword`. Mention sudah diganti `@USER`.
- Teks komentar asli tetap bisa dicari balik ke postingan aslinya, jadi app sebaiknya private atau hanya dibagikan ke dosen/penguji.
- Token hanya di `.streamlit/secrets.toml` (lokal) atau Secrets Streamlit Cloud.
