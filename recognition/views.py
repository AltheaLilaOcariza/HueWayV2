from django.shortcuts import render

# Create your views here.
def scan_view(request):
    return render(request, 'recognition/scan.html')

# OpenCV and NumPy are used for image processing and color analysis
import cv2
import numpy as np
from django.http import JsonResponse
from django.views.decorators.http import require_POST

# Extend this list as much as you like [to be converted to database later]
NAMED_COLORS = {
    "Red": (220, 20, 60), "Orange": (255, 140, 0), "Yellow": (255, 215, 0),
    "Green": (34, 139, 34), "Lime": (50, 205, 50), "Teal": (0, 128, 128),
    "Cyan": (0, 255, 255), "Sky Blue": (135, 206, 235), "Blue": (30, 60, 200),
    "Navy": (0, 0, 128), "Purple": (128, 0, 128), "Violet": (148, 0, 211),
    "Pink": (255, 105, 180), "Magenta": (255, 0, 255), "Brown": (139, 69, 19),
    "Beige": (245, 245, 220), "White": (255, 255, 255), "Gray": (128, 128, 128),
    "Black": (0, 0, 0), "Maroon": (128, 0, 0), "Olive": (128, 128, 0),
    "Coral": (255, 127, 80), "Gold": (255, 200, 0),
}


def rgb_to_lab(rgb):
    # float32 in 0..1 gives true CIE LAB values from OpenCV
    px = np.array([[rgb]], dtype=np.float32) / 255.0
    return cv2.cvtColor(px, cv2.COLOR_RGB2LAB)[0, 0]


NAMED_LAB = {name: rgb_to_lab(rgb) for name, rgb in NAMED_COLORS.items()}


def name_color(rgb):
    lab = rgb_to_lab(rgb)
    return min(NAMED_LAB, key=lambda n: np.linalg.norm(NAMED_LAB[n] - lab))


def to_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(*[int(v) for v in rgb])


@require_POST
def scan_color(request):
    f = request.FILES.get("image")
    if not f or f.size > 5 * 1024 * 1024:
        return JsonResponse({"error": "Missing or too large image"}, status=400)

    img = cv2.imdecode(np.frombuffer(f.read(), np.uint8), cv2.IMREAD_COLOR)  # BGR
    if img is None:
        return JsonResponse({"error": "Invalid image"}, status=400)

    h, w = img.shape[:2]

    # --- Color at the crosshair: median of a small center patch ---
    r = max(4, min(h, w) // 40)
    cy, cx = h // 2, w // 2
    patch = img[cy - r:cy + r + 1, cx - r:cx + r + 1].reshape(-1, 3)
    b, g, rr = np.median(patch, axis=0)
    center_rgb = (rr, g, b)

    # --- Palette: k-means on a downsized copy ---
    small = cv2.resize(img, (100, max(1, int(100 * h / w))))
    pixels = small.reshape(-1, 3).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, labels, centers = cv2.kmeans(pixels, 5, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.flatten(), minlength=5)
    order = np.argsort(-counts)
    palette = [
        {
            "hex": to_hex(centers[i][::-1]),   # BGR -> RGB
            "percent": round(100 * counts[i] / counts.sum()),
        }
        for i in order
    ]

    return JsonResponse({
        "hex": to_hex(center_rgb),
        "name": name_color(center_rgb),
        "palette": palette,
    })