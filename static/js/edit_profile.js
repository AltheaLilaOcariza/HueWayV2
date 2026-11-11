let temporaryPhotoData = null;

function previewProfileFile(event) {
    const file = event.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            temporaryPhotoData = e.target.result;
            const previewImg = document.getElementById('profileImagePreview');
            const previewText = document.getElementById('profilePreviewText');
            if (previewImg) {
                previewImg.src = temporaryPhotoData;
                previewImg.style.display = 'block';
            }
            if (previewText) {
                previewText.textContent = "Selected file: " + file.name;
            }
        };
        reader.readAsDataURL(file);
    }
}

function confirmPhotoUpload() {
    if (temporaryPhotoData) {
        const mainAvatar = document.getElementById('mainProfileAvatar');
        if (mainAvatar) {
            mainAvatar.src = temporaryPhotoData;
        }
    }
    const alertBox = document.getElementById('profileSuccessAlert');
    if (alertBox) {
        // CHANGED: the photo is only saved after clicking Save Changes
        alertBox.textContent = "Photo selected. Click Save Changes to keep it.";
        alertBox.style.display = 'block';
    }
    const modal = document.getElementById('changePhotoModal');
    if (modal) {
        modal.style.display = 'none';
    }
}
