// Ganti foto profil (halaman Profile): pilih file -> popup crop -> Save mengirim hasil crop lewat form biasa.
// Crop dilakukan di browser dengan <canvas>, jadi tidak perlu library tambahan.
// Hasilnya persegi 256x256; bentuk bulatnya cukup dari CSS (border-radius), sama seperti bulatan di navbar.
const avatarForm = document.getElementById("avatar-form");
const avatarInput = document.getElementById("avatar-input");
const avatarError = document.getElementById("avatar-error");
const cropDialog = document.getElementById("avatar-dialog");
const cropStage = cropDialog.querySelector(".crop-stage");
const cropImage = cropDialog.querySelector(".crop-image");
const cropZoom = document.getElementById("crop-zoom");
const cropSave = cropDialog.querySelector("[data-crop-save]");

const OUTPUT_SIZE = 256;
const ALLOWED_TYPES = ["image/png", "image/jpeg"];
const KEY_STEP = 10; // px per tekan tombol panah
const KEY_MOVES = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };

let stageSize = 0; // lebar (= tinggi) area crop di layar, px
let baseScale = 1; // skala terkecil supaya gambar menutupi seluruh area crop
let currentScale = 1;
let x = 0; // posisi pojok kiri atas gambar di dalam area crop, px
let y = 0;
let objectUrl = null;
let drag = null;
let submitting = false;

function showError(message) {
  avatarError.textContent = message;
  avatarError.hidden = false;
}

// Gambar tidak boleh digeser sampai ada bagian kosong di dalam area crop.
function render() {
  const width = cropImage.naturalWidth * currentScale;
  const height = cropImage.naturalHeight * currentScale;
  x = Math.min(0, Math.max(stageSize - width, x));
  y = Math.min(0, Math.max(stageSize - height, y));
  cropImage.style.width = `${width}px`;
  cropImage.style.transform = `translate(${x}px, ${y}px)`;
}

avatarInput.addEventListener("change", () => {
  const file = avatarInput.files[0];
  avatarError.hidden = true;
  if (!file) return;
  if (!ALLOWED_TYPES.includes(file.type)) {
    showError("Foto profil: format harus PNG, JPG, atau JPEG.");
    avatarInput.value = "";
    return;
  }
  objectUrl = URL.createObjectURL(file);
  cropImage.src = objectUrl;
});

cropImage.addEventListener("load", () => {
  cropDialog.showModal(); // dibuka dulu supaya ukuran area crop bisa diukur
  stageSize = cropStage.clientWidth;
  baseScale = stageSize / Math.min(cropImage.naturalWidth, cropImage.naturalHeight);
  cropZoom.value = 1;
  currentScale = baseScale;
  // Mulai dari tengah gambar.
  x = (stageSize - cropImage.naturalWidth * currentScale) / 2;
  y = (stageSize - cropImage.naturalHeight * currentScale) / 2;
  render();
  cropStage.focus();
});

cropImage.addEventListener("error", () => {
  if (!objectUrl) return; // src dikosongkan saat popup ditutup, bukan error
  showError("Foto profil: file rusak atau bukan gambar.");
  cropDialog.close();
});

// Zoom dari titik tengah lingkaran, supaya bagian yang sedang di tengah tetap di tengah.
cropZoom.addEventListener("input", () => {
  const newScale = baseScale * cropZoom.valueAsNumber;
  const center = stageSize / 2;
  x = center - ((center - x) * newScale) / currentScale;
  y = center - ((center - y) * newScale) / currentScale;
  currentScale = newScale;
  render();
});

// Geser dengan mouse atau jari. setPointerCapture: tetap ikut walau kursor keluar area crop.
cropStage.addEventListener("pointerdown", (event) => {
  drag = { startX: event.clientX - x, startY: event.clientY - y };
  cropStage.setPointerCapture(event.pointerId);
});
cropStage.addEventListener("pointermove", (event) => {
  if (!drag) return;
  x = event.clientX - drag.startX;
  y = event.clientY - drag.startY;
  render();
});
cropStage.addEventListener("pointerup", () => { drag = null; });
cropStage.addEventListener("pointercancel", () => { drag = null; });

// Geser dengan tombol panah (untuk yang tidak memakai mouse).
cropStage.addEventListener("keydown", (event) => {
  const move = KEY_MOVES[event.key];
  if (!move) return;
  event.preventDefault(); // jangan ikut menggulir halaman
  x += move[0] * KEY_STEP;
  y += move[1] * KEY_STEP;
  render();
});

cropDialog.querySelector("[data-crop-cancel]").addEventListener("click", () => cropDialog.close());

// Popup tertutup (Cancel, tombol Esc, atau gagal muat): buang file yang dipilih kalau tidak jadi dikirim.
cropDialog.addEventListener("close", () => {
  if (submitting) return;
  avatarInput.value = "";
  URL.revokeObjectURL(objectUrl);
  objectUrl = null;
  cropImage.removeAttribute("src");
});

cropSave.addEventListener("click", () => {
  // Potong bagian gambar asli yang terlihat di area crop, lalu perkecil jadi 256x256.
  const canvas = document.createElement("canvas");
  canvas.width = OUTPUT_SIZE;
  canvas.height = OUTPUT_SIZE;
  const sourceSize = stageSize / currentScale;
  canvas.getContext("2d").drawImage(
    cropImage, -x / currentScale, -y / currentScale, sourceSize, sourceSize, 0, 0, OUTPUT_SIZE, OUTPUT_SIZE,
  );
  canvas.toBlob((blob) => {
    // Ganti file di input dengan hasil crop, lalu kirim form seperti biasa (server membalas pesan Success!/Failed!).
    const files = new DataTransfer();
    files.items.add(new File([blob], "avatar.png", { type: "image/png" }));
    avatarInput.files = files.files;
    submitting = true;
    cropSave.disabled = true;
    cropSave.textContent = "Menyimpan...";
    avatarForm.submit();
  }, "image/png");
});
