"""약쏘옥 앱 아이콘 생성 — 토스 스타일 알약.

  python3 make_icons.py  → icon-192.png, icon-512.png, apple-touch-icon.png,
                           icon-maskable-512.png
"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

S = 1024          # 작업 캔버스(슈퍼샘플)
MINT = (0, 199, 176)
BLUE = (49, 130, 246)


def gradient(size=S):
    yy, xx = np.mgrid[0:size, 0:size]
    t = (xx * 0.55 + yy * 0.45) / (size - 1)
    arr = np.zeros((size, size, 3), dtype=np.uint8)
    for i in range(3):
        arr[..., i] = (MINT[i] + (BLUE[i] - MINT[i]) * t).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def rounded_mask(size, radius):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return m


def capsule(size):
    """투톤 알약(흰색 + 연한 파랑)을 45° 기운 형태로 그린 RGBA 레이어."""
    w, h = int(size * 0.30), int(size * 0.60)     # 폭, 길이
    x0, y0 = (size - w) // 2, (size - h) // 2

    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=w // 2, fill=255)

    body = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(body)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(255, 255, 255, 255))
    d.rectangle([x0, y0 + h // 2, x0 + w, y0 + h], fill=(198, 224, 255, 255))

    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    layer.paste(body, (0, 0), mask)

    # 두 반쪽 경계선
    dd = ImageDraw.Draw(layer)
    dd.line([x0 + 2, y0 + h // 2, x0 + w - 2, y0 + h // 2], fill=(226, 238, 253, 255), width=max(1, size // 340))
    return layer.rotate(-42, resample=Image.BICUBIC, center=(size // 2, size // 2))


def make(size_out, corner_ratio=0.225, scale=1.0, bleed=False):
    base = gradient()
    if bleed:
        canvas = base
    else:
        canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        canvas.paste(base, (0, 0), rounded_mask(S, int(S * corner_ratio)))

    pill_size = int(S * scale)
    pill = capsule(pill_size)
    px = (S - pill_size) // 2
    py = (S - pill_size) // 2

    # 그림자
    alpha = pill.split()[3].point(lambda v: int(v * 0.55))
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    shadow.paste((15, 40, 75, 150), (px, py + int(S * 0.035)), alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(S // 40))
    canvas = Image.alpha_composite(canvas, shadow)

    pill_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    pill_layer.paste(pill, (px, py), pill)
    canvas = Image.alpha_composite(canvas, pill_layer)

    return canvas.resize((size_out, size_out), Image.LANCZOS)


if __name__ == "__main__":
    make(192).save("icon-192.png")
    make(512).save("icon-512.png")
    # iOS 홈 화면: 투명 모서리 없이 꽉 찬 사각형(시스템이 모서리를 깎는다)
    make(180, scale=0.86, bleed=True).convert("RGB").save("apple-touch-icon.png")
    # maskable: 안전 영역 안에 내용
    make(512, scale=0.74, bleed=True).save("icon-maskable-512.png")
    print("icons ok")
