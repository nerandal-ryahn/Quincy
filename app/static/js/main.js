// Tombol Log Out di navbar membuka dialog konfirmasi.
// Tombol Cancel di dalam dialog menutupnya sendiri lewat formmethod="dialog", tanpa JS.
const logoutButton = document.getElementById("logout-button");
if (logoutButton) {
  logoutButton.addEventListener("click", () => {
    document.getElementById("logout-dialog").showModal();
  });
}
