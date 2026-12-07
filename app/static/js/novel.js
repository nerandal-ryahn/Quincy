// Setting baca novel (docs/design/novel_setting*.jpeg). Pilihan disimpan di browser (localStorage),
// jadi berlaku di semua bab novel, juga untuk Guest. Ganti browser/HP = kembali ke setting awal.
// Semua setting diterapkan lewat variabel CSS di <body>; tampilannya diatur static/css/novel.css.

const STORAGE_KEY = "quincy-novel-settings";
const DEFAULTS = {
  theme: "site", bg: "", fg: "", font: "default", size: 18, line: 1.7, gap: 16,
  indent: false, align: "left", full: false, weight: 0,
};
// Batas dan langkah tombol − / +. format: teks yang tampil di antara tombol.
const STEPS = {
  size: { min: 12, max: 32, step: 1, format: (v) => `${v} px` },
  line: { min: 1, max: 2.4, step: 0.1, format: (v) => v.toFixed(1) },
  gap: { min: 0, max: 48, step: 4, format: (v) => `${v} px` },
  weight: { min: -3, max: 3, step: 1, format: (v) => (v > 0 ? `+${v}` : `${v}`) },
};
// Font dari docs/design/novel_setting3.jpeg. Palatino dan Times New Roman memakai font bawaan perangkat;
// sisanya disimpan di static/fonts/novel/ (lisensi OFL).
const FONTS = {
  default: ["Default", ""],
  palatino: ["Palatino Linotype", '"Palatino Linotype", Palatino, "Book Antiqua", serif'],
  gabriela: ["Gabriela", '"Gabriela", serif'],
  "noto-serif": ["Noto Serif", '"Noto Serif", serif'],
  spectral: ["Spectral", '"Spectral", serif'],
  "noticia-text": ["Noticia Text", '"Noticia Text", serif'],
  times: ["Times New Roman", '"Times New Roman", Times, serif'],
  "pt-serif-caption": ["PT Serif Caption", '"PT Serif Caption", serif'],
  alegreya: ["Alegreya", '"Alegreya", serif'],
  merriweather: ["Merriweather", '"Merriweather", serif'],
};
// Warna tema (latar, teks), diambil dari kotak contoh di docs/design/novel_setting4.jpeg.
// "site" = warna web Quincy biasa.
const THEMES = {
  site: ["", ""],
  paper: ["#f9f8f3", "#1c1b17"],
  sepia: ["#f4ecd9", "#3b2a14"],
  sage: ["#eaeee0", "#1f2618"],
  night: ["#1b2330", "#e6edf7"],
  graphite: ["#232323", "#e8e6e3"],
  oled: ["#000000", "#e1e2dd"],
};

let settings = loadSettings();
applySettings();

function loadSettings() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
    return { ...DEFAULTS, ...saved };
  } catch {
    return { ...DEFAULTS }; // localStorage bisa diblokir (mode privat) atau isinya rusak
  }
}

function saveSettings() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
  } catch {
    // Tidak bisa menyimpan: setting tetap berlaku sampai halaman ditutup.
  }
}

// Warna yang sedang dipakai: warna sendiri kalau diisi, kalau tidak warna tema.
function currentColors() {
  if (settings.theme === "custom") return [settings.bg, settings.fg];
  return THEMES[settings.theme] || THEMES.site;
}

function applySettings() {
  const style = document.body.style;
  const [bg, fg] = currentColors();
  // Variabel kosong = novel.css memakai warna/font web biasa.
  setVariable(style, "--novel-bg", bg);
  setVariable(style, "--novel-fg", fg);
  setVariable(style, "--novel-font", (FONTS[settings.font] || FONTS.default)[1]);
  style.setProperty("--novel-size", `${settings.size}px`);
  style.setProperty("--novel-line", settings.line);
  style.setProperty("--novel-gap", `${settings.gap}px`);
  style.setProperty("--novel-indent", settings.indent ? "2em" : "0");
  style.setProperty("--novel-align", settings.align);
  style.setProperty("--novel-weight", 400 + settings.weight * 100);
  document.body.classList.toggle("novel-full", settings.full);
}

function setVariable(style, name, value) {
  if (value) style.setProperty(name, value);
  else style.removeProperty(name);
}

// ---------- Kontrol di popup Setting (dipasang setelah seluruh halaman selesai dimuat) ----------

document.addEventListener("DOMContentLoaded", () => {
  const dialog = document.getElementById("novel-settings");
  const fontSelect = document.getElementById("setting-font");

  // Tombol Setting di bar bawah baru ditampilkan kalau JavaScript jalan.
  document.querySelector('[data-open-dialog="novel-settings"]').hidden = false;

  for (const [value, [label, family]] of Object.entries(FONTS)) {
    const option = new Option(label, value);
    option.style.fontFamily = family; // tiap nama font tampil dengan font-nya sendiri (di browser yang mendukung)
    fontSelect.append(option);
  }

  function update(changes) {
    settings = { ...settings, ...changes };
    applySettings();
    saveSettings();
    showValues();
  }

  // Tampilkan nilai setting yang sedang dipakai di semua kontrol.
  function showValues() {
    dialog.querySelectorAll("[data-theme]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.theme === settings.theme));
    });
    dialog.querySelectorAll("[data-align]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.align === settings.align));
    });
    for (const [name, rule] of Object.entries(STEPS)) {
      document.getElementById(`value-${name}`).textContent = rule.format(settings[name]);
      dialog.querySelector(`[data-step="${name}"][data-direction="-1"]`).disabled = settings[name] <= rule.min;
      dialog.querySelector(`[data-step="${name}"][data-direction="1"]`).disabled = settings[name] >= rule.max;
    }
    dialog.querySelectorAll("[data-toggle]").forEach((box) => {
      box.checked = settings[box.dataset.toggle];
    });
    fontSelect.value = settings.font;

    // Warna sendiri: tampilkan warna yang sedang terlihat (warna tema "Situs" dibaca dari CSS web).
    const page = getComputedStyle(document.body);
    const [bg, fg] = currentColors();
    const colors = {
      bg: bg || toHex(page.getPropertyValue("--bg")),
      fg: fg || toHex(page.getPropertyValue("--text")),
    };
    for (const [name, value] of Object.entries(colors)) {
      dialog.querySelector(`[data-color="${name}"]`).value = value;
      dialog.querySelector(`[data-color-code="${name}"]`).textContent = value.toUpperCase();
    }
    document.getElementById("contrast-note").textContent = contrastNote(colors.bg, colors.fg);
  }

  dialog.querySelectorAll("[data-theme]").forEach((button) => {
    button.addEventListener("click", () => update({ theme: button.dataset.theme, bg: "", fg: "" }));
  });
  dialog.querySelectorAll("[data-color]").forEach((input) => {
    input.addEventListener("input", () => {
      // Mengubah salah satu warna = keluar dari tema; warna yang tidak diubah ikut disimpan apa adanya.
      const other = input.dataset.color === "bg" ? "fg" : "bg";
      const otherValue = dialog.querySelector(`[data-color="${other}"]`).value;
      update({ theme: "custom", [input.dataset.color]: input.value, [other]: otherValue });
    });
  });
  fontSelect.addEventListener("change", () => update({ font: fontSelect.value }));
  dialog.querySelectorAll("[data-step]").forEach((button) => {
    button.addEventListener("click", () => {
      const name = button.dataset.step;
      const rule = STEPS[name];
      const next = settings[name] + rule.step * Number(button.dataset.direction);
      // Dibulatkan 1 angka di belakang koma: 1.7 + 0.1 di JavaScript bisa jadi 1.8000000000000003.
      update({ [name]: Math.round(Math.min(rule.max, Math.max(rule.min, next)) * 10) / 10 });
    });
  });
  dialog.querySelectorAll("[data-toggle]").forEach((box) => {
    box.addEventListener("change", () => update({ [box.dataset.toggle]: box.checked }));
  });
  dialog.querySelectorAll("[data-align]").forEach((button) => {
    button.addEventListener("click", () => update({ align: button.dataset.align }));
  });
  dialog.querySelectorAll("[data-reset]").forEach((button) => {
    button.addEventListener("click", () => {
      const name = button.dataset.reset;
      update(name === "all" ? DEFAULTS : { [name]: DEFAULTS[name] });
    });
  });

  showValues();
});

// "#1d1b22" atau "rgb(29, 27, 34)" -> "#1d1b22" (input warna hanya menerima format #rrggbb).
function toHex(color) {
  const value = color.trim();
  if (/^#[0-9a-f]{6}$/i.test(value)) return value.toLowerCase();
  const parts = value.match(/\d+/g) || [0, 0, 0];
  return `#${parts.slice(0, 3).map((n) => Number(n).toString(16).padStart(2, "0")).join("")}`;
}

// Rasio kontras WCAG antara dua warna #rrggbb: 1:1 (tidak terbaca) sampai 21:1 (hitam-putih).
function contrastRatio(hexA, hexB) {
  const luminance = (hex) => {
    const [r, g, b] = [1, 3, 5].map((i) => {
      const channel = parseInt(hex.slice(i, i + 2), 16) / 255;
      return channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const [light, dark] = [luminance(hexA), luminance(hexB)].sort((a, b) => b - a);
  return (light + 0.05) / (dark + 0.05);
}

function contrastNote(bg, fg) {
  const ratio = contrastRatio(bg, fg);
  let verdict = "sulit dibaca";
  if (ratio >= 7) verdict = "sangat mudah dibaca";
  else if (ratio >= 4.5) verdict = "mudah dibaca";
  else if (ratio >= 3) verdict = "cukup terbaca";
  return `Kontras ${ratio.toFixed(1)}:1 - ${verdict}`;
}
