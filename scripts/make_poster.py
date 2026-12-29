"""Render the journal's portrait sharing poster from one dated issue."""
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SCALE = 2
WIDTH, MARGIN, HEADER, ROW = 1080, 80, 426, 770
RIGHT = WIDTH - MARGIN
TEXT_WIDTH = RIGHT - MARGIN
PAPER, INK, MUTED, WHITE = '#f7f6f2', '#1d352e', '#615747', '#fbf8ee'
LABELS = {'film': '电影', 'book': '书籍', 'song': '音乐'}
NOTO = Path('/usr/share/fonts/opentype/noto')
MAC = Path('/System/Library/Fonts')
FONTS = {
    'serif': os.getenv('CJK_SERIF', NOTO / 'NotoSerifCJK-Bold.ttc'),
    'sans': os.getenv('CJK_SANS', NOTO / 'NotoSansCJK-Regular.ttc'),
}
if sys.platform == 'darwin':
    assets = Path('/System/Library/AssetsV2')
    pingfang = next(assets.glob('com_apple_MobileAsset_Font*/*/AssetData/PingFang.ttc'), None)
    FONTS['sans'] = os.getenv('CJK_SANS', pingfang or MAC / 'STHeiti Light.ttc')
    FONTS['serif'] = os.getenv('CJK_SERIF', MAC / 'Supplemental/Songti.ttc')
FONTS['italic'] = next((p for p in (
    MAC / 'Supplemental/Georgia Italic.ttf',
    Path('/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf'),
) if p.exists()), FONTS['serif'])


@lru_cache(None)
def font(kind, size):
    path = FONTS[kind]
    # Select Simplified Chinese from macOS and Noto collections.
    index = {'Songti.ttc': 1, 'PingFang.ttc': 3, 'STHeiti Light.ttc': 1}.get(
        Path(path).name, 2 if str(path).endswith('.ttc') else 0)
    try:
        return ImageFont.truetype(str(path), size, index=index)
    except OSError:
        return ImageFont.truetype(str(path), size)


def note_lines(item):
    """Prefer sentence boundaries, then clauses, then balanced Chinese lines."""
    note = (item.get('posterNote') or item['reason']).strip()
    face = font('sans', 43 * SCALE)

    def fits(line):
        return face.getlength(line) <= TEXT_WIDTH * SCALE

    lines = [line.strip() for line in note.splitlines() if line.strip()]
    if len(lines) == 2 and all(map(fits, lines)):
        return lines
    value = ''.join(lines)
    if fits(value):
        return [value]
    if face.getlength(value) <= 2 * TEXT_WIDTH * SCALE:
        candidates = []
        for i in range(1, len(value)):
            a, b = value[:i].rstrip(), value[i:].lstrip()
            if a[-1] in '（《“「' or b[0] in '，。？！、；：）》”」':
                continue
            if a[-1].isascii() and b[0].isascii() and not value[i].isspace():
                continue
            if fits(a) and fits(b):
                rank = 0 if a[-1] in '。？！' else 1 if a[-1] in '，；、' else 2
                candidates.append((rank, abs(face.getlength(a) - face.getlength(b)), [a, b]))
        if candidates:
            return min(candidates)[2]
    raise ValueError(f"请为《{item['title']}》精简 posterNote，每行约 21 个汉字，最多两行")


def render(issue):
    by_type = {item['type']: item for item in issue['items']}
    if len(issue['items']) != 3 or by_type.keys() != LABELS.keys():
        raise ValueError('每期需包含电影、书籍、音乐各一件')
    height = HEADER + ROW * len(LABELS)
    poster = Image.new('RGB', (WIDTH * SCALE, height * SCALE), PAPER)
    draw = ImageDraw.Draw(poster)

    def text(x, y, value, size, kind='sans', color=INK, tracking=0, align='l',
             limit=TEXT_WIDTH, minimum=28):
        if not value:
            return
        while True:
            face = font(kind, size * SCALE)
            width = face.getlength(value) + tracking * SCALE * (len(value) - 1)
            if width <= limit * SCALE:
                break
            if size <= minimum:
                raise ValueError(f'文字过长，请检查海报排版：{value}')
            size -= 1
        x = x * SCALE - {'l': 0, 'c': width / 2, 'r': width}[align]
        baseline = y * SCALE - face.getbbox(value, anchor='ls')[1]
        if not tracking:
            draw.text((x, baseline), value, font=face, fill=color, anchor='ls')
            return
        for char in value:
            draw.text((x, baseline), char, font=face, fill=color, anchor='ls')
            x += face.getlength(char) + tracking * SCALE

    text(MARGIN, 64, '硅基棠', 36, 'serif', tracking=2)
    date = issue['date'].replace('-', ' / ')
    text(RIGHT, 67, f"第 {issue['number']:03d} 期     {date}", 32, color=MUTED, align='r')
    with Image.open(ROOT / 'assets/brand/light-vignette.png') as art:
        mark = ImageOps.contain(art, (216 * SCALE, 216 * SCALE), Image.Resampling.LANCZOS)
        poster.paste(mark, (768 * SCALE, 116 * SCALE), mark)
    text(540, 157, '人间拾光', 103, 'serif', tracking=14, align='c')
    text(540, 308, '每日拾取一点人间的光亮与温情。', 33, 'serif', MUTED, 2, 'c')

    for i, (category, label) in enumerate(LABELS.items()):
        item = by_type[category]
        y = HEADER + i * ROW
        right = category == 'book'
        align = 'r' if right else 'l'
        x = RIGHT - 46 if right else MARGIN + 46
        with Image.open(ROOT / item['cover']) as src:
            photo = ImageOps.fit(src.convert('RGB'), (TEXT_WIDTH * SCALE, 410 * SCALE),
                                 Image.Resampling.LANCZOS, centering=(.5, (.63, .69, .47)[i]))
        # Darken only the caption side of each photograph.
        ramp = Image.new('L', (photo.width, 1))
        distances = (col / photo.width for col in range(photo.width))
        ramp.putdata([round(255 * (.68 * min(1, max(0, (.65 - (1-a if right else a)) / .40))))
                      for a in distances])
        photo.paste('#10100f', (0, 0, *photo.size), ramp.resize(photo.size))
        poster.paste(photo, (MARGIN * SCALE, y * SCALE))
        text(x, y+78, label, 36, 'serif', WHITE, 5, align)
        # Keep long captions clear of subjects close to the center of a photo.
        caption_width = item.get('posterTextWidth', 800)
        title = item['title']
        split = item.get('posterTitleBreak')
        if split:
            for j, part in enumerate((title[:split], title[split:])):
                text(x, y+133+j*67, part, 54, 'serif', WHITE, 3, align,
                     limit=caption_width, minimum=40)
        else:
            text(x, y+159, title, 75, 'serif', WHITE, 3, align,
                 limit=min(caption_width, 720), minimum=40)
        original = item.get('original') or ''
        text(x, y+279, original, 44, 'italic' if original.isascii() else 'serif',
             WHITE, align=align, limit=caption_width, minimum=26)
        text(MARGIN, y+462, item['creator'], 35, color=MUTED, limit=760)
        text(RIGHT, y+462, str(item.get('year') or ''), 35, color=MUTED, align='r', limit=140)
        for j, line in enumerate(note_lines(item)):
            text(MARGIN, y+552+j*74, line, 43)
    return poster


if __name__ == '__main__':
    data = json.loads((ROOT / 'data/recommendations.json').read_text(encoding='utf-8'))
    issue = next(i for i in data['issues'] if i['date'] == sys.argv[1])
    out = ROOT / issue['poster']
    out.parent.mkdir(parents=True, exist_ok=True)
    render(issue).save(out, quality=95, optimize=True, subsampling=0)
    print(out)
