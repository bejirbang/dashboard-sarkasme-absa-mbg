import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

URUTAN = {
    "aspect": ["anggaran", "gizi", "keamanan_pangan", "kualitas_makanan", "pelaksanaan", "umum"],
    "sentimen": ["negatif", "netral", "positif"],
    "sarcasm": ["sarkasme", "tidak_sarkasme"],
}

NAMA_LABEL = {"aspect": "Aspek", "sentimen": "Sentimen", "sarcasm": "Sarkasme"}

WARNA = {
    "negatif": "#bf616a",
    "netral": "#8f9bb3",
    "positif": "#a3be8c",
    "sarkasme": "#d08770",
    "tidak_sarkasme": "#81a1c1",
    "anggaran": "#5e81ac",
    "gizi": "#a3be8c",
    "keamanan_pangan": "#d08770",
    "kualitas_makanan": "#ebcb8b",
    "pelaksanaan": "#b48ead",
    "umum": "#88c0d0",
}

WARNA_NETRAL = "#8f9bb3"
TEKS_GELAP = "#2e3440"
TEKS_TERANG = "#eceff4"


# Gaya grafik per tema (lihat TEMA di inti/tampilan.py).
GAYA_TEMA = {
    "merah": dict(
        teks="#f5f5f5",
        garis="rgba(255, 255, 255, 0.14)",
        font="Barlow Condensed, Inter, sans-serif",
        hover_latar="#0a0a0a",
        aksen="#e0102b",
        titik="#f5f5f5",
        skala=[[0, "#1d1d1d"], [1, "#e0102b"]],
        palet=["#6b6b6b", "#e0102b", "#f5f5f5", "#ff6b7d", "#9e9e9e", "#7a0716"],
    ),
    "biru": dict(
        teks="#eaf6ff",
        garis="rgba(120, 220, 255, 0.16)",
        font="Exo 2, Inter, sans-serif",
        hover_latar="#04154a",
        aksen="#4fd8ff",
        titik="#eaf6ff",
        skala=[[0, "#06235e"], [1, "#2fb8ff"]],
        palet=["#5b77a8", "#4fd8ff", "#eaf6ff", "#1f6fe5", "#a8f0ff", "#2a3f8f"],
    ),
}


def gaya_tema() -> dict:
    return GAYA_TEMA.get(st.session_state.get("simpan_tema"), GAYA_TEMA["merah"])


def rapikan(nilai: str) -> str:
    teks = str(nilai).replace("_", " ")
    return teks[:1].upper() + teks[1:]


def angka(x: float, desimal: int = 0) -> str:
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
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text="", traceorder="normal"),
        font=dict(size=13),
        hoverlabel=dict(font_size=13),
        bargap=0.25,
    )
    t = gaya_tema()
    fig.update_layout(
        font=dict(color=t["teks"], family=t["font"], size=14),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(bgcolor=t["hover_latar"], bordercolor=t["aksen"], font_color=t["teks"]),
        legend_font_color=t["teks"],
    )
    for sumbu in (fig.update_xaxes, fig.update_yaxes):
        sumbu(gridcolor=t["garis"], zerolinecolor=t["garis"], linecolor=t["teks"], tickfont_color=t["teks"], title_font_color=t["teks"])
    return fig


def bar_jumlah(df: pd.DataFrame, label: str, tinggi: int = 320, horizontal: bool = True, urut: bool = True) -> go.Figure:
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
    tab = pd.crosstab(df[baris], df[warna]).reindex(index=URUTAN[baris], columns=URUTAN[warna], fill_value=0)
    tab = tab.loc[tab.sum(axis=1) > 0]
    total = tab.sum(axis=1)
    fig = go.Figure()
    for urutan, kelas in enumerate(URUTAN[warna]):
        jumlah = tab[kelas]
        porsi = jumlah / total
        nilai = porsi if mode == "persen" else jumlah
        teks = [persen(p, 0) if p >= 0.06 else "" for p in porsi] if mode == "persen" else [angka(j) if p >= 0.06 else "" for j, p in zip(jumlah, porsi)]
        fig.add_bar(
            y=[rapikan(i) for i in tab.index],
            x=nilai,
            name=rapikan(kelas),
            legendrank=urutan,
            orientation="h",
            marker_color=WARNA[kelas],
            text=teks,
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(color=TEKS_GELAP),
            customdata=list(zip([angka(j) for j in jumlah], [persen(p) for p in porsi])),
            hovertemplate="%{y} · " + rapikan(kelas) + ": %{customdata[0]} (%{customdata[1]})<extra></extra>",
        )
    fig.update_layout(barmode="stack", legend_traceorder="normal")
    fig.update_yaxes(autorange="reversed")
    if mode == "persen":
        fig.update_xaxes(tickformat=".0%", range=[0, 1])
    return _gaya(fig, tinggi)


def bar_proporsi(df: pd.DataFrame, baris: str, kolom: str, kelas: str, tinggi: int = 340) -> go.Figure:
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
    data = df.assign(bulan=df["tanggal"].dt.to_period("M").dt.to_timestamp())
    tab = pd.crosstab(data["bulan"], data[warna]).reindex(columns=URUTAN[warna], fill_value=0)
    if len(tab):
        semua = pd.date_range(tab.index.min(), tab.index.max(), freq="MS")
        tab = tab.reindex(semua, fill_value=0)
    fig = go.Figure()
    for urutan, kelas in enumerate(URUTAN[warna]):
        fig.add_bar(x=tab.index, y=tab[kelas], name=rapikan(kelas), legendrank=urutan, marker_color=WARNA[kelas], hovertemplate="%{x|%b %Y} · " + rapikan(kelas) + ": %{y:,}<extra></extra>")
    fig.update_layout(barmode="stack", bargap=0.15, legend_traceorder="normal")
    fig.update_xaxes(dtick="M2", tickformat="%b\n%Y")
    return _gaya(fig, tinggi)


def confusion(df: pd.DataFrame, label: str, prediksi: str, normal: bool, tinggi: int = 420) -> go.Figure:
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
            colorscale=gaya_tema()["skala"],
            textfont=dict(color=TEKS_TERANG),
            xgap=2,
            ygap=2,
            showscale=False,
            customdata=tab.values,
            hovertemplate="Label: %{y}<br>Prediksi: %{x}<br>Jumlah: %{customdata:,}<extra></extra>",
        )
    )
    fig.update_xaxes(title="Prediksi model", side="bottom")
    fig.update_yaxes(title="Label manual", autorange="reversed")
    return _gaya(fig, tinggi, legenda=False)


def titik_per_fold(per_fold: pd.DataFrame, kolom: dict, tinggi: int = 360) -> go.Figure:
    fig = go.Figure()
    nama = list(kolom.values())
    for i, (k, judul) in enumerate(kolom.items()):
        fig.add_scatter(
            x=[judul] * len(per_fold),
            y=per_fold[k],
            mode="markers",
            marker=dict(size=12, color=gaya_tema()["titik"], opacity=0.9, line=dict(width=0)),
            text=[f"Fold {f}" for f in per_fold["fold"]],
            hovertemplate="%{text}: %{y:.3f}<extra></extra>",
            showlegend=False,
        )
        rata = per_fold[k].mean()
        fig.add_shape(type="line", x0=i - 0.3, x1=i + 0.3, y0=rata, y1=rata, line=dict(color=gaya_tema()["aksen"], width=3))
    fig.add_scatter(x=[None], y=[None], mode="lines", line=dict(color=gaya_tema()["aksen"], width=3), name="Rata-rata 5 fold")
    fig.update_xaxes(categoryorder="array", categoryarray=nama)
    fig.update_yaxes(title="Skor", tickformat=".2f")
    return _gaya(fig, tinggi)


def perbandingan_run(tabel: pd.DataFrame, tinggi: int = 420) -> go.Figure:
    fig = go.Figure()
    palet = gaya_tema()["palet"]
    for warna, (run, bagian) in zip(palet, tabel.groupby("run", sort=False)):
        fig.add_bar(
            x=bagian["metrik"],
            y=bagian["rata"],
            name=run,
            marker_color=warna,
            error_y=dict(type="data", array=bagian["sd"], thickness=1.2, width=4, color=WARNA_NETRAL),
            customdata=bagian["sd"],
            hovertemplate=run + " · %{x}: %{y:.3f} ± %{customdata:.3f}<extra></extra>",
        )
    fig.update_layout(barmode="group")
    fig.update_yaxes(title="Skor (rata-rata ± sd)", range=[0.6, 0.9], tickformat=".2f")
    return _gaya(fig, tinggi)


def bar_probabilitas(prob: dict, label: str, tinggi: int = 150, garis: float | None = None) -> go.Figure:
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
        fig.add_vline(x=garis, line_dash="dot", line_color=WARNA_NETRAL, annotation_text=f"threshold {angka(garis, 2)}", annotation_position="top")
    fig.update_xaxes(range=[0, 1.35], tickformat=".0%", showgrid=False)
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(margin=dict(l=10, r=10, t=10 if garis is None else 28, b=10))
    return _gaya(fig, tinggi + 22 * max(len(kelas) - 3, 0), legenda=False).update_layout(margin=dict(l=10, r=10, t=10 if garis is None else 28, b=10))


def donat(df: pd.DataFrame, label: str, tinggi: int = 260) -> go.Figure:
    hit = df[label].value_counts().reindex(URUTAN[label], fill_value=0)
    fig = go.Figure(
        go.Pie(
            labels=[rapikan(k) for k in hit.index],
            values=hit.values,
            hole=0.62,
            sort=False,
            direction="clockwise",
            marker=dict(colors=[WARNA[k] for k in hit.index], line=dict(width=0)),
            textinfo="percent",
            insidetextorientation="horizontal",
            texttemplate="%{percent:.1%}",
            textfont=dict(color=TEKS_GELAP, size=12),
            hovertemplate="%{label}: %{value:,} (%{percent:.1%})<extra></extra>",
        )
    )
    fig.add_annotation(text=f"<b>{angka(int(hit.sum()))}</b><br><span style='font-size:11px'>komentar</span>", showarrow=False, font=dict(size=18, color=gaya_tema()["teks"]))
    fig = _gaya(fig, tinggi)
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.02, xanchor="center", x=0.5), margin=dict(l=10, r=10, t=10, b=10))
    return fig
