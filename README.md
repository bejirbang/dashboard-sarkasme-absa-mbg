# Dashboard Respons Masyarakat terhadap Program MBG

Dashboard Streamlit untuk menyajikan hasil Tugas Akhir: distribusi respons per aspek, performa model (evaluasi 5-fold `cw_semua`), dan demo prediksi kalimat baru dengan model final IndoBERTweet multi-task.

Rencana lengkap: [rencana-dashboard.md](rencana-dashboard.md).

## Isi

| Halaman | File | Isi |
|---|---|---|
| Ringkasan | `halaman/ringkasan.py` | Kartu angka, distribusi aspek/sentimen/sarkasme, skor model OOF 5-fold |
| Distribusi Respons | `halaman/distribusi_respons.py` | Jumlah per aspek, sentimen per aspek, sarkasme per aspek, tabel silang, tren bulanan, contoh komentar |
| Performa Model | `halaman/performa_model.py` | Metrik rata-rata ± sd, classification report OOF, confusion matrix, skor per fold, perbandingan 6 metode imbalance, contoh salah prediksi |
| Coba Model | `halaman/coba_model.py` | Prediksi satu kalimat dan unggah CSV (maks. 500 baris) |

`app.py` adalah titik masuk: mengatur navigasi (`st.navigation`, menu di atas) ke keempat halaman di folder `halaman/`. Folder ini sengaja tidak bernama `pages/` karena nama itu memicu mode multipage lama Streamlit.

Filter sidebar (media, rentang tanggal, aspek) berlaku di halaman Distribusi dan Performa, dan tetap tersimpan saat pindah halaman. Di halaman Performa, filter hanya mengubah confusion matrix dan contoh salah prediksi; metrik utama selalu dari seluruh data.

Folder `inti/`:

- `data.py`: muat `data/` dan filter sidebar bersama.
- `grafik.py`: warna tetap per kelas, format angka Indonesia, fungsi grafik plotly.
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
