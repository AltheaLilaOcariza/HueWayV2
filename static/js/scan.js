/* ---------- Elements ---------- */
const video       = document.getElementById('video');
const label       = document.getElementById('colorLabel');
const hexEl       = document.getElementById('colorHex');
const swatchEl    = document.getElementById('colorSwatch');
const noteEl      = document.getElementById('colorNote');
const contentEl   = document.getElementById('colorContent');
const csrf        = document.querySelector('meta[name="csrf-token"]').content;
const scanUrl     = document.body.dataset.scanUrl;
const isLoggedIn  = document.body.dataset.loggedIn === 'true';
const captureBtn  = document.getElementById('captureBtn');

/* These only exist for logged-in users */
const openUpload  = document.getElementById('openUpload');
const modal       = document.getElementById('uploadModal');
const fileInput   = document.getElementById('photoFileInput');
const previewImg  = document.getElementById('imagePreview');
const previewTxt  = document.getElementById('uploadPreviewText');
const confirmBtn  = document.getElementById('confirmScan');
const dropzone    = document.getElementById('dropzone');
const closeUpload = document.getElementById('closeUpload');

let pickedFile = null;

const LOADING_MS = 1000;   // minimum time the loading sign is shown
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

/* ---------- Camera ---------- */
async function startCamera() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: 'environment' } },
      audio: false,
    });

    video.srcObject = stream;

    const track = stream.getVideoTracks()[0];
    const settings = track.getSettings();

    // Detect whether the selected camera is the front camera
    const isFrontCamera = settings.facingMode === 'user';

    // Mirror front camera and laptop webcam
    video.style.transform = isFrontCamera || !settings.facingMode
      ? 'scaleX(-1)'
      : 'none';

  } catch (err) {
    console.error('Error accessing camera:', err);
    label.textContent = 'Camera unavailable';
  }
}
startCamera();

/* ---------- Send an image to Django/OpenCV ---------- */
async function requestScan(blob, save) {
  const form = new FormData();
  form.append('image', blob, 'frame.jpg');
  if (save) form.append('save', '1');

  const res = await fetch(scanUrl, {
    method: 'POST',
    headers: { 'X-CSRFToken': csrf },
    body: form,
  });
  if (!res.ok) throw new Error('Request failed');
  return res.json();
}

async function analyze(blob, save = false) {
  captureBtn.disabled = true;          // block double clicks while scanning
  contentEl.classList.add('is-loading');

  try {
    // Wait for the result AND at least 1 second, whichever is longer
    const [data] = await Promise.all([requestScan(blob, save), wait(LOADING_MS)]);

    label.textContent = data.name;
    hexEl.textContent = data.hex;
    swatchEl.style.backgroundColor = data.hex;
    noteEl.textContent = '';
    if (data.saved) noteEl.textContent = 'Saved to history';
    else if (data.reason === 'login') noteEl.textContent = 'Log in to save scans';

    contentEl.classList.remove('is-loading');
    HueWaySound.play();
  } catch (err) {
    console.error(err);
    contentEl.classList.remove('is-loading');
    label.textContent = 'Scan failed';
    hexEl.textContent = '';
    noteEl.textContent = '';
  } finally {
    captureBtn.disabled = false;
  }
}

/* ---------- Capture (saves to history when logged in) ---------- */
captureBtn.addEventListener('click', () => {
  if (!video.videoWidth) return;
  // Vibrate immediately when Capture is pressed
  HueWaySound.vibrate();
  HueWaySound.unlock();
  const c = document.createElement('canvas');
  c.width = video.videoWidth;
  c.height = video.videoHeight;
  c.getContext('2d').drawImage(video, 0, 0);
  c.toBlob(blob => blob && analyze(blob, true), 'image/jpeg', 0.9);
});

/* ---------- Upload modal (logged-in users only) ---------- */
if (modal) {
  const openModal  = () => { modal.hidden = false; };
  const closeModal = () => { modal.hidden = true; };

  openUpload.addEventListener('click', openModal);
  closeUpload.addEventListener('click', closeModal);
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

  ['dragenter', 'dragover'].forEach(ev =>
    dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.add('is-over'); }));
  ['dragleave', 'drop'].forEach(ev =>
    dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.remove('is-over'); }));
  dropzone.addEventListener('drop', e => showPreview(e.dataTransfer.files[0]));

  function resetUpload() {
    pickedFile = null;
    fileInput.value = '';
    previewImg.hidden = true;
    previewImg.removeAttribute('src');
    previewTxt.textContent = '📁 Click here or drag & drop your photo here';
    confirmBtn.disabled = true;
  }

  confirmBtn.addEventListener('click', () => {
    if (!pickedFile) return;
    HueWaySound.unlock();
    analyze(pickedFile, isLoggedIn);   // saves only for logged-in users
    closeModal();
    resetUpload();
  });
}