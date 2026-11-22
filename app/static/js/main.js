// Tombol Log Out di navbar membuka dialog konfirmasi.
// Tombol Cancel di dalam dialog menutupnya sendiri lewat formmethod="dialog", tanpa JS.
const logoutButton = document.getElementById("logout-button");
if (logoutButton) {
  logoutButton.addEventListener("click", () => {
    document.getElementById("logout-dialog").showModal();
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

// Delete comment: tahan form dulu, kirim hanya kalau user menekan Confirm di dialog.
const deleteDialog = document.getElementById("delete-comment-dialog");
if (deleteDialog) {
  let pendingForm = null;
  document.querySelectorAll(".delete-comment-form").forEach((form) => {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      pendingForm = form;
      deleteDialog.showModal();
    });
  });
  deleteDialog.querySelector("[data-cancel]").addEventListener("click", () => deleteDialog.close());
  // form.submit() mengirim form tanpa memicu event "submit" lagi, jadi dialog tidak muncul dua kali.
  deleteDialog.querySelector("[data-confirm]").addEventListener("click", () => pendingForm.submit());
}
