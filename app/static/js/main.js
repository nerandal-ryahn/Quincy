// Tombol Log Out (di navbar dan di halaman Profile) membuka dialog konfirmasi.
// Tombol Cancel di dalam dialog menutupnya sendiri lewat formmethod="dialog", tanpa JS.
document.querySelectorAll("[data-logout]").forEach((button) => {
  button.addEventListener("click", () => {
    document.getElementById("logout-dialog").showModal();
  });
});

// Lonceng notifikasi: klik membuka panel kecil berisi notifikasi terbaru (diambil dari server saat dibuka).
// Server sekaligus menandai semua notifikasi sudah dibaca, jadi angka merah langsung dihapus.
// Tanpa JavaScript, lonceng tetap link biasa ke halaman notifikasi.
const notifToggle = document.getElementById("notif-toggle");
const notifPanel = document.getElementById("notif-panel");
if (notifToggle && notifPanel) {
  const closePanel = () => {
    notifPanel.hidden = true;
    notifToggle.setAttribute("aria-expanded", "false");
  };

  notifToggle.addEventListener("click", async (event) => {
    event.preventDefault();
    if (!notifPanel.hidden) {
      closePanel();
      return;
    }
    notifPanel.hidden = false;
    notifToggle.setAttribute("aria-expanded", "true");
    notifPanel.innerHTML = '<p class="notif-empty">Memuat...</p>';
    try {
      const response = await fetch(`${notifToggle.href}?panel=1`);
      // Session habis: server mengalihkan ke Login, jadi buka halamannya langsung.
      if (response.redirected) {
        window.location.href = notifToggle.href;
        return;
      }
      if (!response.ok) throw new Error(response.status);
      notifPanel.innerHTML = await response.text(); // HTML dari server kita sendiri, teksnya sudah di-escape Jinja
      notifToggle.querySelector(".notif-badge")?.remove();
      notifToggle.setAttribute("aria-label", "Notifikasi");
    } catch {
      notifPanel.innerHTML =
        '<p class="notif-empty"><strong>Failed!</strong><br>Notifikasi gagal dimuat karena jaringan tidak stabil. Coba lagi.</p>';
    }
  });

  // Klik di luar panel atau tombol Esc menutup panel.
  document.addEventListener("click", (event) => {
    if (!notifPanel.hidden && !notifPanel.contains(event.target) && !notifToggle.contains(event.target)) closePanel();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !notifPanel.hidden) {
      closePanel();
      notifToggle.focus();
    }
  });
}

// Link/tombol ber-atribut data-open-dialog membuka popup (contoh: daftar bab di halaman baca).
// Tanpa JavaScript, link itu tetap berfungsi biasa (membuka halaman komik).
document.querySelectorAll("[data-open-dialog]").forEach((opener) => {
  opener.addEventListener("click", (event) => {
    event.preventDefault();
    document.getElementById(opener.dataset.openDialog).showModal();
  });
});

// Tombol bulat di halaman baca: panah ke bawah -> lompat ke akhir gambar bab.
// Setelah akhir gambar bab terlihat atau sudah terlewati, tombol berubah jadi panah ke atas -> ke atas halaman.
const scrollButton = document.getElementById("reader-scroll");
const chapterEnd = document.getElementById("chapter-end");
if (scrollButton && chapterEnd) {
  let pastEnd = false;
  // Tampilkan panah atas (atEnd = true) atau panah bawah (atEnd = false).
  const showArrow = (atEnd) => {
    pastEnd = atEnd;
    scrollButton.querySelector('[data-icon="down"]').hidden = atEnd;
    scrollButton.querySelector('[data-icon="up"]').hidden = !atEnd;
    scrollButton.setAttribute("aria-label", atEnd ? "Ke atas bab" : "Ke akhir bab");
  };
  // Penanda akhir bab sudah masuk layar (atau sudah lewat ke atas) = pengguna sudah sampai akhir gambar bab.
  const updateScrollButton = () => showArrow(chapterEnd.getBoundingClientRect().top < window.innerHeight);
  // passive: memberi tahu browser kita tidak menahan scroll, jadi scroll tetap mulus.
  window.addEventListener("scroll", updateScrollButton, { passive: true });
  window.addEventListener("resize", updateScrollButton);
  updateScrollButton();

  scrollButton.addEventListener("click", () => {
    // Animasi halus diatur CSS (scroll-behavior), jadi otomatis mati kalau pengguna memilih kurangi animasi.
    // Ikon langsung diganti sesuai tujuan, tidak menunggu animasi scroll selesai.
    if (pastEnd) {
      window.scrollTo({ top: 0 });
      showArrow(false);
    } else {
      chapterEnd.scrollIntoView({ block: "end" });
      showArrow(true);
    }
  });
}

// Penghitung karakter Comment ("12 / 500").
const commentBox = document.querySelector("textarea[data-counter]");
if (commentBox) {
  const counter = document.getElementById(commentBox.dataset.counter);
  commentBox.addEventListener("input", () => {
    counter.textContent = `${commentBox.value.length} / ${commentBox.maxLength}`;
  });
}

// Form berbahaya (Delete karya, Delete comment): tahan dulu, kirim hanya kalau user menekan Confirm.
// Judul dan isi dialog diambil dari atribut data-confirm-title dan data-confirm-message milik form.
const confirmDialog = document.getElementById("confirm-dialog");
let pendingForm = null;
document.querySelectorAll("form[data-confirm-title]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    pendingForm = form;
    // textContent: judul karya di pesan tidak dianggap HTML
    document.getElementById("confirm-title").textContent = form.dataset.confirmTitle;
    document.getElementById("confirm-message").textContent = form.dataset.confirmMessage;
    confirmDialog.showModal();
  });
});
confirmDialog.querySelector("[data-cancel]").addEventListener("click", () => confirmDialog.close());
// form.submit() mengirim form tanpa memicu event "submit" lagi, jadi dialog tidak muncul dua kali.
confirmDialog.querySelector("[data-confirm]").addEventListener("click", () => pendingForm.submit());
