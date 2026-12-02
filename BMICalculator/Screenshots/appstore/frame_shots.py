#!/usr/bin/env python3
"""Add the App Store captions to raw screenshots, in each listing language.

    python3 frame_shots.py --device iphone|ipad [locale ...] [--in DIR] [--out DIR]

Reads   localized/raw/<device>/<locale>/{1-calc,2-muscle,3-history,4-settings,5-dark}.png
        (capture_localized.sh writes them; iPhone 17 Pro Max 1320 x 2868, iPad Pro 13-inch 2064 x 2752)
Writes  localized/<locale>/6.9/<frame>.png      1290 x 2796, App Store Connect's 6.9-inch iPhone slot
        localized/<locale>/ipad-13/<frame>.png  2064 x 2752, the 13-inch iPad slot

Locales default to es-MX es-ES pt-BR fr-FR. The look matches the English set uploaded for 2.1
(6.9/ and ipad-13/ here): a two-line headline and a subhead on a soft blue gradient (dark navy
for 5-dark), then the screen with rounded corners, a hairline edge and a soft shadow. PNG, RGB,
no alpha, as App Store Connect wants. Uses SF Pro on a Mac (Arial or DejaVu elsewhere).
Needs Pillow (pip3 install pillow).
"""
import argparse
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = ["1-calc", "2-muscle", "3-history", "4-settings", "5-dark"]
DEFAULT_LOCALES = ["es-MX", "es-ES", "pt-BR", "fr-FR"]

# (headline with its line break, subhead) per frame, in FRAMES order. The English is the
# uploaded set's. Health copy follows CLAUDE.md: no claims, non-shaming, no em dashes.
# French keeps a no-break space (U+00A0) before : ; ? and !, as the app does.
NBSP = " "
CAPTIONS = {
    "en-US": [
        ("Know your BMI\nin seconds", "Enter your weight and height for a clear, color-coded result."),
        ("Built for\nreal bodies", "Muscle counts as weight, so a higher number isn't always more fat."),
        ("See your trend\nover time", "Every measurement is saved privately, right on your device."),
        ("Made to fit you", "Metric or imperial, WHO or Asian standards, and Apple Health."),
        ("Looks great\nday or night", "A full dark mode that follows your system theme automatically."),
    ],
    "es-MX": [
        ("Tu IMC\nen segundos", "Escribe tu peso y tu altura para ver un resultado claro, por colores."),
        ("Pensada para\ncuerpos reales", "El músculo también pesa: un número más alto no siempre es más grasa."),
        ("Mira tu tendencia\ncon el tiempo", "Cada medición se guarda en privado, en tu dispositivo."),
        ("A tu medida", "Métrico o imperial, criterio de la OMS o asiático y la app Salud."),
        ("Se ve bien\nde día y de noche", "Un modo oscuro completo que sigue el tema de tu dispositivo."),
    ],
    "es-ES": [
        ("Tu IMC\nal momento", "Introduce tu peso y tu altura y obtén un resultado claro, por colores."),
        ("Pensada para\ncuerpos reales", "El músculo también pesa: un número más alto no siempre es más grasa."),
        ("Sigue tu evolución\ncon el tiempo", "Cada medición se guarda de forma privada, en tu dispositivo."),
        ("A tu medida", "Métrico o imperial, criterio de la OMS o asiático y la app Salud."),
        ("Bonita de día\ny de noche", "Un modo oscuro completo que sigue el tema del sistema."),
    ],
    "pt-BR": [
        ("Seu IMC\nem segundos", "Informe seu peso e sua altura e veja um resultado claro, em cores."),
        ("Feito para\ncorpos reais", "Músculo também pesa: um número mais alto nem sempre é mais gordura."),
        ("Acompanhe sua\nevolução", "Cada medição fica salva com privacidade, no seu aparelho."),
        ("Do seu jeito", "Métrico ou imperial, padrão da OMS ou asiático e o app Saúde."),
        ("Bonito de dia\ne de noite", "Um modo escuro completo, que segue o tema do sistema."),
    ],
    "fr-FR": [
        ("Votre IMC\nen un instant", "Saisissez votre poids et votre taille pour un résultat clair, en couleur."),
        ("Conçue pour\nde vrais corps",
         f"Le muscle pèse aussi{NBSP}: un chiffre plus élevé n'est pas forcément plus de graisse."),
        ("Votre courbe\nau fil du temps", "Chaque mesure est enregistrée en privé, sur votre appareil."),
        ("À votre mesure", "Métrique ou impérial, seuils de l'OMS ou asiatiques et l'app Santé."),
        ("Élégante de jour\ncomme de nuit", "Un mode sombre complet, qui suit le thème de votre système."),
    ],
}

# Measured from the uploaded English set, as shares of the canvas height H: where the headline's
# first line starts, the height of a tall lowercase letter ("d") in the headline and subhead
# (fonts are sized to it, so SF Pro, Arial and DejaVu all come out the same height), and the
# gap from the last headline baseline to the first subhead baseline, in headline "d" heights.
# Device width is a share of the canvas width; corner radius a share of the device width.
DEVICES = {
    "iphone": {"size": (1290, 2796), "folder": "6.9", "width": 0.763, "radius": 0.080,
               "top": 0.0637, "head": 0.0268, "sub": 0.0136, "gap": 1.39},
    "ipad": {"size": (2064, 2752), "folder": "ipad-13", "width": 0.774, "radius": 0.045,
             "top": 0.0596, "head": 0.0283, "sub": 0.0138, "gap": 1.27},
}
LIGHT = {"top": (219, 241, 252), "bottom": (254, 254, 254), "head": (10, 42, 56),
         "sub": (74, 100, 114), "edge": (231, 232, 233), "shadow": (10, 30, 50, 80)}
DARK = {"top": (11, 37, 51), "bottom": (6, 15, 24), "head": (255, 255, 255),
        "sub": (150, 198, 220), "edge": (60, 62, 62), "shadow": (0, 0, 0, 140)}

# (path, face index in a collection, named weight in a variable font)
FONT_CANDIDATES = {
    True: [("/System/Library/Fonts/SFNS.ttf", 0, "Bold"),
           ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 0, None),
           ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0, None)],
    False: [("/System/Library/Fonts/SFNS.ttf", 0, "Regular"),
            ("/System/Library/Fonts/Supplemental/Arial.ttf", 0, None),
            ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0, None)],
}


def font_for_height(bold, height):
    """The font whose "d" is `height` pixels tall."""
    probe = font(bold, 200)
    left, top, right, bottom = probe.getbbox("d")
    return font(bold, max(8, round(200 * height / (bottom - top))))


def font(bold, size):
    for path, index, weight in FONT_CANDIDATES[bold]:
        if not os.path.exists(path):
            continue
        try:
            f = ImageFont.truetype(path, size, index=index)
            if weight:
                f.set_variation_by_name(weight)
            return f
        except (OSError, ValueError):
            continue
    sys.exit("No usable font found (looked for SF Pro, Arial and DejaVu Sans).")


def gradient(size, top, bottom):
    w, h = size
    column = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        column.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return column.resize((w, h))


def wrap(draw, text, fnt, max_w):
    """Greedy wrap on regular spaces only, so a no-break space stays put."""
    lines, cur = [], ""
    for word in re.split(r" +", text):
        trial = f"{cur} {word}" if cur else word
        if cur and draw.textlength(trial, font=fnt) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur] if cur else lines


def balanced_wrap(draw, text, fnt, max_w):
    """The same number of lines as a greedy wrap, but as even as they go (no lone last word)."""
    lines = wrap(draw, text, fnt, max_w)
    width = max_w
    while len(lines) > 1:
        trial = wrap(draw, text, fnt, width * 0.97)
        if len(trial) > len(lines):
            break
        width, lines = width * 0.97, trial
    return lines


def layout(draw, headline, subhead, spec, scale):
    W, H = spec["size"]
    head_h, sub_h = H * spec["head"] * scale, H * spec["sub"] * scale
    head_f, sub_f = font_for_height(True, head_h), font_for_height(False, sub_h)
    max_w = W * 0.84
    head_lines = headline.split("\n")
    sub_lines = balanced_wrap(draw, subhead, sub_f, max_w)
    too_wide = any(draw.textlength(l, font=head_f) > max_w for l in head_lines)
    lines, y = [], H * spec["top"] + head_h * 0.93
    for i, line in enumerate(head_lines):
        lines.append((line, head_f, "head", y))
        y += head_h * 1.4 if i < len(head_lines) - 1 else 0
    y += head_h * spec["gap"]
    for i, line in enumerate(sub_lines):
        lines.append((line, sub_f, "sub", y))
        y += sub_h * 1.68 if i < len(sub_lines) - 1 else 0
    return lines, y + sub_h * 0.4, too_wide


def compose(src_path, headline, subhead, device, palette):
    spec = DEVICES[device]
    W, H = spec["size"]
    canvas = gradient((W, H), palette["top"], palette["bottom"]).convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    shot = Image.open(src_path).convert("RGB")
    phone_w = round(W * spec["width"])
    phone_h = round(phone_w * shot.height / shot.width)
    phone_x = (W - phone_w) // 2
    phone_y = round(H * 0.97) - phone_h

    # Shrink the caption (never the screen) until it clears the device.
    scale = 1.0
    while True:
        lines, bottom, too_wide = layout(draw, headline, subhead, spec, scale)
        if (bottom <= phone_y - H * 0.012 and not too_wide) or scale <= 0.8:
            break
        scale -= 0.02
    if scale < 1.0:
        print(f"  note: caption set at {scale:.0%} to fit: {headline!r}")
    if bottom > phone_y - H * 0.012 or too_wide:
        print(f"  WARNING: caption still too big: {headline!r} / {subhead!r}")

    # Soft shadow, then the screen with rounded corners and a hairline edge.
    radius = round(phone_w * spec["radius"])
    edge = max(2, round(W / 645))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [phone_x, phone_y + round(H * 0.004), phone_x + phone_w, phone_y + phone_h + round(H * 0.004)],
        radius=radius, fill=palette["shadow"])
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(round(W * 0.022))))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([phone_x - edge, phone_y - edge, phone_x + phone_w + edge - 1, phone_y + phone_h + edge - 1],
                           radius=radius + edge, fill=palette["edge"])
    mask = Image.new("L", (phone_w, phone_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, phone_w - 1, phone_h - 1], radius=radius, fill=255)
    canvas.paste(shot.resize((phone_w, phone_h), Image.LANCZOS), (phone_x, phone_y), mask)

    draw = ImageDraw.Draw(canvas)
    for text, fnt, kind, y in lines:
        draw.text((W / 2, y), text, font=fnt, fill=palette[kind], anchor="ms")
    return canvas.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--device", choices=sorted(DEVICES), required=True)
    parser.add_argument("--in", dest="src", default=os.path.join(HERE, "localized", "raw"))
    parser.add_argument("--out", default=os.path.join(HERE, "localized"))
    parser.add_argument("locales", nargs="*", default=DEFAULT_LOCALES)
    args = parser.parse_args()

    missing = []
    for locale in args.locales:
        if locale not in CAPTIONS:
            sys.exit(f"No captions for {locale} (have {', '.join(CAPTIONS)}).")
        for frame in FRAMES:
            path = os.path.join(args.src, args.device, locale, f"{frame}.png")
            if not os.path.exists(path):
                missing.append(path)
    if missing:
        sys.exit("Missing raw captures (run capture_localized.sh first):\n" + "\n".join(missing))

    folder = DEVICES[args.device]["folder"]
    for locale in args.locales:
        out_dir = os.path.join(args.out, locale, folder)
        os.makedirs(out_dir, exist_ok=True)
        for frame, (headline, subhead) in zip(FRAMES, CAPTIONS[locale]):
            palette = DARK if frame == "5-dark" else LIGHT
            img = compose(os.path.join(args.src, args.device, locale, f"{frame}.png"), headline, subhead,
                          args.device, palette)
            out = os.path.join(out_dir, f"{frame}.png")
            img.save(out, "PNG")
            print(f"wrote {os.path.relpath(out, HERE)} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
