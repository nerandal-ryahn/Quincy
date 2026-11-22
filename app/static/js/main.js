// Tombol Log Out (di navbar dan di halaman Profile) membuka dialog konfirmasi.
// Tombol Cancel di dalam dialog menutupnya sendiri lewat formmethod="dialog", tanpa JS.
document.querySelectorAll("[data-logout]").forEach((button) => {
  button.addEventListener("click", () => {
    document.getElementById("logout-dialog").showModal();
  });
});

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
