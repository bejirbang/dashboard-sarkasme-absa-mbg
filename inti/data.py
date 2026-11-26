"""Muat data hasil ekspor repo TA dan filter sidebar yang dipakai bersama."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from inti.grafik import URUTAN, angka, rapikan

FOLDER_DATA = Path(__file__).resolve().parent.parent / "data"
MEDIA = ["X", "TikTok", "Threads"]


@st.cache_data
def muat_data() -> pd.DataFrame:
    df = pd.read_csv(FOLDER_DATA / "data_dashboard.csv", dtype={"id": str})
    df["tanggal"] = pd.to_datetime(df["tanggal"], format="%Y-%m-%d")
    return df


@st.cache_data
def muat_ringkasan() -> dict:
    return json.loads((FOLDER_DATA / "ringkasan_model.json").read_text(encoding="utf-8"))


@st.cache_data
def muat_per_fold() -> pd.DataFrame:
    return pd.read_csv(FOLDER_DATA / "hasil_per_fold.csv")


@st.cache_data
def muat_laporan() -> str:
    return (FOLDER_DATA / "laporan_oof.txt").read_text(encoding="utf-8")


def _simpan(kunci: str):
    st.session_state[f"simpan_{kunci}"] = st.session_state[kunci]


def filter_sidebar(df: pd.DataFrame) -> pd.DataFrame:
    """Filter media, rentang tanggal, dan aspek di sidebar.

    Nilai disalin ke kunci `simpan_*` (bukan kunci widget) agar tetap berlaku saat pindah halaman,
    lalu dipasang kembali ke widget sebelum dirender.
    """
    awal, akhir = df["tanggal"].min().date(), df["tanggal"].max().date()
    bawaan = {"f_media": MEDIA, "f_tanggal": (awal, akhir), "f_aspek": URUTAN["aspect"]}
    for kunci, nilai in bawaan.items():
        st.session_state.setdefault(f"simpan_{kunci}", nilai)
        st.session_state[kunci] = st.session_state[f"simpan_{kunci}"]

    def atur_ulang():
        for kunci, nilai in bawaan.items():
            st.session_state[kunci] = nilai
            st.session_state[f"simpan_{kunci}"] = nilai

    with st.sidebar:
        st.header("Filter")
        st.multiselect("Media", MEDIA, key="f_media", on_change=_simpan, args=("f_media",))
        st.date_input("Rentang tanggal", min_value=awal, max_value=akhir, key="f_tanggal", format="DD/MM/YYYY", on_change=_simpan, args=("f_tanggal",))
        st.multiselect("Aspek", URUTAN["aspect"], format_func=rapikan, key="f_aspek", on_change=_simpan, args=("f_aspek",))
        st.button("Atur ulang filter", on_click=atur_ulang, icon=":material/restart_alt:", width="stretch", key="f_reset")

    media = st.session_state["f_media"] or MEDIA
    aspek = st.session_state["f_aspek"] or URUTAN["aspect"]
    rentang = st.session_state["f_tanggal"]
    if isinstance(rentang, (tuple, list)) and len(rentang) == 2:
        mulai, selesai = rentang
    else:
        mulai, selesai = awal, akhir

    hasil = df[
        df["media"].isin(media)
        & df["tanggal"].between(pd.Timestamp(mulai), pd.Timestamp(selesai))
        & df["aspect"].isin(aspek)
    ]
    with st.sidebar:
        st.caption(f"{angka(len(hasil))} dari {angka(len(df))} komentar sesuai filter. Media atau aspek yang dikosongkan dianggap semua.")
    return hasil


def tanggal_id(t) -> str:
    bulan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    return f"{t.day} {bulan[t.month - 1]} {t.year}"
