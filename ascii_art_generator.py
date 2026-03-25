from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pyfiglet
import argparse
import random
import colorsys

# Parse arguments
parser = argparse.ArgumentParser(description="Generate ASCII neon art.")
parser.add_argument("--res", type=str, required=True, help="widthxheight")
parser.add_argument("--font", type=str, default="slant")
parser.add_argument("--fontsize", type=int)
parser.add_argument("--color", action="store_true")
parser.add_argument("--output", type=str, required=True)
parser.add_argument("message", type=str)
args = parser.parse_args()

# Handle \n
message = args.message.replace("\\n", "\n")

# Resolution
W, H = map(int, args.res.split('x'))
image = Image.new("RGB", (W, H), (0, 0, 0))
draw = ImageDraw.Draw(image)

# ASCII text
fig = pyfiglet.Figlet(font=args.font)
ascii_text = fig.renderText(message)
lines = ascii_text.split('\n')

# Font
font_path = "FreeMono.ttf"
font_size = args.fontsize or min(
    W // max(len(line) for line in lines if line),
    H // len(lines)
)
font = ImageFont.truetype(font_path, font_size)

# Layout
def text_size(text):
    b = draw.textbbox((0, 0), text, font=font)
    return b[2]-b[0], b[3]-b[1]

max_w = max(text_size(line)[0] for line in lines if line)
total_h = sum(text_size(line)[1] for line in lines)

x0 = (W - max_w) // 2
y0 = (H - total_h) // 2

# Neon color
def neon_color():
    h = random.random()
    r, g, b = colorsys.hsv_to_rgb(h, 1.0, 1.0)
    return (int(r*255), int(g*255), int(b*255))

if args.color:
    # Precompute ONE color per line
    line_colors = [neon_color() for _ in lines]

    # Glow layer
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)

    y = y0

    # --- GLOW PASS ---
    for line, color in zip(lines, line_colors):
        lw, lh = text_size(line)
        x = x0 + (max_w - lw) // 2

        for dx in range(-2, 3):
            for dy in range(-2, 3):
                glow_draw.text((x+dx, y+dy), line, font=font, fill=color)

        y += lh

    glow = glow.filter(ImageFilter.GaussianBlur(4))

    # Blend (reduced so text stays visible)
    image = Image.blend(image, glow, 0.6)
    draw = ImageDraw.Draw(image)

    # --- SHARP TEXT PASS ---
    y = y0
    for line, color in zip(lines, line_colors):
        lw, lh = text_size(line)
        x = x0 + (max_w - lw) // 2

        # Draw colored text
        draw.text((x, y), line, font=font, fill=color)

        # Optional: subtle white core for crispness
        draw.text((x, y), line, font=font, fill=(255, 255, 255))

        y += lh

else:
    y = y0
    for line in lines:
        lw, lh = text_size(line)
        x = x0 + (max_w - lw) // 2
        draw.text((x, y), line, font=font, fill=(255, 255, 255))
        y += lh

# Save
image.save(args.output)
print("Saved:", args.output)