import pandas as pd
import streamlit as st

from inti import grafik as g
from inti.data import filter_sidebar, muat_data, muat_laporan, muat_per_fold, muat_ringkasan

TANPA_BAR = {"displayModeBar": False}

NAMA_RUN = {
    "tanpa_penanganan": "Tanpa penanganan",
    "cw_semua": "Class weight semua label",
    "cw_sentimen_penuh": "Class weight sentimen penuh",
    "cw_sentimen_sarkasme": "Class weight sentimen + sarkasme",
    "oversampling": "Oversampling",
    "undersampling": "Undersampling",
}
METRIK_UTAMA = {
    "aspect_f1_macro_t05": "F1 macro aspek",
    "sentimen_f1_macro_t05": "F1 macro sentimen",
    "sarcasm_f1_macro_t05": "F1 macro sarkasme",
    "sarkasme_f1_t05": "F1 kelas sarkasme",
}


def laporan_kelas(df: pd.DataFrame, label: str) -> pd.DataFrame:
    """Precision, recall, F1, dan support per kelas dari label manual vs prediksi OOF."""
    y, p = df[label], df[f"pred_{label}"]
    baris = []
    for k in g.URUTAN[label]:
        tp = ((y == k) & (p == k)).sum()
        presisi = tp / max((p == k).sum(), 1)
        recall = tp / max((y == k).sum(), 1)
        f1 = 2 * presisi * recall / (presisi + recall) if presisi + recall else 0.0
        baris.append({"Kelas": g.rapikan(k), "Precision": presisi, "Recall": recall, "F1": f1, "Support": int((y == k).sum())})
    tab = pd.DataFrame(baris)
    makro = {"Kelas": "Macro avg", "Precision": tab["Precision"].mean(), "Recall": tab["Recall"].mean(), "F1": tab["F1"].mean(), "Support": int(tab["Support"].sum())}
    akurasi = {"Kelas": "Akurasi", "Precision": None, "Recall": None, "F1": (y == p).mean(), "Support": int(len(df))}
    return pd.concat([tab, pd.DataFrame([makro, akurasi])], ignore_index=True)


def format_laporan(tab: pd.DataFrame) -> pd.DataFrame:
    hasil = tab.copy()
    for k in ("Precision", "Recall", "F1"):
        hasil[k] = hasil[k].map(lambda x: "" if pd.isna(x) else g.angka(x, 3))
    hasil["Support"] = hasil["Support"].map(g.angka)
    return hasil


st.title("Performa Model")
st.markdown(
    "Model IndoBERTweet multi-task dievaluasi dengan **stratified 5-fold**: setiap komentar diuji tepat sekali oleh model "
    "yang tidak melihatnya saat latih (prediksi *out-of-fold*). Konfigurasi terpilih memakai class weight pada ketiga label. "
    "Threshold sarkasme 0,5."
)

df_semua = muat_data()
df = filter_sidebar(df_semua)
ringkasan = muat_ringkasan()
skor = ringkasan["run"][ringkasan["run_utama"]]

st.subheader("Metrik utama")
st.caption("Angka di bagian ini selalu dihitung dari seluruh 8.299 komentar dan tidak berubah oleh filter.")
with st.container(horizontal=True):
    for kunci, judul in METRIK_UTAMA.items():
        st.metric(judul, g.angka(skor[kunci]["rata"], 3), f"± {g.angka(skor[kunci]['sd'], 3)}", delta_color="off", delta_arrow="off", border=True)

kiri, kanan = st.columns([2, 3])
with kiri.container(border=True):
    st.markdown("**Rata-rata ± sd 5 fold**")
    baris = [
        ("Aspek", "F1 macro", "aspect_f1_macro_t05"),
        ("Aspek", "Akurasi", "aspect_akurasi_t05"),
        ("Sentimen", "F1 macro", "sentimen_f1_macro_t05"),
        ("Sentimen", "Akurasi", "sentimen_akurasi_t05"),
        ("Sarkasme", "F1 macro", "sarcasm_f1_macro_t05"),
        ("Sarkasme", "Akurasi", "sarcasm_akurasi_t05"),
        ("Kelas sarkasme", "F1", "sarkasme_f1_t05"),
        ("Kelas sarkasme", "Precision", "sarkasme_presisi_t05"),
        ("Kelas sarkasme", "Recall", "sarkasme_recall_t05"),
        ("Rata-rata 3 label", "F1 macro", "rata_f1_macro_t05"),
    ]
    st.dataframe(
        pd.DataFrame([{"Label": a, "Metrik": b, "Rata-rata": g.angka(skor[k]["rata"], 4), "SD": g.angka(skor[k]["sd"], 4)} for a, b, k in baris]),
        hide_index=True,
        width="stretch",
        height="content",
    )
with kanan.container(border=True):
    st.markdown("**Classification report out-of-fold (8.299 komentar)**")
    tab_label = st.tabs([g.NAMA_LABEL[k] for k in g.URUTAN])
    for wadah, label in zip(tab_label, g.URUTAN):
        with wadah:
            st.dataframe(format_laporan(laporan_kelas(df_semua, label)), hide_index=True, width="stretch", height="content")
    with st.expander("Laporan asli (laporan_oof.txt)"):
        st.code(muat_laporan(), language=None)

st.subheader("Confusion matrix")
filter_aktif = len(df) != len(df_semua)
st.caption(
    f"Dihitung dari {g.angka(len(df))} komentar sesuai filter sidebar." if filter_aktif else "Dihitung dari seluruh komentar. Filter sidebar mengubah confusion matrix dan contoh salah prediksi."
)
normal = st.toggle("Normalisasi per baris (recall per kelas)", value=True, key="cm_normal")
kolom = st.columns([3, 2, 2])
for wadah, label in zip(kolom, g.URUTAN):
    with wadah.container(border=True):
        st.markdown(f"**{g.NAMA_LABEL[label]}**")
        tinggi = 440 if label == "aspect" else 300
        st.plotly_chart(g.confusion(df, label, f"pred_{label}", normal, tinggi=tinggi), width="stretch", config=TANPA_BAR)

st.subheader("Skor per fold")
per_fold = muat_per_fold()
kiri, kanan = st.columns([3, 2])
with kiri.container(border=True):
    st.plotly_chart(g.titik_per_fold(per_fold, METRIK_UTAMA), width="stretch", config=TANPA_BAR)
with kanan.container(border=True):
    tampil = per_fold[["fold", "epoch_terbaik", *METRIK_UTAMA]].rename(columns={"fold": "Fold", "epoch_terbaik": "Epoch terbaik", **METRIK_UTAMA})
    for k in METRIK_UTAMA.values():
        tampil[k] = tampil[k].map(lambda x: g.angka(x, 3))
    st.dataframe(tampil, hide_index=True, width="stretch", height="content")

st.subheader("Perbandingan metode penanganan imbalance")
data_run = []
for run, nama in NAMA_RUN.items():
    for kunci, judul in METRIK_UTAMA.items():
        nilai = ringkasan["run"][run][kunci]
        data_run.append({"run": nama, "metrik": judul, "rata": nilai["rata"], "sd": nilai["sd"]})
data_run = pd.DataFrame(data_run)
with st.container(border=True):
    st.plotly_chart(g.perbandingan_run(data_run), width="stretch", config=TANPA_BAR)
    tabel = data_run.assign(nilai=[f"{g.angka(r, 3)} ± {g.angka(s, 3)}" for r, s in zip(data_run["rata"], data_run["sd"])])
    tabel = tabel.pivot(index="run", columns="metrik", values="nilai").reindex(index=list(NAMA_RUN.values()), columns=list(METRIK_UTAMA.values()))
    tabel.index.name = "Metode"
    st.dataframe(tabel, width="stretch")
    st.caption(
        "Selisih skor antar-metode umumnya lebih kecil dari simpangan baku antar-fold (garis error), "
        "sehingga perbedaan antar-metode berada di dalam variasi antar-fold. Pengecualian: undersampling "
        "memberi F1 macro sentimen sekitar 0,02 lebih rendah dari metode lain."
    )

st.subheader("Contoh salah prediksi")
st.caption("Prediksi berasal dari model fold yang tidak melihat komentar tersebut saat latih. Contoh ini membantu melihat ketergantungan model pada kata kunci atau kata pujian.")
a, b, c = st.columns([1, 1, 1], vertical_alignment="bottom")
label = a.selectbox("Label", list(g.URUTAN), format_func=lambda k: g.NAMA_LABEL[k], key="salah_label")
salah = df[df[label] != df[f"pred_{label}"]]
asli = b.selectbox("Label manual", ["semua"] + g.URUTAN[label], format_func=lambda x: "Semua" if x == "semua" else g.rapikan(x), key=f"salah_asli_{label}")
tebak = c.selectbox("Prediksi model", ["semua"] + g.URUTAN[label], format_func=lambda x: "Semua" if x == "semua" else g.rapikan(x), key=f"salah_pred_{label}")
if asli != "semua":
    salah = salah[salah[label] == asli]
if tebak != "semua":
    salah = salah[salah[f"pred_{label}"] == tebak]
st.caption(f"{g.angka(len(salah))} komentar salah prediksi; ditampilkan maksimal 50 (acak, tetap).")
if not salah.empty:
    contoh = salah.sample(min(50, len(salah)), random_state=42)
    tampil = pd.DataFrame(
        {
            "Komentar": contoh["text"],
            "Media": contoh["media"],
            "Label manual": contoh[label].map(g.rapikan),
            "Prediksi": contoh[f"pred_{label}"].map(g.rapikan),
            "Prob. sarkasme": contoh["prob_sarkasme"],
        }
    )
    st.dataframe(
        tampil,
        hide_index=True,
        width="stretch",
        row_height=60,
        column_config={
            "Komentar": st.column_config.TextColumn(width="large"),
            "Prob. sarkasme": st.column_config.ProgressColumn(min_value=0.0, max_value=1.0, format="percent"),
        },
    )
