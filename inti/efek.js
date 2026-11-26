// Efek transisi antar menu dan efek klik tombol. Dipasang sekali per tab browser; tema aktif
// dibaca dari atribut data-tema pada elemen html, yang diperbarui setiap kali tema berganti (lihat pasang_tema()).
// Tampilan efek ada di file CSS tema (#efek-transisi, .efek-klik). Tidak jalan jika pengguna
// mengaktifkan "kurangi animasi".
(() => {
  const temaKini = "__TEMA__";
  document.documentElement.dataset.tema = temaKini;

  // ---------- Kutipan khas di kanan header (diperbarui setiap tema berganti) ----------
  // Merah: "Take your time" ala surat tebusan; biru: moto Persona 3 "Memento mori".
  // Titik muncul satu per satu pada 0,5 / 1,0 / 1,5 detik lalu berulang (lihat CSS .kutipan-titik).
  const KUTIPAN = { merah: "Take your time", biru: "Memento mori" };
  const GAYA_HURUF = ["putih", "hitam", "merah", "polos", "hitam", "putih", "merah"];
  let kutipan = document.getElementById("kutipan-tema");
  if (!kutipan) {
    kutipan = document.createElement("div");
    kutipan.id = "kutipan-tema";
    document.body.appendChild(kutipan);
  }
  if (kutipan.dataset.tema !== temaKini) {
    kutipan.dataset.tema = temaKini;
    kutipan.textContent = "";
    const kalimat = KUTIPAN[temaKini] || KUTIPAN.merah;
    kutipan.setAttribute("role", "note");
    kutipan.setAttribute("aria-label", `${kalimat}...`);
    const teks = document.createElement("span");
    teks.className = "kutipan-teks";
    teks.setAttribute("aria-hidden", "true");
    [...kalimat].forEach((ch, i) => {
      const h = document.createElement("span");
      h.textContent = ch === " " ? " " : ch;
      h.className = ch === " " ? "spasi" : GAYA_HURUF[(i * 5 + 3) % GAYA_HURUF.length];
      h.style.setProperty("--i", i);
      h.style.setProperty("--putar", `${[-6, 4, -2, 5, -4, 2, -3][i % 7]}deg`);
      teks.appendChild(h);
    });
    const titik = document.createElement("span");
    titik.className = "kutipan-titik";
    titik.setAttribute("aria-hidden", "true");
    for (let k = 0; k !== 3; k++) titik.appendChild(document.createElement("span"));
    kutipan.append(teks, titik);
  }

  if (window.__efekTema) return;
  window.__efekTema = true;

  const kurangi = window.matchMedia("(prefers-reduced-motion: reduce)");
  const SEL_NAV = '[data-testid="stTopNavLink"], [data-testid="stPageLink-NavLink"]';
  const SEL_TOMBOL = [
    SEL_NAV,
    'button[kind="primary"]',
    'button[kind="primaryFormSubmit"]',
    '[data-testid="stPopoverButton"]',
    '.st-key-tema button',
    '[data-testid="stTab"]',
  ].join(",");
  const tema = () => document.documentElement.dataset.tema;
  // Catatan: jangan tulis tag HTML di dalam string skrip ini. DOMPurify (dipakai st.html) membuang
  // tag script yang isinya mengandung "<" diikuti huruf atau "/". Elemen dibuat dengan createElement.
  const anak = (induk, tag, n = 1) => {
    for (let k = 0; k !== n; k++) induk.appendChild(document.createElement(tag));
  };

  const lapis = document.createElement("div");
  lapis.id = "efek-transisi";
  lapis.setAttribute("aria-hidden", "true");
  anak(lapis, "i", 4);
  anak(lapis, "b");
  document.body.appendChild(lapis);

  // ---------- Transisi antar menu ----------
  // Tiap halaman tujuan punya varian transisi sendiri (lihat [data-v] di file CSS tema).
  const VARIAN = { "": 1, ringkasan: 2, distribusi_respons: 3, performa_model: 4, coba_model: 5 };
  const varianDari = (jalur) => VARIAN[(jalur || "").split("/").filter(Boolean).pop() || ""] || 1;
  let mulaiTutup = 0;
  let pantau = null;

  function setTransisi(nilai) {
    if (nilai) document.documentElement.dataset.transisi = nilai;
    else delete document.documentElement.dataset.transisi;
  }

  function tutup(x, y, varian) {
    if (kurangi.matches) return;
    lapis.dataset.v = varian;
    lapis.style.setProperty("--x", `${x}px`);
    lapis.style.setProperty("--y", `${y}px`);
    lapis.className = "";
    void lapis.offsetWidth; // ulang animasi
    lapis.className = "tutup";
    setTransisi("tutup");
    mulaiTutup = performance.now();
  }

  // Buka setelah halaman baru selesai digambar (tidak ada elemen stale) dan animasi tutup selesai.
  function bukaSaatSiap() {
    clearInterval(pantau);
    pantau = setInterval(() => {
      const lama = performance.now() - mulaiTutup;
      const stale = document.querySelector('[data-stale="true"]');
      if ((lama > 620 && !stale) || lama > 1600) {
        clearInterval(pantau);
        lapis.className = "buka";
        setTransisi("buka");
        setTimeout(() => {
          if (lapis.className === "buka") {
            lapis.className = "";
            setTransisi(null);
          }
        }, 900);
      }
    }, 60);
  }

  let jalur = location.pathname;
  function cekJalur() {
    if (location.pathname === jalur) return;
    jalur = location.pathname;
    // Perpindahan tanpa klik menu (mis. tombol di panduan): tutup dari tengah layar.
    if (lapis.className !== "tutup") tutup(innerWidth / 2, innerHeight / 2, varianDari(jalur));
    bukaSaatSiap();
  }
  for (const nama of ["pushState", "replaceState"]) {
    const asli = history[nama];
    history[nama] = function (...arg) {
      const hasil = asli.apply(this, arg);
      setTimeout(cekJalur, 0);
      return hasil;
    };
  }
  addEventListener("popstate", cekJalur);

  // ---------- Efek klik ----------
  const acak = (a, b) => a + Math.random() * (b - a);

  function efekKlik(x, y) {
    const d = document.createElement("div");
    d.className = "efek-klik";
    d.style.left = `${x}px`;
    d.style.top = `${y}px`;
    if (tema() === "biru") {
      // 3 cincin riak, 7 pecahan kaca, 5 gelembung
      anak(d, "i", 3);
      anak(d, "s", 7);
      anak(d, "u", 5);
      d.querySelectorAll("s").forEach((s, n) => {
        const sudut = (n / 7) * 360 + acak(-20, 20);
        s.style.setProperty("--a", `${sudut}deg`);
        s.style.setProperty("--d", `${acak(40, 85)}px`);
        s.style.setProperty("--r", `${acak(-260, 260)}deg`);
        s.style.setProperty("--s", acak(0.6, 1.3).toFixed(2));
      });
      d.querySelectorAll("u").forEach((u) => {
        u.style.setProperty("--dx", `${acak(-30, 30)}px`);
        u.style.setProperty("--t", `${acak(0, 0.25).toFixed(2)}s`);
        u.style.setProperty("--s", acak(0.5, 1.2).toFixed(2));
      });
    } else {
      // kilatan, lubang peluru + retakan, gelombang kejut, serpihan
      anak(d, "b");
      anak(d, "i");
      anak(d, "em");
      anak(d, "s", 6);
      d.querySelectorAll("s").forEach((s, n) => {
        s.style.setProperty("--a", `${(n / 6) * 360 + acak(-25, 25)}deg`);
        s.style.setProperty("--d", `${acak(28, 60)}px`);
      });
      const isi = document.querySelector(".st-key-tema_alt");
      if (isi) {
        isi.classList.remove("efek-getar");
        void isi.offsetWidth;
        isi.classList.add("efek-getar");
        setTimeout(() => isi.classList.remove("efek-getar"), 260);
      }
    }
    document.body.appendChild(d);
    setTimeout(() => d.remove(), 1500);
  }

  document.addEventListener(
    "click",
    (e) => {
      if (kurangi.matches) return;
      const el = e.target.closest(SEL_TOMBOL);
      if (!el || el.disabled) return;
      const kotak = el.getBoundingClientRect();
      const x = e.clientX || kotak.left + kotak.width / 2;
      const y = e.clientY || kotak.top + kotak.height / 2;
      efekKlik(x, y);
      if (el.matches(SEL_NAV) && el.getAttribute("aria-current") !== "page") {
        const href = el.getAttribute("href") || "";
        tutup(x, y, varianDari(new URL(href, location.href).pathname));
      }
    },
    true,
  );
})();
