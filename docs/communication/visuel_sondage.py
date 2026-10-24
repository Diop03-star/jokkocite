"""Visuel carré (1080 × 1080) pour annoncer le sondage JokkoCité sur les réseaux sociaux."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1])
FONTS = Path("C:/Windows/Fonts")

GREEN = (11, 107, 79)
DARK = (11, 61, 46)
INK = (18, 33, 27)
MUTED = (74, 90, 82)
SOFT = (227, 239, 233)
RED, ORANGE, OK = (201, 58, 58), (224, 138, 0), (31, 138, 76)
WHITE = (255, 255, 255)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


BLACK = lambda s: font("seguibl.ttf", s)  # noqa: E731
BOLD = lambda s: font("segoeuib.ttf", s)  # noqa: E731
SEMI = lambda s: font("seguisb.ttf", s)  # noqa: E731

img = Image.new("RGB", (1080, 1080), GREEN)
d = ImageDraw.Draw(img)

# Bandeau du haut
d.text((80, 70), "JokkoCité", font=BLACK(56), fill=WHITE)
d.rounded_rectangle([700, 72, 1000, 132], radius=30, fill=DARK)
d.text((850, 102), "SONDAGE", font=BOLD(32), fill=WHITE, anchor="mm")

# Titre
d.text((80, 200), "Ordures, lampadaires,", font=BLACK(74), fill=WHITE)
d.text((80, 290), "trottoirs encombrés…", font=BLACK(74), fill=WHITE)
d.text((80, 395), "Dans votre quartier, qui vous répond ?", font=SEMI(42), fill=SOFT)

# Carte blanche avec les 3 problèmes (pastilles reprises de l'application)
d.rounded_rectangle([80, 490, 1000, 820], radius=36, fill=WHITE)
rows = [
    (RED, "!", "Dépôt sauvage signalé… et oublié"),
    (ORANGE, "…", "Lampadaire en panne depuis des semaines"),
    (OK, "✓", "Et si chaque problème avait un suivi ?"),
]
for i, (color, symbol, text) in enumerate(rows):
    y = 545 + i * 95
    d.ellipse([125, y - 32, 189, y + 32], fill=color, outline=WHITE, width=4)
    if symbol == "✓":  # la police n'a pas ce caractère : on dessine la coche
        d.line([(141, y + 2), (153, y + 14), (175, y - 12)], fill=WHITE, width=8, joint="curve")
    else:
        d.text((157, y), symbol, font=BLACK(38), fill=WHITE, anchor="mm")
    d.text((220, y), text, font=SEMI(38), fill=INK, anchor="lm")

# Appel à l'action
d.rounded_rectangle([80, 860, 1000, 980], radius=60, fill=WHITE)
d.text((540, 920), "3 minutes · anonyme · votre avis compte", font=BOLD(44), fill=GREEN, anchor="mm")
d.text((540, 1025), "Lien du sondage en description", font=SEMI(32), fill=SOFT, anchor="mm")

OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT, "PNG", optimize=True)
print("Visuel enregistré :", OUT)
