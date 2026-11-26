import pandas as pd
import streamlit as st

from inti import grafik as g
from inti.data import muat_data, muat_laporan, muat_per_fold, muat_ringkasan
from inti.tampilan import judul_kartu, kartu, kepala_halaman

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
IKON = [":material/category:", ":material/sentiment_satisfied:", ":material/theater_comedy:", ":material/target:"]


def laporan_kelas(df: pd.DataFrame, label: str) -> pd.DataFrame:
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


df_semua = muat_data()
df = kepala_halaman(
    "Performa model",
    ":material/analytics:",
    "IndoBERTweet multi-task dievaluasi dengan stratified 5-fold: setiap komentar diuji tepat sekali oleh model yang tidak "
    "melihatnya saat latih (prediksi out-of-fold). Konfigurasi terpilih: class weight pada ketiga label, threshold sarkasme 0,5. "
    "Filter hanya mengubah confusion matrix dan contoh salah prediksi.",
    df_semua,
)
ringkasan = muat_ringkasan()
skor = ringkasan["run"][ringkasan["run_utama"]]

with st.grid(4, gap="medium", min_column_width=180):
    for (kunci, judul), ikon in zip(METRIK_UTAMA.items(), IKON):
        st.metric(
            judul,
            g.angka(skor[kunci]["rata"], 3),
            f"± {g.angka(skor[kunci]['sd'], 3)}",
            delta_color="off",
            delta_arrow="off",
            icon=ikon,
            border=True,
            help="Rata-rata ± simpangan baku 5 fold, dari seluruh 8.299 komentar (tidak terpengaruh filter).",
        )

st.space("small")
tab_metrik, tab_cm, tab_fold, tab_imbalance, tab_salah = st.tabs(
    [
        ":material/fact_check: Metrik & laporan",
        ":material/grid_on: Confusion matrix",
        ":material/scatter_plot: Skor per fold",
        ":material/compare_arrows: Metode imbalance",
        ":material/error_outline: Salah prediksi",
    ],
    key="tab_performa",
    default=st.session_state.pop("tab_tujuan", None),
)

with tab_metrik:
    kiri, kanan = st.columns([2, 3], gap="medium")
    with kartu(induk=kiri, height="stretch"):
        judul_kartu("Rata-rata ± sd 5 fold", ":material/functions:")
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
        st.table(
            pd.DataFrame([{"Label": a, "Metrik": b, "Rata-rata": g.angka(skor[k]["rata"], 4), "SD": g.angka(skor[k]["sd"], 4)} for a, b, k in baris]),
            hide_index=True,
            alt="Rata-rata dan simpangan baku metrik 5 fold",
        )
    with kartu(induk=kanan, height="stretch"):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            judul_kartu("Classification report out-of-fold", ":material/fact_check:")
            label_lap = st.segmented_control(
                "Label laporan", list(g.URUTAN), format_func=lambda k: g.NAMA_LABEL[k], default="aspect", key="label_laporan", label_visibility="collapsed", required=True
            )
        st.table(format_laporan(laporan_kelas(df_semua, label_lap)), hide_index=True, alt=f"Classification report {g.NAMA_LABEL[label_lap].lower()}")
        st.caption("Dihitung dari seluruh 8.299 prediksi out-of-fold.")
        with st.expander("Laporan asli (laporan_oof.txt)", icon=":material/description:"):
            st.code(muat_laporan(), language=None)

with tab_cm:
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.caption(
            f"Dihitung dari {g.angka(len(df))} komentar sesuai filter. Baris = label manual, kolom = prediksi model."
            if len(df) != len(df_semua)
            else "Dihitung dari seluruh komentar. Baris = label manual, kolom = prediksi model."
        )
        normal = st.toggle("Normalisasi per baris", value=True, key="cm_normal", help="Setiap baris dijumlahkan menjadi 100%, sehingga diagonal = recall tiap kelas.")
    kolom = st.columns([3, 2, 2], gap="medium")
    for wadah, label in zip(kolom, g.URUTAN):
        with kartu(induk=wadah, height="stretch"):
            judul_kartu(g.NAMA_LABEL[label])
            tinggi = 440 if label == "aspect" else 300
            st.plotly_chart(g.confusion(df, label, f"pred_{label}", normal, tinggi=tinggi), config=TANPA_BAR, alt=f"Confusion matrix {g.NAMA_LABEL[label].lower()}")

with tab_fold:
    per_fold = muat_per_fold()
    kiri, kanan = st.columns([3, 2], gap="medium")
    with kartu(induk=kiri, height="stretch"):
        judul_kartu("Sebaran skor tiap fold", ":material/scatter_plot:")
        st.plotly_chart(g.titik_per_fold(per_fold, METRIK_UTAMA), config=TANPA_BAR, alt="Skor tiap fold untuk empat metrik utama")
    with kartu(induk=kanan, height="stretch"):
        judul_kartu("Tabel skor per fold", ":material/table:")
        tampil = per_fold[["fold", "epoch_terbaik", *METRIK_UTAMA]].rename(columns={"fold": "Fold", "epoch_terbaik": "Epoch terbaik", **METRIK_UTAMA})
        for k in METRIK_UTAMA.values():
            tampil[k] = tampil[k].map(lambda x: g.angka(x, 3))
        st.table(tampil, hide_index=True, alt="Tabel skor per fold")
        st.caption("Titik = satu fold; garis tebal = rata-rata 5 fold. Sebaran titik menunjukkan variasi antar-fold.")

with tab_imbalance:
    data_run = pd.DataFrame(
        [
            {"run": nama, "metrik": judul, "rata": ringkasan["run"][run][kunci]["rata"], "sd": ringkasan["run"][run][kunci]["sd"]}
            for run, nama in NAMA_RUN.items()
            for kunci, judul in METRIK_UTAMA.items()
        ]
    )
    with kartu():
        judul_kartu("Skor enam metode penanganan imbalance", ":material/compare_arrows:")
        st.plotly_chart(g.perbandingan_run(data_run), config=TANPA_BAR, alt="Perbandingan skor enam metode penanganan imbalance")
        st.caption(
            "Selisih skor antar-metode umumnya lebih kecil dari simpangan baku antar-fold (garis error), "
            "sehingga perbedaan antar-metode berada di dalam variasi antar-fold. Pengecualian: undersampling "
            "memberi F1 macro sentimen sekitar 0,02 lebih rendah dari metode lain."
        )
    with kartu():
        judul_kartu("Tabel rata-rata ± sd", ":material/table:")
        tabel = data_run.assign(nilai=[f"{g.angka(r, 3)} ± {g.angka(s, 3)}" for r, s in zip(data_run["rata"], data_run["sd"])])
        tabel = tabel.pivot(index="run", columns="metrik", values="nilai").reindex(index=list(NAMA_RUN.values()), columns=list(METRIK_UTAMA.values()))
        tabel.index.name = "Metode"
        st.table(tabel, alt="Tabel perbandingan metode penanganan imbalance")

with tab_salah:
    st.caption(
        "Prediksi berasal dari model fold yang tidak melihat komentar tersebut saat latih. "
        "Contoh ini membantu melihat ketergantungan model pada kata kunci atau kata pujian."
    )
    with st.container(horizontal=True, vertical_alignment="bottom"):
        label = st.segmented_control("Label", list(g.URUTAN), format_func=lambda k: g.NAMA_LABEL[k], default="aspect", key="salah_label", required=True)
        asli = st.selectbox("Label manual", ["semua"] + g.URUTAN[label], format_func=lambda x: "Semua" if x == "semua" else g.rapikan(x), key=f"salah_asli_{label}")
        tebak = st.selectbox("Prediksi model", ["semua"] + g.URUTAN[label], format_func=lambda x: "Semua" if x == "semua" else g.rapikan(x), key=f"salah_pred_{label}")
    salah = df[df[label] != df[f"pred_{label}"]]
    if asli != "semua":
        salah = salah[salah[label] == asli]
    if tebak != "semua":
        salah = salah[salah[f"pred_{label}"] == tebak]
    st.caption(f"{g.angka(len(salah))} komentar salah prediksi; ditampilkan maksimal 50 (acak, tetap).")
    if not salah.empty:
        contoh = salah.sample(min(50, len(salah)), random_state=42)
        st.dataframe(
            pd.DataFrame(
                {
                    "Komentar": contoh["text"],
                    "Media": contoh["media"],
                    "Label manual": contoh[label].map(g.rapikan),
                    "Prediksi": contoh[f"pred_{label}"].map(g.rapikan),
                    "Prob. sarkasme": contoh["prob_sarkasme"],
                }
            ),
            hide_index=True,
            row_height=64,
            column_config={
                "Komentar": st.column_config.TextColumn(width="large"),
                "Prob. sarkasme": st.column_config.ProgressColumn(min_value=0.0, max_value=1.0, format="percent"),
            },
            alt="Contoh komentar yang salah diprediksi",
        )
