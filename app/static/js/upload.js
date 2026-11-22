// Form Upload dikirim lewat fetch (tanpa reload halaman), supaya file yang sudah dipilih
// tidak hilang saat gagal dan tombol Retry bisa mengirim ulang isian yang sama.

const form = document.getElementById("upload-form");
const imageInput = document.getElementById("images");
const imageList = document.getElementById("image-list");
const statusBox = document.getElementById("upload-status");
const statusMessage = document.getElementById("upload-status-message");
const retryButton = document.getElementById("retry-button");
const submitButton = document.getElementById("submit-button");
const maxTotalSize = Number(form.dataset.maxTotal);

// Gambar bab dalam urutan yang diatur uploader. Urutan ini yang dikirim ke server.
let images = [];

// Form ilustrasi tidak punya input gambar bab, jadi bagian urutan gambar dilewati.
if (imageInput) {
  imageInput.addEventListener("change", () => {
    images = Array.from(imageInput.files);
    renderImageList();
  });
}

function renderImageList() {
  imageList.innerHTML = "";
  images.forEach((file, index) => {
    const item = document.createElement("li");
    item.className = "image-item";

    const preview = document.createElement("img");
    preview.src = URL.createObjectURL(file);
    preview.alt = "";
    preview.onload = () => URL.revokeObjectURL(preview.src); // bebaskan memori setelah tampil

    const name = document.createElement("span");
    name.className = "image-name";
    name.textContent = `${index + 1}. ${file.name}`; // textContent: nama file tidak dianggap HTML

    item.append(
      preview,
      name,
      makeMoveButton("▲", "Geser ke atas", index, -1),
      makeMoveButton("▼", "Geser ke bawah", index, 1),
    );
    imageList.append(item);
  });
}

function makeMoveButton(symbol, label, index, step) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "btn btn-secondary";
  button.textContent = symbol;
  button.setAttribute("aria-label", `${label}: gambar ${index + 1}`);
  button.disabled = index + step < 0 || index + step >= images.length;
  button.addEventListener("click", () => {
    // Tukar posisi gambar ini dengan tetangganya.
    [images[index], images[index + step]] = [images[index + step], images[index]];
    renderImageList();
  });
  return button;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  sendForm();
});

retryButton.addEventListener("click", sendForm);

async function sendForm() {
  clearMessages();

  const data = new FormData(form);
  if (imageInput) {
    // Ganti urutan pilihan asli dengan urutan yang sudah diatur uploader.
    data.delete("images");
    images.forEach((file) => data.append("images", file));
  }

  // Dicek di sini juga, karena server bisa memutus koneksi sebelum sempat membalas file yang terlalu besar.
  let totalSize = 0;
  data.forEach((value) => {
    if (value instanceof File) totalSize += value.size;
  });
  if (totalSize > maxTotalSize) {
    showFailed("Total ukuran file melebihi 40 MB. Kurangi jumlah atau ukuran gambar.", false);
    return;
  }

  setBusy(true);
  let response;
  try {
    response = await fetch(form.action, { method: "POST", body: data });
  } catch {
    setBusy(false);
    showFailed("Karya gagal diunggah karena jaringan tidak stabil. Coba lagi.", true);
    return;
  }

  const result = await response.json().catch(() => ({}));
  if (response.ok && result.redirect) {
    window.location.href = result.redirect;
    return;
  }

  setBusy(false);
  if (result.errors) {
    showFieldErrors(result.errors);
    showFailed("Periksa kembali isian yang ditandai.", false);
  } else {
    showFailed(result.message || "Karya gagal diunggah. Muat ulang halaman lalu coba lagi.", true);
  }
}

function showFieldErrors(errors) {
  for (const [field, message] of Object.entries(errors)) {
    const element = form.querySelector(`[data-error-for="${field}"]`);
    if (element) {
      element.textContent = message;
      element.hidden = false;
    }
  }
}

function showFailed(message, canRetry) {
  statusMessage.textContent = message;
  retryButton.hidden = !canRetry;
  statusBox.hidden = false;
  statusBox.scrollIntoView({ behavior: "smooth", block: "center" });
}

function clearMessages() {
  statusBox.hidden = true;
  form.querySelectorAll("[data-error-for]").forEach((element) => {
    element.hidden = true;
  });
}

function setBusy(isBusy) {
  submitButton.disabled = isBusy;
  retryButton.disabled = isBusy;
  submitButton.textContent = isBusy ? "Mengunggah..." : "Upload";
}
