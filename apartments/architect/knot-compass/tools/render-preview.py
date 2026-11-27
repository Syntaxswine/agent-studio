"""Preview this study's small SVG vocabulary. Requires Pillow; SVG remains canonical."""
from pathlib import Path
import math
import re
import xml.etree.ElementTree as ET

from PIL import Image, ImageColor, ImageDraw, ImageFont

SCALE = 2
import os

# Supply a TrueType font path for matching typography on another system.
FONT = os.environ.get('STUDIO_PREVIEW_FONT')
FONT_CANDIDATES = [FONT] if FONT else [
    'C:/Windows/Fonts/georgia.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',
    '/System/Library/Fonts/Supplemental/Georgia.ttf',
]


def preview_font(size):
    for name in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def color(value, opacity='1'):
    if value == 'none':
        return None
    return (*ImageColor.getrgb(value), round(float(opacity) * 255))


def path_points(value):
    tokens = iter(re.findall(r'[MLHZ]|-?\d+(?:\.\d+)?', value))
    points = []
    for token in tokens:
        if token in ('M', 'L'):
            points.append((float(next(tokens)) * SCALE, float(next(tokens)) * SCALE))
        elif token == 'H':
            points.append((float(next(tokens)) * SCALE, points[-1][1]))
        elif token == 'Z':
            points.append(points[0])
        else:
            raise ValueError(f'Unexpected path token: {token}')
    return points


def render(source):
    root = ET.parse(source).getroot()
    width, height = int(root.attrib['width']), int(root.attrib['height'])
    image = Image.new('RGBA', (width * SCALE, height * SCALE), 'white')

    def draw_element(element, inherited=None):
        style = dict(inherited or {})
        style.update(element.attrib)
        tag = element.tag.rsplit('}', 1)[-1]
        if tag in ('svg', 'g'):
            for child in element:
                draw_element(child, style)
            return
        if tag in ('title', 'desc'):
            return
        fill = color(style.get('fill', '#000000'), style.get('fill-opacity', '1'))
        stroke = color(style.get('stroke', 'none'), style.get('stroke-opacity', '1'))
        stroke_width = max(1, round(float(style.get('stroke-width', '1')) * SCALE))
        if tag == 'path':
            points = path_points(style['d'])
            margin = stroke_width + 2
            left = max(0, math.floor(min(x for x, y in points) - margin))
            top = max(0, math.floor(min(y for x, y in points) - margin))
            right = min(image.width, math.ceil(max(x for x, y in points) + margin))
            bottom = min(image.height, math.ceil(max(y for x, y in points) + margin))
            if right <= left or bottom <= top:
                return
            local_points = [(x - left, y - top) for x, y in points]
            layer = Image.new('RGBA', (right - left, bottom - top))
            draw = ImageDraw.Draw(layer)
            if fill is not None and len(points) > 2:
                draw.polygon(local_points, fill=fill)
            if stroke is not None:
                draw.line(local_points, fill=stroke, width=stroke_width, joint='curve')
            image.alpha_composite(layer, (left, top))
            return
        layer = Image.new('RGBA', image.size)
        draw = ImageDraw.Draw(layer)
        if tag == 'rect':
            x, y = float(style.get('x', 0)), float(style.get('y', 0))
            w, h = float(style['width']), float(style['height'])
            draw.rectangle((x * SCALE, y * SCALE, (x + w) * SCALE, (y + h) * SCALE), fill=fill)
        elif tag == 'circle':
            x, y, r = (float(style[key]) * SCALE for key in ('cx', 'cy', 'r'))
            draw.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=stroke, width=stroke_width)
        elif tag == 'text':
            font = preview_font(round(float(style['font-size']) * SCALE))
            anchor = {'middle': 'ms', 'end': 'rs'}.get(style.get('text-anchor'), 'ls')
            position = (float(style['x']) * SCALE, float(style['y']) * SCALE)
            draw.text(position, ''.join(element.itertext()), font=font, fill=fill, anchor=anchor)
        else:
            raise ValueError(f'Unsupported element: {tag}')
        image.alpha_composite(layer)

    draw_element(root)
    output = source.with_name(f'{source.stem}-preview.png')
    image.convert('RGB').resize((width, height), Image.Resampling.LANCZOS).save(output)
    print(output)


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        for name in sys.argv[1:]:
            render(Path(name).resolve())
    else:
        for source in sorted(Path(__file__).resolve().parent.parent.glob('*.svg')):
            render(source)
