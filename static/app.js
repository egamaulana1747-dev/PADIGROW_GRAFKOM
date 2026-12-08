// ---------- Navigasi dan visualisasi empat fase awal ----------
const homePage = document.getElementById("home-page");
const checkPage = document.getElementById("check-page");
const openCheckButton = document.getElementById("open-check");
const backHomeButton = document.getElementById("back-home");

const stageImage = document.getElementById("plant");
const stageTitle = document.getElementById("stage-title");
const stageText = document.getElementById("stage-text");
const stageVisual = document.getElementById("stage-visual");
const stageTree = document.getElementById("tree");
const stageButtons = document.querySelectorAll(".stage-button");

async function selectStage(key) {
  stageButtons.forEach(button => {
    button.classList.toggle("active", button.dataset.stage === key);
  });
  stageImage.classList.add("loading");

  try {
    const response = await fetch(`/api/stage/${encodeURIComponent(key)}`);
    if (!response.ok) throw new Error("Data fase tidak dapat dimuat.");
    const data = await response.json();

    stageTitle.textContent = data.title;
    stageText.textContent = data.info;
    stageVisual.replaceChildren();
    data.visual.forEach(item => {
      const li = document.createElement("li");
      li.textContent = item;
      stageVisual.appendChild(li);
    });
    stageTree.textContent = data.tree;

    stageImage.onload = () => stageImage.classList.remove("loading");
    stageImage.onerror = () => stageImage.classList.remove("loading");
    stageImage.src = `/render/${encodeURIComponent(key)}.png`;
  } catch (error) {
    stageTitle.textContent = "Gagal memuat data";
    stageText.textContent = "Pastikan server Flask masih berjalan, lalu muat ulang halaman.";
    stageImage.classList.remove("loading");
  }
}

stageButtons.forEach(button => {
  button.addEventListener("click", () => selectStage(button.dataset.stage));
});

function showCheckPage() {
  homePage.hidden = true;
  checkPage.hidden = false;
  window.scrollTo({ top: 0, behavior: "smooth" });
  refreshCheck();
}

function showHomePage() {
  checkPage.hidden = true;
  homePage.hidden = false;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

openCheckButton.addEventListener("click", showCheckPage);
backHomeButton.addEventListener("click", showHomePage);

// ---------- Fitur Cek Padimu: input, hasil fase, foto, dan render Pycairo ----------
const heightNumber = document.getElementById("height-number");
const heightSlider = document.getElementById("height-slider");
const bboxToggle = document.getElementById("bbox-toggle");
const checkCanvas = document.getElementById("check-canvas");
const canvasLoading = document.getElementById("canvas-loading");
const checkTree = document.getElementById("check-tree");
const phasePhotos = document.getElementById("phase-photos");

let checkTimer = null;
let checkRequestId = 0;

function setText(id, value) {
  document.getElementById(id).textContent = value || "";
}

function updatePhotoCards(photos, stageTitleText) {
  setText("photo-phase-label", `Foto referensi ${stageTitleText}`);
  phasePhotos.replaceChildren();

  photos.forEach((photoUrl, index) => {
    const card = document.createElement("figure");
    card.className = "photo-card";

    const placeholder = document.createElement("div");
    placeholder.className = "photo-fallback";
    placeholder.innerHTML = '<span aria-hidden="true">🌾</span><strong>Foto padi belum ditambahkan</strong><small>Tempatkan foto sesuai panduan folder</small>';

    const image = document.createElement("img");
    image.alt = `${stageTitleText} – foto referensi ${index + 1}`;
    image.loading = "lazy";
    image.addEventListener("load", () => {
      card.classList.add("has-photo");
      placeholder.hidden = true;
    });
    image.addEventListener("error", () => {
      card.classList.remove("has-photo");
      placeholder.hidden = false;
    });
    image.src = photoUrl;

    card.append(image, placeholder);
    phasePhotos.appendChild(card);
  });
}

function validHeightValue() {
  const raw = Number(heightNumber.value);
  if (!Number.isFinite(raw)) return null;
  if (raw < 5 || raw > 120) return null;
  return Math.round(raw * 10) / 10;
}

async function refreshCheck() {
  const currentId = ++checkRequestId;
  const height = validHeightValue();
  if (height === null) {
    heightNumber.setCustomValidity("Masukkan tinggi antara 5 sampai 120 cm.");
    heightNumber.reportValidity();
    return;
  }
  heightNumber.setCustomValidity("");
  heightNumber.value = height;
  heightSlider.value = Math.round(height);
  canvasLoading.textContent = "Merender visualisasi…";
  canvasLoading.hidden = false;

  try {
    const bbox = bboxToggle.checked ? "1" : "0";
    const response = await fetch(`/api/check?height_cm=${encodeURIComponent(height)}&bbox=${bbox}`);
    if (!response.ok) throw new Error("Hasil pemeriksaan tidak dapat dimuat.");
    const data = await response.json();
    if (currentId !== checkRequestId) return;

    setText("phase-badge", data.title);
    setText("result-height-label", `Input: ${data.height_cm} cm`);
    setText("result-phase", data.title);
    setText("result-info", data.info);
    setText("result-age", data.age);
    setText("result-standard", data.standard_height);
    setText("result-detail", data.visual_detail);
    setText("nutrition-title", data.nutrition_title);
    setText("nutrition-text", data.nutrition);
    setText("water-title", data.water_title);
    setText("water-text", data.water);
    updatePhotoCards(data.photos, data.title);

    checkTree.textContent = data.tree;
    checkCanvas.onload = () => {
      if (currentId === checkRequestId) canvasLoading.hidden = true;
    };
    checkCanvas.onerror = () => {
      if (currentId === checkRequestId) canvasLoading.textContent = "Gagal merender kanvas. Periksa instalasi Pycairo.";
    };
    // Tambahkan nomor permintaan agar browser tidak memakai gambar lama dari cache.
    checkCanvas.src = `${data.render_url}&v=${currentId}`;
  } catch (error) {
    canvasLoading.textContent = "Gagal memuat hasil. Pastikan server Flask masih berjalan.";
    canvasLoading.hidden = false;
  }
}

function scheduleCheck() {
  window.clearTimeout(checkTimer);
  checkTimer = window.setTimeout(refreshCheck, 100);
}

heightSlider.addEventListener("input", () => {
  heightNumber.value = heightSlider.value;
  scheduleCheck();
});
heightNumber.addEventListener("input", () => {
  if (heightNumber.value !== "") {
    const n = Number(heightNumber.value);
    if (Number.isFinite(n) && n >= 5 && n <= 120) heightSlider.value = n;
  }
  scheduleCheck();
});
heightNumber.addEventListener("change", refreshCheck);
bboxToggle.addEventListener("change", refreshCheck);

// Fase awal tetap ditampilkan otomatis, seperti perilaku proyek sebelumnya.
selectStage("bibit");
// Isi awal fitur Cek Padimu tersedia ketika pengguna berpindah ke halaman tersebut.
