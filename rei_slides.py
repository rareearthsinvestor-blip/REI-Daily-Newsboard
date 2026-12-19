"""Render a mobile-first REI photo carousel from rei_latest_posts.json."""
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'rei_slides'
OUTPUT.mkdir(exist_ok=True)
DATA = ROOT / 'rei_latest_posts.json'
NAVY = '#09213D'
GOLD = '#F3C94E'
INK = '#112D49'
PAPER = '#F7FAFD'
W, H = 1080, 1920
FONT_REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def wrap(draw, text, face, width, max_lines=None):
    words = str(text).split()
    lines, current = [], ''
    for word in words:
        candidate = (current + ' ' + word).strip()
        if draw.textbbox((0, 0), candidate, font=face)[2] <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and draw.textbbox((0, 0), last + '...', font=face)[2] > width:
            last = last[:-1]
        lines[-1] = last.rstrip() + '...'
    return lines


def lines(draw, text, x, y, face, fill, width, leading=1.35, limit=None):
    for line in wrap(draw, text, face, width, limit):
        draw.text((x, y), line, font=face, fill=fill)
        y += int(face.size * leading)
    return y


def frame():
    image = Image.new('RGB', (W, H), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 285), fill=NAVY)
    draw.rectangle((0, 280, W, 291), fill=GOLD)
    draw.text((70, 56), 'REI', font=font(110, True), fill='white')
    draw.text((310, 78), 'RARE EARTHS', font=font(53, True), fill='white')
    draw.text((310, 145), 'INVESTOR', font=font(53, True), fill='white')
    draw.text((72, 233), 'DAILY FORUM NEWS & COMMENTARY', font=font(31, True), fill=GOLD)
    draw.rectangle((0, 1680, W, H), fill=NAVY)
    draw.text((70, 1735), 'Read the full discussion at REI', font=font(45, True), fill='white')
    draw.text((70, 1822), 'rareearthsinvestor.discussion.community', font=font(29), fill=GOLD)
    return image, draw


def make_opening():
    image, draw = frame()
    draw.text((72, 420), 'WELCOME TO', font=font(55, True), fill=NAVY)
    draw.text((72, 540), 'REI DAILY', font=font(85, True), fill=NAVY)
    draw.text((72, 655), 'NEWSBOARD', font=font(85, True), fill=NAVY)
    draw.rectangle((72, 815, 980, 826), fill=GOLD)
    lines(draw, 'Independent RE retail investor since 2010', 72, 925,
          font(52, True), NAVY, 925, 1.4)
    lines(draw, 'Eight years of sector news and commentary', 72, 1160,
          font(48), INK, 925, 1.4)
    draw.text((72, 1450), "Swipe to explore today's discussions",
              font=font(35, True), fill='#906B16')
    image.save(OUTPUT / 'REI_00_welcome.jpg', quality=91, optimize=True)


def make_post(post, index, total):
    image, draw = frame()
    title = re.sub(r'\s+', ' ', post.get('title', '')).strip()
    commentary = re.sub(r'\s+', ' ', post.get('commentary', '')).strip()
    # Original excerpts, not AI-written summaries. Limit to avoid cramped screens.
    draw.text((72, 365), 'FORUM DISCUSSION', font=font(38, True), fill='#906B16')
    y = lines(draw, title, 72, 450, font(76, True), NAVY, 935, 1.25, 4)
    y = max(y + 95, 835)
    draw.rectangle((72, y, 84, y + 580), fill=GOLD)
    lines(draw, commentary, 120, y + 8, font(45), INK, 865, 1.45, 10)
    draw.rounded_rectangle((835, 1570, 1010, 1640), radius=30, fill=GOLD)
    draw.text((877, 1580), f'{index}/{total}', font=font(38, True), fill=NAVY)
    image.save(OUTPUT / f'REI_{index:02d}.jpg', quality=91, optimize=True)


def make_closing():
    image, draw = frame()
    draw.text((72, 520), 'EIGHT YEARS OF', font=font(68, True), fill=NAVY)
    draw.text((72, 625), 'RARE EARTH NEWS', font=font(64, True), fill=NAVY)
    draw.text((72, 730), '& COMMENTARY', font=font(64, True), fill=NAVY)
    lines(draw, 'Independent RE retail investor since 2010.', 72, 975,
          font(49), INK, 915, 1.45)
    image.save(OUTPUT / 'REI_09_read_more.jpg', quality=91, optimize=True)


if __name__ == '__main__':
    posts = json.loads(DATA.read_text(encoding='utf-8'))
    if not posts:
        raise SystemExit('No matching REI posts. No images created.')
    make_opening()
    for index, post in enumerate(posts[:8], start=1):
        make_post(post, index, min(len(posts), 8))
    make_closing()
    print(f'Created {min(len(posts), 8)} topic slides, opening and closing slides.')
