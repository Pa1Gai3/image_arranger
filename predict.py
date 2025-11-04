from io import BytesIO
import base64
import requests
from PIL import Image, ImageOps, ImageDraw, ImageFont
import math

def fetch_image(src, timeout=10):
    if isinstance(src, str) and src.startswith("data:"):
        header, b64 = src.split(",", 1)
        return Image.open(BytesIO(base64.b64decode(b64))).convert("RGBA")
    if isinstance(src, str) and (src.startswith("http://") or src.startswith("https://")):
        r = requests.get(src, timeout=timeout)
        r.raise_for_status()
        return Image.open(BytesIO(r.content)).convert("RGBA")
    raise ValueError("Unsupported image source")

def normalize_images(images, target_h=None, target_w=None, keep_aspect=True, pad_color=(0,0,0,255)):
    if not images:
        return []
    if target_w is None and target_h is None:
        target_h = min(img.height for img in images)
    if target_h is None:
        target_h = target_w
    resized = []
    for img in images:
        if keep_aspect:
            ratio = target_h / img.height
            new_w = int(img.width * ratio)
            img_r = img.resize((new_w, target_h), Image.LANCZOS)
        else:
            new_w = target_w or img.width
            img_r = img.resize((new_w, target_h), Image.LANCZOS)
        resized.append(img_r)
    return resized

def paste_with_bg(canvas, img, x, y):
    canvas.paste(img.convert("RGBA"), (x, y), img.convert("RGBA"))

def assemble_grid(images, cols=6, spacing=10, bg_color=(255,255,255,255), label_font=None, labels=None):
    n = len(images)
    cols = max(1, int(cols))
    rows = math.ceil(n / cols)
    widths = [img.width for img in images]
    heights = [img.height for img in images]
    col_width = max(widths) if widths else 0
    row_height = max(heights) if heights else 0
    out_w = cols * col_width + (cols + 1) * spacing
    out_h = rows * row_height + (rows + 1) * spacing + (30 if labels else 0)
    canvas = Image.new("RGBA", (out_w, out_h), bg_color)
    draw = ImageDraw.Draw(canvas)
    for i, img in enumerate(images):
        col = i % cols
        row = i // cols
        x = spacing + col * (col_width + spacing)
        y = spacing + row * (row_height + spacing)
        x += (col_width - img.width) // 2
        paste_with_bg(canvas, img, x, y)
        if labels and i < len(labels):
            label_text = labels[i]
            if label_font:
                draw.text((x, y + img.height + 4), label_text, font=label_font, fill=(0,0,0,255))
            else:
                draw.text((x, y + img.height + 4), label_text, fill=(0,0,0,255))
    return canvas

def predict(images, cols=6, spacing=10, bg_color="#000000", keep_aspect=True, labels=None):
    if not isinstance(images, list) or len(images) == 0:
        raise ValueError("images must be a non-empty list of URLs or data URIs.")

    def hex_to_rgba(h, a=255):
        h = h.lstrip("#")
        if len(h) == 3:
            h = "".join([c*2 for c in h])
        r = int(h[0:2], 16)
        g = int(h[2:4], 16)
        b = int(h[4:6], 16)
        return (r, g, b, a)

    bg_rgba = hex_to_rgba(bg_color) if isinstance(bg_color, str) else tuple(bg_color)
    pil_images = [fetch_image(src) for src in images]
    heights = [im.height for im in pil_images]
    target_h = int(sorted(heights)[len(heights)//2]) if len(heights) > 0 else None
    pil_images = normalize_images(pil_images, target_h=target_h, keep_aspect=keep_aspect, pad_color=bg_rgba)

    font = None
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None

    canvas = assemble_grid(pil_images, cols=cols, spacing=spacing, bg_color=bg_rgba, label_font=font, labels=labels)

    out_buf = BytesIO()
    canvas.convert("RGB").save(out_buf, format="PNG", optimize=True)
    b64 = base64.b64encode(out_buf.getvalue()).decode("utf-8")
    return { "image": f"data:image/png;base64,{b64}" }
