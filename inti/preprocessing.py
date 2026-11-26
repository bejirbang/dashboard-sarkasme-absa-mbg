import re
from collections import Counter
from pathlib import Path

import emoji as emojilib
import pandas as pd

POLA_TAUTAN = re.compile(r"https?://\S+|www\.\S+")
POLA_TAGAR = re.compile(r"#(\w+)")
POLA_EMOTE = re.compile(r"\[([a-z ]{2,30})\]")
EMOTE_INGGRIS = {
    "crying": "menangis",
    "lol besar": "tertawa",
    "talk": "bicara",
    "facewithrollingeyes": "memutar mata",
}
POLA_MODIFIER = re.compile("[\U0001F3FB-\U0001F3FF️]")
ZWJ = "‍"
POLA_HURUF_ULANG = re.compile(r"([a-z])\1{2,}")
POLA_HURUF_GANDA = re.compile(r"(?<=[a-z])([a-z])\1")
POLA_KATA = re.compile(r"(?<!\w)[a-z]+(?!\w)")
POLA_KATA_ULANG = re.compile(r"(?<!\w)([a-z]{2,})2(nya|an|ku|mu)?(?!\w)")
BUKAN_KATA_ULANG = {"rp", "gr", "mp", "msg", "mbg", "ke"}
SATUAN_SETELAH_ANGKA = {"cm"}
POLA_ANGKA_SEBELUM = re.compile(r"(?<![^\W\d])\d+(?:[.,]\d+)?\s*$")
POLA_SPASI = re.compile(r"\s+")
POLA_TAGAR_AKHIR = re.compile(r"(?:\s*#\w+){3,}\s*$")
POLA_MENTION_AWAL = re.compile(r"^(?:\s*@user\b[\s,.:;]*)+")
POLA_MENTION_AKHIR = re.compile(r"(?:[\s,.:;]*@user\b)+[\s.]*$")
POLA_MENTION_GANDA = re.compile(r"@user\b(?:\s+@user\b)+")


def muat_kamus(path: Path, kolom_a: str, kolom_b: str) -> dict:
    if not path.exists():
        return {}
    kamus = pd.read_csv(path, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    return {a.strip().lower(): b.strip().lower() for a, b in zip(kamus[kolom_a], kamus[kolom_b]) if a.strip()}


def muat_kamus_emoji(path: Path) -> dict:
    kamus = muat_kamus(path, "emoji", "kata")
    return {POLA_MODIFIER.sub("", e): k for e, k in kamus.items()}


def nama_library(simbol: str) -> str:
    nama = emojilib.demojize(simbol, language="id")
    if nama == simbol:
        nama = emojilib.demojize(simbol)
    return nama.replace(":", " ").replace("_", " ").strip()


class Preprocessor:
    def __init__(self, kamus: dict, kamus_emoji: dict, mode_emoji: str):
        self.kamus = kamus
        self.kamus_emoji = kamus_emoji
        self.mode_emoji = mode_emoji
        self.stat_kamus = Counter()
        self.stat_emoji_luar = Counter()
        self.stat = Counter()

    def cari_kamus(self, kata: str):
        if kata in self.kamus:
            return kata
        ringkas = POLA_HURUF_GANDA.sub(r"\1", kata)
        if ringkas != kata and ringkas in self.kamus:
            return ringkas
        return None

    def kata_emoji(self, simbol: str) -> str:
        if simbol in self.kamus_emoji:
            self.stat["emoji_kamus"] += 1
            return self.kamus_emoji[simbol]
        dasar = simbol.split(ZWJ)[0]
        if ZWJ in simbol and dasar in self.kamus_emoji:
            self.stat["emoji_kamus"] += 1
            return self.kamus_emoji[dasar]
        self.stat["emoji_library"] += 1
        self.stat_emoji_luar[simbol] += 1
        return nama_library(simbol)

    def ganti_emote(self, m: re.Match) -> str:
        isi = m.group(1).strip()
        self.stat["emote_teks"] += 1
        return f" {EMOTE_INGGRIS.get(isi, isi)} "

    def ganti_emoji(self, teks: str) -> str:
        if self.mode_emoji == "biarkan":
            return teks
        teks = POLA_MODIFIER.sub("", teks)
        daftar = emojilib.emoji_list(teks)
        if not daftar:
            return teks
        hasil = []
        posisi = 0
        sebelum = None
        ulang = 0
        for e in daftar:
            sela = teks[posisi:e["match_start"]]
            simbol = e["emoji"]
            ulang = ulang + 1 if simbol == sebelum and not sela.strip() else 1
            hasil.append(sela)
            posisi = e["match_end"]
            sebelum = simbol
            if self.mode_emoji == "hapus":
                hasil.append(" ")
            elif ulang <= 2:
                hasil.append(f" {self.kata_emoji(simbol)} ")
            else:
                self.stat["emoji_ulang_dibuang"] += 1
        hasil.append(teks[posisi:])
        return "".join(hasil)

    def ganti_kata(self, m: re.Match) -> str:
        kunci = self.cari_kamus(m.group(0))
        if kunci is None:
            return m.group(0)
        if kunci in SATUAN_SETELAH_ANGKA and POLA_ANGKA_SEBELUM.search(m.string[:m.start()]):
            self.stat["satuan_dilewati"] += 1
            return m.group(0)
        self.stat_kamus[kunci] += 1
        return self.kamus[kunci]

    def ganti_kata_ulang(self, m: re.Match) -> str:
        dasar = m.group(1)
        if dasar in BUKAN_KATA_ULANG:
            return m.group(0)
        kunci = self.cari_kamus(dasar)
        if kunci is not None:
            self.stat_kamus[kunci] += 1
            dasar = self.kamus[kunci]
        akhiran = m.group(2) or ""
        self.stat["kata_ulang"] += 1
        if akhiran:
            self.stat["kata_ulang_berakhiran"] += 1
        return f"{dasar}-{dasar}{akhiran}"

    def rapikan_tepi(self, teks: str) -> str:
        for _ in range(2):
            baru = POLA_TAGAR_AKHIR.sub("", teks)
            if baru != teks:
                self.stat["tagar_akhir_dibuang"] += 1
            teks = baru
            baru = POLA_MENTION_AKHIR.sub("", POLA_MENTION_AWAL.sub("", teks))
            if baru != teks:
                self.stat["mention_tepi_dibuang"] += 1
            teks = baru
        return POLA_MENTION_GANDA.sub("@user", teks)

    def proses(self, teks: str) -> str:
        teks = teks.lower()
        teks = POLA_TAUTAN.sub(" ", teks)
        teks = teks.replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<")
        teks = self.rapikan_tepi(teks)
        teks = POLA_TAGAR.sub(r"\1", teks)
        teks = POLA_EMOTE.sub(self.ganti_emote, teks)
        teks = self.ganti_emoji(teks)
        teks = POLA_HURUF_ULANG.sub(r"\1\1", teks)
        teks = POLA_KATA.sub(self.ganti_kata, teks)
        teks = POLA_KATA_ULANG.sub(self.ganti_kata_ulang, teks)
        return POLA_SPASI.sub(" ", teks).strip()
