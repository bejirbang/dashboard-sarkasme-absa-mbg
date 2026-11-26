"""Unduh model final dari Hugging Face, muat sekali per server, lalu prediksi kalimat baru."""

import json
import os
from pathlib import Path

import streamlit as st
import torch
from safetensors.torch import load_file
from transformers import AutoTokenizer

from inti.model_mtl import ModelMTL
from inti.preprocessing import Preprocessor, muat_kamus, muat_kamus_emoji

REPO_HF = "clashlayer/sarcasm-absa-mbg"
TUGAS = ["aspect", "sentimen", "sarcasm"]
UKURAN_BATCH = 32


def _token_hf() -> str | None:
    try:
        if "HF_TOKEN" in st.secrets:
            return st.secrets["HF_TOKEN"]
    except Exception:
        pass
    return os.environ.get("HF_TOKEN")


@st.cache_resource(show_spinner="Mengunduh model dari Hugging Face (sekali per server)...")
def folder_model() -> Path:
    """Folder berisi model.safetensors, konfigurasi.json, tokenizer, dan kamus.

    `MODEL_DIR` (variabel lingkungan) dipakai untuk uji lokal tanpa unduh, mis. folder model_final/ di repo TA.
    """
    lokal = os.environ.get("MODEL_DIR")
    if lokal:
        return Path(lokal)
    from huggingface_hub import snapshot_download

    return Path(snapshot_download(REPO_HF, token=_token_hf()))


@st.cache_resource(show_spinner="Memuat model (sekali per server)...")
def muat_model() -> dict:
    folder = folder_model()
    konfigurasi = json.loads((folder / "konfigurasi.json").read_text(encoding="utf-8"))
    kelas = konfigurasi["kelas"]
    model = ModelMTL(
        konfigurasi["model_dasar"],
        {k: len(v) for k, v in kelas.items()},
        konfigurasi["dropout"],
        konfigurasi["bert_dropout"],
        konfigurasi["layerdrop"],
    )
    model.load_state_dict(load_file(str(folder / "model.safetensors")))
    model.eval()
    folder_tok = folder if (folder / "tokenizer.json").exists() else folder / "tokenizer"
    tokenizer = AutoTokenizer.from_pretrained(str(folder_tok))
    pre = Preprocessor(
        muat_kamus(folder / "kamus_normalisasi.csv", "tidak_baku", "baku"),
        muat_kamus_emoji(folder / "kamus_emoji.csv"),
        "kata",
    )
    return {"model": model, "tokenizer": tokenizer, "pre": pre, "kelas": kelas, "konfigurasi": konfigurasi}


def prediksi(teks: list[str], progres=None) -> list[dict]:
    """Prediksi daftar kalimat. Tiap hasil: text_model, label per tugas, probabilitas tiap kelas."""
    m = muat_model()
    kelas = m["kelas"]
    threshold = float(m["konfigurasi"]["threshold_sarkasme"])
    idx_sarkasme = kelas["sarcasm"].index("sarkasme")
    bersih = [m["pre"].proses(str(t)) for t in teks]
    hasil = []
    with torch.no_grad():
        for mulai in range(0, len(bersih), UKURAN_BATCH):
            bagian = bersih[mulai : mulai + UKURAN_BATCH]
            enc = m["tokenizer"](bagian, truncation=True, max_length=m["konfigurasi"]["max_length"], padding=True, return_tensors="pt")
            logit = m["model"](enc["input_ids"], enc["attention_mask"])
            prob = {k: torch.softmax(logit[k].float(), -1).numpy() for k in TUGAS}
            for i, tm in enumerate(bagian):
                baris = {"text_model": tm}
                for k in TUGAS:
                    p = prob[k][i]
                    baris[f"prob_{k}"] = {c: float(p[j]) for j, c in enumerate(kelas[k])}
                    baris[k] = kelas[k][int(p.argmax())]
                p_sarkas = float(prob["sarcasm"][i][idx_sarkasme])
                baris["sarcasm"] = "sarkasme" if p_sarkas >= threshold else "tidak_sarkasme"
                baris["prob_sarkasme"] = p_sarkas
                hasil.append(baris)
            if progres is not None:
                progres(min(mulai + UKURAN_BATCH, len(bersih)) / len(bersih))
    return hasil


def threshold_sarkasme() -> float:
    return float(muat_model()["konfigurasi"]["threshold_sarkasme"])
