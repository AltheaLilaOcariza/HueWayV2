/* ---------- Elements ---------- */
const video       = document.getElementById('video');
const label       = document.getElementById('colorLabel');
const hexEl    = document.getElementById('colorHex');
const swatchEl = document.getElementById('colorSwatch');
const noteEl   = document.getElementById('colorNote');
const csrf        = document.querySelector('meta[name="csrf-token"]').content;
const scanUrl     = document.body.dataset.scanUrl;
const captureBtn  = document.getElementById('captureBtn');
const downloadBtn = document.getElementById('downloadBtn');

const modal       = document.getElementById('uploadModal');
const fileInput   = document.getElementById('photoFileInput');
const previewImg  = document.getElementById('imagePreview');
const previewTxt  = document.getElementById('uploadPreviewText');
const confirmBtn  = document.getElementById('confirmScan');
const dropzone    = document.getElementById('dropzone');

let lastBlob   = null;   // last captured/uploaded image, used by Download
let pickedFile = null;   // file chosen in the upload modal

/* ---------- Camera ---------- */
async function startCamera() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: 'environment' } },  // rear on phones, webcam on laptops
      audio: false,
    });
    video.srcObject = stream;
  } catch (err) {
    console.error('Error accessing camera:', err);
    label.textContent = 'Camera unavailable';
  }
}
startCamera();   // script is loaded with `defer`, so the DOM is ready

/* ---------- Send an image to Django/OpenCV ---------- */
async function analyze(blob, save = false) {
  lastBlob = blob;
  label.textContent = '...';
  hexEl.textContent = '';
  noteEl.textContent = '';

  const form = new FormData();
  form.append('image', blob, 'frame.jpg');
  if (save) form.append('save', '1');

  try {
    const res = await fetch(scanUrl, {
      method: 'POST',
      headers: { 'X-CSRFToken': csrf },
      body: form,
    });
    if (!res.ok) throw new Error('Request failed');
    const data = await res.json();

    label.textContent = data.name;
    hexEl.textContent = data.hex;
    swatchEl.style.backgroundColor = data.hex;

    if (data.saved) noteEl.textContent = 'Saved to history';
    else if (data.reason === 'login') noteEl.textContent = 'Log in to save scans';
  } catch (err) {
    console.error(err);
    label.textContent = 'Scan failed';
  }
}

/* ---------- Capture (saves to history) ---------- */
captureBtn.addEventListener('click', () => {
  if (!video.videoWidth) return;
  const c = document.createElement('canvas');
  c.width = video.videoWidth;
  c.height = video.videoHeight;
  c.getContext('2d').drawImage(video, 0, 0);
  c.toBlob(blob => blob && analyze(blob, true), 'image/jpeg', 0.9);
});

/* ---------- Download last capture ---------- */
downloadBtn.addEventListener('click', () => {
  if (!lastBlob) { label.textContent = 'Capture first'; return; }
  const a = document.createElement('a');
  a.href = URL.createObjectURL(lastBlob);
  a.download = 'hueway-scan.jpg';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
});

/* ---------- Upload modal ---------- */
function openModal()  { modal.hidden = false; }
function closeModal() { modal.hidden = true; }

document.getElementById('openUpload').addEventListener('click', openModal);
document.getElementById('closeUpload').addEventListener('click', closeModal);
modal.addEventListener('click', e => { if (e.target === modal) closeModal(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

function showPreview(file) {
  if (!file || !file.type.startsWith('image/')) return;
  pickedFile = file;
  const reader = new FileReader();
  reader.onload = e => {
    previewImg.src = e.target.result;
    previewImg.hidden = false;
    previewTxt.textContent = 'Selected file: ' + file.name;
    confirmBtn.disabled = false;
  };
  reader.readAsDataURL(file);
}

fileInput.addEventListener('change', e => showPreview(e.target.files[0]));

/* Drag & drop */
['dragenter', 'dragover'].forEach(ev =>
  dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.add('is-over'); }));
['dragleave', 'drop'].forEach(ev =>
  dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.remove('is-over'); }));
dropzone.addEventListener('drop', e => showPreview(e.dataTransfer.files[0]));

/* ---------- Upload confirm (analyze only, not saved) ---------- */
confirmBtn.addEventListener('click', () => {
  if (!pickedFile) return;
  analyze(pickedFile, false);
  closeModal();
});


/* ---------- TEMP: outline the area being scanned ---------- */
/*
const DEBUG_OUTLINE = true;   // set to false (or delete this block) to remove

if (DEBUG_OUTLINE) {
  const box = document.createElement('div');
  box.className = 'scan-debug';
  video.parentElement.appendChild(box);

  function drawDebugBox() {
    const vw = video.videoWidth, vh = video.videoHeight;
    if (!vw || !vh) return;

    // Same patch size the Python view uses
    const patchSize = Math.min(Math.max(5, Math.min(31, Math.floor(Math.min(vw, vh) / 30))), vw, vh);
    const patch = 2 * Math.floor(patchSize / 2) + 1;

    // object-fit: cover scales the video up to fill the viewfinder
    const W = video.clientWidth, H = video.clientHeight;
    const scale = Math.max(W / vw, H / vh);
    const size = patch * scale;                    // in screen pixels

    box.style.width  = size + 'px';
    box.style.height = size + 'px';
  }

  video.addEventListener('loadedmetadata', drawDebugBox);
  video.addEventListener('resize', drawDebugBox);
  window.addEventListener('resize', drawDebugBox);
}
*/