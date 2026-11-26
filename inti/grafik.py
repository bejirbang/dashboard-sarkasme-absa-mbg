"""Warna, label, dan fungsi grafik plotly yang dipakai bersama di semua halaman."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

URUTAN = {
    "aspect": ["anggaran", "gizi", "keamanan_pangan", "kualitas_makanan", "pelaksanaan", "umum"],
    "sentimen": ["negatif", "netral", "positif"],
    "sarcasm": ["sarkasme", "tidak_sarkasme"],
}

NAMA_LABEL = {"aspect": "Aspek", "sentimen": "Sentimen", "sarcasm": "Sarkasme"}

WARNA = {
    "negatif": "#d9777a",
    "netral": "#a3a8b0",
    "positif": "#6fb38a",
    "sarkasme": "#d08a2e",
    "tidak_sarkasme": "#c9ced6",
    "anggaran": "#5b8db8",
    "gizi": "#7fb069",
    "keamanan_pangan": "#c97b63",
    "kualitas_makanan": "#e0b04f",
    "pelaksanaan": "#8c7bb8",
    "umum": "#6fa8a4",
}

WARNA_AKSEN = "#d08a2e"
WARNA_UTAMA = "#3d6f99"


def rapikan(nilai: str) -> str:
    """'keamanan_pangan' -> 'Keamanan pangan', 'tidak_sarkasme' -> 'Tidak sarkasme'."""
    teks = str(nilai).replace("_", " ")
    return teks[:1].upper() + teks[1:]


def angka(x: float, desimal: int = 0) -> str:
    """Format angka Indonesia: titik ribuan, koma desimal."""
    teks = f"{x:,.{desimal}f}"
    return teks.replace(",", "\0").replace(".", ",").replace("\0", ".")


def persen(x: float, desimal: int = 1) -> str:
    return f"{angka(x * 100, desimal)}%"


def peta_warna(label: str) -> dict:
    return {rapikan(k): WARNA[k] for k in URUTAN[label]}


def urutan_rapi(label: str) -> list:
    return [rapikan(k) for k in URUTAN[label]]


def _gaya(fig: go.Figure, tinggi: int = 360, legenda: bool = True) -> go.Figure:
    fig.update_layout(
        height=tinggi,
        margin=dict(l=10, r=10, t=30, b=10),
        separators=",.",
        showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text=""),
        font=dict(size=13),
    )
    return fig


def bar_jumlah(df: pd.DataFrame, label: str, tinggi: int = 320, horizontal: bool = True, urut: bool = True) -> go.Figure:
    """Bar jumlah komentar per kelas, satu warna per kelas."""
    hit = df[label].value_counts().reindex(URUTAN[label], fill_value=0)
    if urut:
        hit = hit.sort_values(ascending=horizontal)
    data = pd.DataFrame({"kelas": [rapikan(k) for k in hit.index], "jumlah": hit.values})
    data["persen"] = data["jumlah"] / max(data["jumlah"].sum(), 1)
    data["teks"] = [f"{angka(j)} ({persen(p)})" for j, p in zip(data["jumlah"], data["persen"])]
    sumbu = dict(x="jumlah", y="kelas") if horizontal else dict(x="kelas", y="jumlah")
    fig = px.bar(data, **sumbu, color="kelas", color_discrete_map=peta_warna(label), text="teks", orientation="h" if horizontal else "v")
    fig.update_traces(textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{x:,}<extra></extra>" if horizontal else "%{x}: %{y:,}<extra></extra>")
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=None)
    if horizontal:
        fig.update_xaxes(range=[0, data["jumlah"].max() * 1.3 if len(data) else 1])
    else:
        fig.update_yaxes(range=[0, data["jumlah"].max() * 1.25 if len(data) else 1])
    return _gaya(fig, tinggi, legenda=False)


def bar_bertumpuk(df: pd.DataFrame, baris: str, warna: str, mode: str = "persen", tinggi: int = 380) -> go.Figure:
    """Stacked bar horizontal: tiap baris = kelas `baris`, segmen = kelas `warna`."""
    tab = pd.crosstab(df[baris], df[warna]).reindex(index=URUTAN[baris], columns=URUTAN[warna], fill_value=0)
    tab = tab.loc[tab.sum(axis=1) > 0]
    total = tab.sum(axis=1)
    fig = go.Figure()
    for kelas in URUTAN[warna]:
        jumlah = tab[kelas]
        porsi = jumlah / total
        nilai = porsi if mode == "persen" else jumlah
        teks = [persen(p, 0) if p >= 0.06 else "" for p in porsi] if mode == "persen" else [angka(j) if p >= 0.06 else "" for j, p in zip(jumlah, porsi)]
        fig.add_bar(
            y=[rapikan(i) for i in tab.index],
            x=nilai,
            name=rapikan(kelas),
            orientation="h",
            marker_color=WARNA[kelas],
            text=teks,
            textposition="inside",
            insidetextanchor="middle",
            customdata=list(zip([angka(j) for j in jumlah], [persen(p) for p in porsi])),
            hovertemplate="%{y} · " + rapikan(kelas) + ": %{customdata[0]} (%{customdata[1]})<extra></extra>",
        )
    fig.update_layout(barmode="stack")
    fig.update_yaxes(autorange="reversed")
    if mode == "persen":
        fig.update_xaxes(tickformat=".0%", range=[0, 1])
    return _gaya(fig, tinggi)


def bar_proporsi(df: pd.DataFrame, baris: str, kolom: str, kelas: str, tinggi: int = 340) -> go.Figure:
    """Proporsi satu kelas (mis. sarkasme) di tiap kelas `baris`."""
    grup = df.groupby(baris)[kolom].agg(lambda s: (s == kelas).mean()).reindex(URUTAN[baris]).dropna()
    jumlah = df.groupby(baris)[kolom].agg(lambda s: (s == kelas).sum()).reindex(grup.index)
    grup = grup.sort_values()
    jumlah = jumlah.reindex(grup.index)
    fig = go.Figure(
        go.Bar(
            y=[rapikan(i) for i in grup.index],
            x=grup.values,
            orientation="h",
            marker_color=WARNA[kelas],
            text=[f"{persen(p)} ({angka(j)})" for p, j in zip(grup.values, jumlah.values)],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: %{x:.1%}<extra></extra>",
        )
    )
    fig.update_xaxes(tickformat=".0%", range=[0, max(grup.max() * 1.35, 0.05) if len(grup) else 1])
    return _gaya(fig, tinggi, legenda=False)


def tren_bulanan(df: pd.DataFrame, warna: str, tinggi: int = 380) -> go.Figure:
    """Jumlah komentar per bulan, ditumpuk menurut kelas `warna`."""
    data = df.assign(bulan=df["tanggal"].dt.to_period("M").dt.to_timestamp())
    tab = pd.crosstab(data["bulan"], data[warna]).reindex(columns=URUTAN[warna], fill_value=0)
    if len(tab):
        semua = pd.date_range(tab.index.min(), tab.index.max(), freq="MS")
        tab = tab.reindex(semua, fill_value=0)
    fig = go.Figure()
    for kelas in URUTAN[warna]:
        fig.add_bar(x=tab.index, y=tab[kelas], name=rapikan(kelas), marker_color=WARNA[kelas], hovertemplate="%{x|%b %Y} · " + rapikan(kelas) + ": %{y:,}<extra></extra>")
    fig.update_layout(barmode="stack", bargap=0.15)
    fig.update_xaxes(dtick="M2", tickformat="%b\n%Y")
    return _gaya(fig, tinggi)


def confusion(df: pd.DataFrame, label: str, prediksi: str, normal: bool, tinggi: int = 420) -> go.Figure:
    """Confusion matrix: baris = label manual, kolom = prediksi model."""
    kelas = URUTAN[label]
    tab = pd.crosstab(df[label], df[prediksi]).reindex(index=kelas, columns=kelas, fill_value=0)
    porsi = tab.div(tab.sum(axis=1).replace(0, 1), axis=0)
    nilai = porsi if normal else tab
    teks = [[persen(porsi.iat[i, j]) if normal else angka(tab.iat[i, j]) for j in range(len(kelas))] for i in range(len(kelas))]
    nama = [rapikan(k) for k in kelas]
    fig = go.Figure(
        go.Heatmap(
            z=nilai.values,
            x=nama,
            y=nama,
            text=teks,
            texttemplate="%{text}",
            colorscale=[[0, "#f4f6f9"], [1, WARNA_UTAMA]],
            showscale=False,
            customdata=tab.values,
            hovertemplate="Label: %{y}<br>Prediksi: %{x}<br>Jumlah: %{customdata:,}<extra></extra>",
        )
    )
    fig.update_xaxes(title="Prediksi model", side="bottom")
    fig.update_yaxes(title="Label manual", autorange="reversed")
    return _gaya(fig, tinggi, legenda=False)


def titik_per_fold(per_fold: pd.DataFrame, kolom: dict, tinggi: int = 360) -> go.Figure:
    """Skor tiap fold untuk beberapa metrik; satu titik per fold, garis = rata-rata."""
    fig = go.Figure()
    nama = list(kolom.values())
    for i, (k, judul) in enumerate(kolom.items()):
        fig.add_scatter(
            x=[judul] * len(per_fold),
            y=per_fold[k],
            mode="markers",
            marker=dict(size=11, color=WARNA_UTAMA, opacity=0.75),
            text=[f"Fold {f}" for f in per_fold["fold"]],
            hovertemplate="%{text}: %{y:.3f}<extra></extra>",
            showlegend=False,
        )
        rata = per_fold[k].mean()
        fig.add_shape(type="line", x0=i - 0.3, x1=i + 0.3, y0=rata, y1=rata, line=dict(color=WARNA_AKSEN, width=3))
    fig.add_scatter(x=[None], y=[None], mode="lines", line=dict(color=WARNA_AKSEN, width=3), name="Rata-rata 5 fold")
    fig.update_xaxes(categoryorder="array", categoryarray=nama)
    fig.update_yaxes(title="Skor", tickformat=".2f")
    return _gaya(fig, tinggi)


def perbandingan_run(tabel: pd.DataFrame, tinggi: int = 420) -> go.Figure:
    """Grouped bar dengan error bar sd. `tabel` berkolom run, metrik, rata, sd."""
    fig = go.Figure()
    palet = ["#a3a8b0", WARNA_UTAMA, "#6fa8a4", "#8c7bb8", "#e0b04f", "#c97b63"]
    for warna, (run, bagian) in zip(palet, tabel.groupby("run", sort=False)):
        fig.add_bar(
            x=bagian["metrik"],
            y=bagian["rata"],
            name=run,
            marker_color=warna,
            error_y=dict(type="data", array=bagian["sd"], thickness=1.2, width=4, color="#555"),
            customdata=bagian["sd"],
            hovertemplate=run + " · %{x}: %{y:.3f} ± %{customdata:.3f}<extra></extra>",
        )
    fig.update_layout(barmode="group")
    fig.update_yaxes(title="Skor (rata-rata ± sd)", range=[0.6, 0.9], tickformat=".2f")
    return _gaya(fig, tinggi)


def bar_probabilitas(prob: dict, label: str, tinggi: int = 150, garis: float | None = None) -> go.Figure:
    """Bar kecil probabilitas tiap kelas untuk satu kalimat."""
    kelas = URUTAN[label]
    nilai = [prob[k] for k in kelas]
    fig = go.Figure(
        go.Bar(
            y=[rapikan(k) for k in kelas],
            x=nilai,
            orientation="h",
            marker_color=[WARNA[k] for k in kelas],
            text=[persen(v) for v in nilai],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: %{x:.1%}<extra></extra>",
        )
    )
    if garis is not None:
        fig.add_vline(x=garis, line_dash="dot", line_color="#555", annotation_text=f"threshold {angka(garis, 2)}", annotation_position="top")
    fig.update_xaxes(range=[0, 1.18], tickformat=".0%", showgrid=False)
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(margin=dict(l=10, r=10, t=10 if garis is None else 28, b=10))
    return _gaya(fig, tinggi + 22 * max(len(kelas) - 3, 0), legenda=False).update_layout(margin=dict(l=10, r=10, t=10 if garis is None else 28, b=10))
