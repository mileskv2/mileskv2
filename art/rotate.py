"""Pick today's artwork from art/bank.json and render the captioned light and dark images.

Runs daily from .github/workflows/art-of-the-day.yml on a macOS runner, so the caption
uses the same system font (SF Pro) as the rest of the profile's images.
"""
import datetime, io, json, random, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/System/Library/Fonts/SFNS.ttf"
W, MAX_H = 440, 520          # drawn at 2x, shown at width 220 in the README
COLOURS = {"dark": (240, 246, 252, 255), "light": (31, 35, 40, 255)}


def pick(bank, day):
    """Walk the bank in a shuffled order, with no repeats until every work has been shown."""
    n = len(bank)
    cycle, pos = divmod(day, n)
    order = sorted(bank, key=lambda a: a["id"])
    random.Random(cycle).shuffle(order)
    return order[pos]


def fetch(url):
    url = url.replace("/880px-", "/960px-")   # Wikimedia only serves its standard thumbnail widths to bots
    cmd = ["curl", "-sfL", "--retry", "3", "--retry-delay", "5", "-A", "profile-art-of-the-day/1.0 (github.com/mileskv2)", url]
    if "artic.edu" in url:
        cmd[4:4] = ["-H", "AIC-User-Agent: profile-art-of-the-day"]
    return Image.open(io.BytesIO(subprocess.run(cmd, check=True, capture_output=True).stdout))


def source(art):
    """The artwork's image, from the copy kept in art/img, or downloaded once and kept there."""
    p = ROOT / "art/img" / f"{art['id']}.jpg"
    if p.exists():
        return Image.open(p)
    img = fetch(art["img"]).convert("RGB")
    img.thumbnail((880, 1040), Image.LANCZOS)
    p.parent.mkdir(exist_ok=True)
    img.save(p, quality=88, optimize=True)
    return img


def caption_lines(art, font, draw):
    one = f"{art['short']}, {art['title']}, {art['year']}"
    if draw.textlength(one, font=font) <= W:
        return ["(art of the day)", one]
    title = art["title"]
    while draw.textlength(title, font=font) > W:
        title = title[:-2].rstrip(" ,;:") + "…"
    return ["(art of the day)", title, f"{art['short']}, {art['year']}"]


def render(art):
    img = source(art).convert("RGBA")
    img.thumbnail((W, MAX_H), Image.LANCZOS)
    font = ImageFont.truetype(FONT, 24)
    lines = caption_lines(art, font, ImageDraw.Draw(img))
    pad, lh = 12, 32
    h = img.height + pad + lh * len(lines) + 4
    for mode, col in COLOURS.items():
        c = Image.new("RGBA", (W, h), (0, 0, 0, 0))
        c.paste(img, ((W - img.width) // 2, 0))
        d = ImageDraw.Draw(c)
        for i, t in enumerate(lines):
            d.text(((W - d.textlength(t, font=font)) / 2, img.height + pad + i * lh), t, font=font, fill=col)
        c.save(ROOT / f"assets/art_of_the_day_{mode}.png", optimize=True)


def update_readme(art):
    p = ROOT / "README.md"
    alt = f"Art of the day: {art['artist']}, {art['title']}, {art['year']}, {art['museum']}".replace("&", "&amp;").replace('"', "&quot;")
    s = re.sub(r'alt="Art of the day:[^"]*"', f'alt="{alt}"', p.read_text())
    p.write_text(s)


if __name__ == "__main__":
    bank = json.loads((ROOT / "art/bank.json").read_text())
    day = (datetime.date.today() - datetime.date(2026, 1, 1)).days
    if len(sys.argv) > 1:
        day = int(sys.argv[1])
    for tries in range(5):   # if an image can't be fetched today, show the next one instead
        art = pick(bank, day + tries)
        try:
            render(art)
            break
        except Exception as e:
            print("Skipping", art["id"], "-", e)
    else:
        sys.exit("No artwork could be fetched today; keeping yesterday's.")
    print("Today:", art["artist"], "-", art["title"])
    update_readme(art)
