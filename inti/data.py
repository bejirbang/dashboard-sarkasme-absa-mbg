import json
from pathlib import Path

import pandas as pd
import streamlit as st


FOLDER_DATA = Path(__file__).resolve().parent.parent / "data"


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


def seri_bulanan(df: pd.DataFrame, fungsi) -> list:
    if df.empty:
        return []
    bulan = df["tanggal"].dt.to_period("M")
    return [float(fungsi(bagian)) for _, bagian in df.groupby(bulan)]


def tanggal_id(t) -> str:
    bulan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    return f"{t.day} {bulan[t.month - 1]} {t.year}"
