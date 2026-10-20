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
        alertBox.textContent = "Profile picture uploaded successfully!";
        alertBox.style.display = 'block';
    }
    const modal = document.getElementById('changePhotoModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

document.addEventListener('DOMContentLoaded', function() {
    const editForm = document.getElementById('editProfileForm');
    if (editForm) {
        editForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const alertBox = document.getElementById('profileSuccessAlert');
            if (alertBox) {
                alertBox.textContent = "Profile changes saved successfully!";
                alertBox.style.display = 'block';
            }
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }
});