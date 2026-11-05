import logging

import cv2
import numpy as np

from skimage.color import deltaE_ciede2000

from django.core.files.base import ContentFile
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .models import Scan

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy as _

logger = logging.getLogger(__name__)


# ============================================================
# 1. GENERAL SETTINGS
# ============================================================

MAX_UPLOAD_SIZE = 5 * 1024 * 1024  # 5 MB

# The longest image dimension is reduced before palette analysis.
MAX_PALETTE_DIMENSION = 200

# Number of color clusters to attempt for palette extraction.
PALETTE_CLUSTERS = 5

# Minimum percentage required for a palette color to be shown.
MIN_PALETTE_PERCENT = 2.0

# Colors with very similar Lab values may be merged.
PALETTE_MERGE_THRESHOLD = 8.0

# A larger center patch can accidentally include the background.
# The actual patch size is adjusted for the uploaded image.
MIN_CENTER_PATCH_SIZE = 5
MAX_CENTER_PATCH_SIZE = 31

# If the best and second-best color names are too similar in
# perceptual distance, the result may be ambiguous.
AMBIGUITY_DISTANCE_GAP = 8.0


# ============================================================
# 2. COLOR REFERENCE PALETTE
# ============================================================

# RGB reference values.
#
# These values represent reference shades, not every possible
# shade a camera might capture.
#
# You can extend this dictionary as your project develops.

from django.utils.translation import gettext_lazy as _

NAMED_COLORS = {
    # Basic colors
    _("Red"): (220, 20, 60),
    _("Orange"): (255, 140, 0),
    _("Yellow"): (255, 215, 0),
    _("Green"): (34, 139, 34),
    _("Blue"): (30, 60, 200),
    _("Purple"): (128, 0, 128),
    _("Pink"): (255, 105, 180),
    _("Brown"): (139, 69, 19),
    _("Black"): (0, 0, 0),
    _("White"): (255, 255, 255),
    _("Gray"): (128, 128, 128),

    # Reds
    _("Dark Red"): (139, 0, 0),
    _("Crimson"): (220, 20, 60),
    _("Firebrick"): (178, 34, 34),
    _("Tomato"): (255, 99, 71),
    _("Salmon"): (250, 128, 114),
    _("Coral"): (255, 127, 80),
    _("Light Coral"): (240, 128, 128),
    _("Indian Red"): (205, 92, 92),

    # Oranges and yellows
    _("Dark Orange"): (255, 140, 0),
    _("Peach"): (255, 218, 185),
    _("Gold"): (255, 215, 0),
    _("Goldenrod"): (218, 165, 32),
    _("Khaki"): (240, 230, 140),
    _("Light Yellow"): (255, 255, 224),
    _("Mustard"): (225, 173, 1),

    # Greens
    _("Dark Green"): (0, 100, 0),
    _("Forest Green"): (34, 139, 34),
    _("Lime"): (50, 205, 50),
    _("Lime Green"): (50, 205, 50),
    _("Olive"): (128, 128, 0),
    _("Olive Drab"): (107, 142, 35),
    _("Mint Green"): (152, 255, 152),
    _("Sea Green"): (46, 139, 87),
    _("Spring Green"): (0, 255, 127),
    _("Pale Green"): (152, 251, 152),

    # Blue and cyan shades
    _("Navy"): (0, 0, 128),
    _("Dark Blue"): (0, 0, 139),
    _("Royal Blue"): (65, 105, 225),
    _("Steel Blue"): (70, 130, 180),
    _("Sky Blue"): (135, 206, 235),
    _("Light Blue"): (173, 216, 230),
    _("Powder Blue"): (176, 224, 230),
    _("Cyan"): (0, 255, 255),
    _("Teal"): (0, 128, 128),
    _("Turquoise"): (64, 224, 208),
    _("Aquamarine"): (127, 255, 212),
    _("Dodger Blue"): (30, 144, 255),

    # Purple and pink shades
    _("Violet"): (148, 0, 211),
    _("Indigo"): (75, 0, 130),
    _("Lavender"): (230, 230, 250),
    _("Plum"): (221, 160, 221),
    _("Orchid"): (218, 112, 214),
    _("Magenta"): (255, 0, 255),
    _("Fuchsia"): (255, 0, 255),
    _("Hot Pink"): (255, 105, 180),
    _("Deep Pink"): (255, 20, 147),
    _("Light Pink"): (255, 182, 193),
    _("Rose"): (255, 0, 127),
    _("Mauve"): (224, 176, 255),

    # Brown and neutral shades
    _("Maroon"): (128, 0, 0),
    _("Chocolate"): (210, 105, 30),
    _("Saddle Brown"): (139, 69, 19),
    _("Tan"): (210, 180, 140),
    _("Beige"): (245, 245, 220),
    _("Cream"): (255, 253, 208),
    _("Ivory"): (255, 255, 240),
    _("Wheat"): (245, 222, 179),
    _("Burlywood"): (222, 184, 135),
    _("Rosy Brown"): (188, 143, 143),

    # Grays and near-black shades
    _("Dark Gray"): (64, 64, 64),
    _("Dim Gray"): (105, 105, 105),
    _("Slate Gray"): (112, 128, 144),
    _("Silver"): (192, 192, 192),
    _("Light Gray"): (211, 211, 211),
    _("Gainsboro"): (220, 220, 220),
    _("Charcoal"): (54, 69, 79),
    _("Off White"): (250, 249, 246),
}

# ============================================================
# 3. COLOR CONVERSION UTILITIES
# ============================================================

def clamp_rgb(rgb):
    """
    Ensure RGB values are integers between 0 and 255.
    """

    return tuple(
        int(np.clip(round(float(value)), 0, 255))
        for value in rgb
    )


def to_hex(rgb):
    """
    Convert an RGB tuple to a hexadecimal color string.
    Example: (255, 0, 0) -> '#FF0000'
    """

    r, g, b = clamp_rgb(rgb)

    return "#{:02X}{:02X}{:02X}".format(r, g, b)


def rgb_to_lab(rgb):
    """
    Convert an RGB color to CIE Lab.

    OpenCV expects floating-point RGB input in the range 0..1
    when using COLOR_RGB2LAB with float32 input.

    The returned Lab values use the conventional approximate
    ranges L*: 0..100, a*, b*.
    """

    rgb_array = np.asarray(
        clamp_rgb(rgb),
        dtype=np.float32
    ).reshape(1, 1, 3) / 255.0

    lab = cv2.cvtColor(
        rgb_array,
        cv2.COLOR_RGB2LAB
    )

    return lab[0, 0].astype(np.float64)


def lab_to_rgb(lab):
    """
    Convert CIE Lab back to RGB.
    """

    lab_array = np.asarray(
        lab,
        dtype=np.float32
    ).reshape(1, 1, 3)

    rgb = cv2.cvtColor(
        lab_array,
        cv2.COLOR_LAB2RGB
    )[0, 0]

    rgb = np.clip(rgb * 255.0, 0, 255)

    return clamp_rgb(rgb)


def rgb_array_to_lab(rgb_array):
    """
    Convert an array of RGB pixels to Lab.

    Input shape:
        (number_of_pixels, 3)

    Input RGB values must be in the 0..255 range.
    """

    rgb_array = np.asarray(
        rgb_array,
        dtype=np.float32
    )

    rgb_array = np.clip(
        rgb_array,
        0,
        255
    )

    rgb_array = rgb_array.reshape(-1, 1, 3) / 255.0

    lab_array = cv2.cvtColor(
        rgb_array,
        cv2.COLOR_RGB2LAB
    )

    return lab_array.reshape(-1, 3).astype(np.float64)


# ============================================================
# 4. PREPARE THE REFERENCE COLORS
# ============================================================

# Keep one name per RGB value so duplicates don't trigger false ambiguity
_unique = {}
for _name, _rgb in NAMED_COLORS.items():
    _unique.setdefault(_rgb, _name)
NAMED_COLORS = {name: rgb for rgb, name in _unique.items()}

NAMED_LAB = {
    name: rgb_to_lab(rgb)
    for name, rgb in NAMED_COLORS.items()
}


def color_distance(lab1, lab2):
    """
    Calculate the CIEDE2000 perceptual color difference.

    A smaller result means the colors are more similar.

    This is a color-distance measurement, not a probability.
    """

    lab1 = np.asarray(
        lab1,
        dtype=np.float64
    ).reshape(1, 1, 3)

    lab2 = np.asarray(
        lab2,
        dtype=np.float64
    ).reshape(1, 1, 3)

    result = deltaE_ciede2000(lab1, lab2)

    return float(result[0, 0])


# ============================================================
# 5. COLOR NAMING AND AMBIGUITY HANDLING
# ============================================================

def identify_color(rgb):
    """
    Find the closest named reference color.

    Returns:
        {
            "name": ...,
            "distance": ...,
            "second_name": ...,
            "second_distance": ...,
            "ambiguous": ...
        }

    The distance is not a confidence probability.
    """

    lab = rgb_to_lab(rgb)

    distances = []

    for name, reference_lab in NAMED_LAB.items():
        distance = color_distance(
            lab,
            reference_lab
        )

        distances.append(
            (name, distance)
        )

    distances.sort(key=lambda item: item[1])

    best_name, best_distance = distances[0]

    if len(distances) > 1:
        second_name, second_distance = distances[1]
    else:
        second_name = None
        second_distance = None

    ambiguous = (
        second_distance is not None
        and (second_distance - best_distance)
        <= AMBIGUITY_DISTANCE_GAP
    )

    return {
        "name": best_name,
        "distance": round(best_distance, 2),
        "second_name": second_name,
        "second_distance": (
            round(second_distance, 2)
            if second_distance is not None
            else None
        ),
        "ambiguous": ambiguous,
    }


def name_color(rgb):
    """
    Backward-compatible helper for code that only needs a name.
    """

    return identify_color(rgb)["name"]


# ============================================================
# 6. IMAGE VALIDATION AND DECODING
# ============================================================

def decode_uploaded_image(uploaded_file):
    """
    Decode an uploaded image into an OpenCV BGR image.

    Returns None if the file cannot be decoded.
    """

    try:
        image_bytes = uploaded_file.read()

        if not image_bytes:
            return None

        buffer = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        image = cv2.imdecode(
            buffer,
            cv2.IMREAD_COLOR
        )

        return image

    except (ValueError, cv2.error):
        logger.exception("Unable to decode uploaded image.")
        return None


# ============================================================
# 7. CENTER COLOR SAMPLING
# ============================================================

def get_center_color(image):
    """
    Sample a smaller patch around the image center.

    A median is used instead of a mean because a few bright
    reflections or noisy pixels can affect an average.

    Returns:
        rgb: representative center color
        patch_rgb: sampled RGB patch
    """

    height, width = image.shape[:2]

    # Keep the patch relatively small so it is less likely
    # to include the surrounding background.
    shortest_dimension = min(height, width)

    patch_size = int(
        np.clip(
            shortest_dimension // 30,
            MIN_CENTER_PATCH_SIZE,
            MAX_CENTER_PATCH_SIZE
        )
    )

    # Ensure the patch does not exceed the image dimensions.
    patch_size = min(
        patch_size,
        height,
        width
    )

    center_y = height // 2
    center_x = width // 2

    half = patch_size // 2

    y0 = max(0, center_y - half)
    y1 = min(height, center_y + half + 1)

    x0 = max(0, center_x - half)
    x1 = min(width, center_x + half + 1)

    # OpenCV stores pixels as BGR.
    patch_bgr = image[y0:y1, x0:x1]

    # Convert to RGB before color analysis.
    patch_rgb = cv2.cvtColor(
        patch_bgr,
        cv2.COLOR_BGR2RGB
    )

    # Median color is more resistant to isolated outliers.
    median_rgb = np.median(
        patch_rgb.reshape(-1, 3),
        axis=0
    )

    center_rgb = clamp_rgb(median_rgb)

    return center_rgb, patch_rgb


# ============================================================
# 8. LIGHTING WARNINGS
# ============================================================

def get_lighting_warning(image):
    """
    Detect unusually dark or bright images.

    This is only a basic warning. It cannot reliably detect
    every shadow, reflection, or incorrect white balance.
    """

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    brightness = float(np.mean(gray))

    if brightness < 45:
        return {
            "warning": "dark_image",
            "message": (
                "The image appears dark. Try taking the photo "
                "in a brighter, evenly lit area."
            ),
            "brightness": round(brightness, 1),
        }

    if brightness > 220:
        return {
            "warning": "bright_image",
            "message": (
                "The image appears very bright. Avoid direct "
                "light or reflections and try again."
            ),
            "brightness": round(brightness, 1),
        }

    return {
        "warning": None,
        "message": None,
        "brightness": round(brightness, 1),
    }


# ============================================================
# 9. IMAGE RESIZING FOR PALETTE EXTRACTION
# ============================================================

def resize_for_palette(image):
    """
    Resize an image while preserving its aspect ratio.

    The longest dimension is limited to MAX_PALETTE_DIMENSION.
    """

    height, width = image.shape[:2]

    longest_dimension = max(height, width)

    if longest_dimension <= MAX_PALETTE_DIMENSION:
        return image.copy()

    scale = MAX_PALETTE_DIMENSION / longest_dimension

    new_width = max(
        1,
        int(round(width * scale))
    )

    new_height = max(
        1,
        int(round(height * scale))
    )

    return cv2.resize(
        image,
        (new_width, new_height),
        interpolation=cv2.INTER_AREA
    )


# ============================================================
# 10. COLOR PALETTE GENERATION
# ============================================================

def merge_similar_palette_colors(colors):
    """
    Merge similar palette entries using CIEDE2000 distance.

    Each item contains:
        {
            "rgb": (r, g, b),
            "lab": Lab values,
            "count": pixel count
        }

    The most common colors are processed first.
    """

    if not colors:
        return []

    colors = sorted(
        colors,
        key=lambda item: item["count"],
        reverse=True
    )

    merged = []

    for color in colors:
        matching_entry = None

        for entry in merged:
            distance = color_distance(
                color["lab"],
                entry["lab"]
            )

            if distance <= PALETTE_MERGE_THRESHOLD:
                matching_entry = entry
                break

        if matching_entry is None:
            merged.append({
                "rgb": color["rgb"],
                "lab": color["lab"],
                "count": color["count"],
            })
        else:
            # Weight the representative color by pixel count.
            old_count = matching_entry["count"]
            new_count = color["count"]
            total_count = old_count + new_count

            old_rgb = np.asarray(
                matching_entry["rgb"],
                dtype=np.float64
            )

            new_rgb = np.asarray(
                color["rgb"],
                dtype=np.float64
            )

            combined_rgb = (
                old_rgb * old_count
                + new_rgb * new_count
            ) / total_count

            matching_entry["rgb"] = clamp_rgb(
                combined_rgb
            )

            matching_entry["lab"] = rgb_to_lab(
                matching_entry["rgb"]
            )

            matching_entry["count"] = total_count

    return merged


def extract_palette(image, number_of_colors=PALETTE_CLUSTERS):
    """
    Extract the dominant colors from an image.

    Steps:
        1. Resize the image.
        2. Convert BGR pixels to RGB.
        3. Convert RGB pixels to Lab.
        4. Cluster pixels in Lab space.
        5. Remove tiny clusters.
        6. Merge similar colors.
        7. Return named colors, hex values, and percentages.

    Percentages are approximate because clustering operates
    on a resized version of the uploaded image.
    """

    small_bgr = resize_for_palette(image)

    small_rgb = cv2.cvtColor(
        small_bgr,
        cv2.COLOR_BGR2RGB
    )

    rgb_pixels = small_rgb.reshape(
        -1,
        3
    )

    # Very small images may contain fewer pixels than clusters.
    number_of_colors = max(
        1,
        min(
            int(number_of_colors),
            len(rgb_pixels)
        )
    )

    lab_pixels = rgb_array_to_lab(
        rgb_pixels
    )

    pixels = np.ascontiguousarray(
        lab_pixels,
        dtype=np.float32
    )

    criteria = (
        cv2.TERM_CRITERIA_EPS
        + cv2.TERM_CRITERIA_MAX_ITER,
        50,
        0.2
    )

    try:
        _, labels, centers = cv2.kmeans(
            pixels,
            number_of_colors,
            None,
            criteria,
            5,
            cv2.KMEANS_PP_CENTERS
        )

    except cv2.error:
        logger.exception("Palette clustering failed.")

        # Fall back to the image's overall median color.
        median_rgb = clamp_rgb(
            np.median(rgb_pixels, axis=0)
        )

        return [{
            "hex": to_hex(median_rgb),
            "name": str(name_color(median_rgb)),
            "percent": 100,
        }]

    labels = labels.flatten()

    counts = np.bincount(
        labels,
        minlength=number_of_colors
    )

    total_pixels = int(counts.sum())

    color_entries = []

    for index, center_lab in enumerate(centers):
        count = int(counts[index])

        if count == 0:
            continue

        center_lab = center_lab.astype(np.float64)

        rgb = lab_to_rgb(center_lab)

        color_entries.append({
            "rgb": rgb,
            "lab": rgb_to_lab(rgb),
            "count": count,
        })

    # Remove clusters that account for less than the minimum
    # percentage of the image. Preserve at least the dominant
    # color even if it is the only cluster above the threshold.
    filtered_entries = [
        entry
        for entry in color_entries
        if (
            entry["count"] / max(total_pixels, 1) * 100
        ) >= MIN_PALETTE_PERCENT
    ]

    if not filtered_entries and color_entries:
        filtered_entries = [
            max(
                color_entries,
                key=lambda item: item["count"]
            )
        ]

    merged_entries = merge_similar_palette_colors(
        filtered_entries
    )

    merged_entries.sort(
        key=lambda item: item["count"],
        reverse=True
    )

    # Normalize percentages after filtering and merging so
    # displayed percentages sum to approximately 100%.
    merged_total = sum(
        entry["count"]
        for entry in merged_entries
    )

    if merged_total <= 0:
        return []

    palette = []

    for entry in merged_entries:
        rgb = entry["rgb"]

        percentage = (
            entry["count"] / merged_total
        ) * 100

        palette.append({
            "hex": to_hex(rgb),
            "name": str(name_color(rgb)),
            "percent": round(percentage, 1),
        })

    return palette


# ============================================================
# 11. SAVE SCAN IMAGE
# ============================================================

def save_scan_image(image):
    """
    Create a smaller JPEG version for storage.

    This reduces the size of saved scan images.
    """

    height, width = image.shape[:2]

    max_dimension = 600

    longest_dimension = max(height, width)

    if longest_dimension > max_dimension:
        scale = max_dimension / longest_dimension

        resized = cv2.resize(
            image,
            (
                max(1, int(round(width * scale))),
                max(1, int(round(height * scale)))
            ),
            interpolation=cv2.INTER_AREA
        )
    else:
        resized = image

    success, encoded = cv2.imencode(
        ".jpg",
        resized,
        [
            cv2.IMWRITE_JPEG_QUALITY,
            80
        ]
    )

    if not success:
        return None

    return ContentFile(
        encoded.tobytes(),
        name="scan.jpg"
    )


# ============================================================
# 12. SCAN PAGE
# ============================================================

def scan_view(request):
    return render(
        request,
        "recognition/scan.html"
    )


# ============================================================
# 13. COLOR RECOGNITION ENDPOINT
# ============================================================

@require_POST
def scan_color(request):
    """
    Process a captured or uploaded image and return its color
    information as JSON.

    Existing response keys are preserved:
        hex
        name
        palette
        saved
        reason

    Additional keys:
        distance
        second_name
        second_distance
        ambiguous
        lighting
    """

    uploaded_file = request.FILES.get("image")

    # --------------------------------------------------------
    # Validate upload
    # --------------------------------------------------------

    if uploaded_file is None:
        return JsonResponse(
            {
                "error": "No image was uploaded."
            },
            status=400
        )

    if uploaded_file.size <= 0:
        return JsonResponse(
            {
                "error": "The uploaded image is empty."
            },
            status=400
        )

    if uploaded_file.size > MAX_UPLOAD_SIZE:
        return JsonResponse(
            {
                "error": "Image must be 5 MB or smaller."
            },
            status=400
        )

    # --------------------------------------------------------
    # Decode image
    # --------------------------------------------------------

    image = decode_uploaded_image(
        uploaded_file
    )

    if image is None:
        return JsonResponse(
            {
                "error": (
                    "Unable to read this image. "
                    "Please upload a valid image file."
                )
            },
            status=400
        )

    height, width = image.shape[:2]

    if height < 1 or width < 1:
        return JsonResponse(
            {
                "error": "The uploaded image has invalid dimensions."
            },
            status=400
        )

    # --------------------------------------------------------
    # Sample the center color
    # --------------------------------------------------------

    center_rgb, _ = get_center_color(
        image
    )

    hex_value = to_hex(
        center_rgb
    )

    color_result = identify_color(
        center_rgb
    )

    color_name = color_result["name"]

    # --------------------------------------------------------
    # Generate the dominant color palette
    # --------------------------------------------------------

    palette = extract_palette(
        image
    )

    # --------------------------------------------------------
    # Check image brightness
    # --------------------------------------------------------

    lighting = get_lighting_warning(
        image
    )

    # --------------------------------------------------------
    # Save scan only if requested
    # --------------------------------------------------------

    wants_save = request.POST.get("save") == "1"

    saved = False
    reason = None

    if wants_save:
        if request.user.is_authenticated:
            try:
                scan = Scan(
                    user=request.user,
                    hex=hex_value,
                    name=color_name,
                    palette=palette,
                )

                scan_image = save_scan_image(
                    image
                )

                if scan_image is not None:
                    scan.image.save(
                        "scan.jpg",
                        scan_image,
                        save=False
                    )

                scan.save()

                saved = True

            except Exception:
                logger.exception(
                    "Unable to save color scan."
                )

                return JsonResponse(
                    {
                        "error": (
                            "The color was recognized, "
                            "but the scan could not be saved."
                        ),
                        "hex": hex_value,
                        "name": color_name,
                        "palette": palette,
                    },
                    status=500
                )
            
        else:
            reason = "login"

    # --------------------------------------------------------
    # Return result
    # --------------------------------------------------------

    return JsonResponse({
        "hex": hex_value,
        "name": str(color_name),
        "palette": palette,

        # CIEDE2000 distance to the closest named reference.
        "distance": color_result["distance"],

        # Second-closest reference for ambiguity information.
        "second_name": str(color_result["second_name"]),
        "second_distance": color_result["second_distance"],

        # True means the two closest reference colors have
        # relatively similar distances.
        "ambiguous": color_result["ambiguous"],

        # Lighting warning information.
        "lighting": lighting,

        # Existing save behavior.
        "saved": saved,
        "reason": reason,
    })

@login_required
def scan_history(request):
    scans = request.user.scans.all()[:60]
    return render(request, "recognition/scan_history.html", {"scans": scans})


@login_required
@require_POST
def scan_delete(request, pk):
    get_object_or_404(Scan, pk=pk, user=request.user).delete()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True})
    return redirect("scan_history")