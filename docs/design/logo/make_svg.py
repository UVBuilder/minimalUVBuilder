#!/usr/bin/env python3
'''SVG logos with a transparent background from UVBuilderLogo.pdf (pdflatex UVBuilderLogo.tex):

    python make_svg.py [UVBuilderLogo.pdf]

writes UVBuilderLogo-light.svg (for light backgrounds) and UVBuilderLogo-dark.svg (black
drawn in white, for dark backgrounds). Needs pdftocairo (poppler: brew install poppler).

The .tex erases parts of what is already drawn (the circle where the crane crosses it)
by painting white over them. Here every run of white elements becomes a mask on the
elements drawn before it, so the erased parts are transparent, not white.'''

import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)
ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
WHITE, BLACK = 'rgb(100%, 100%, 100%)', 'rgb(0%, 0%, 0%)'
PAINT = ('fill', 'stroke')


def _paints(element):
    '''The fill and stroke colors used in element and its children (none excluded).'''
    return {e.get(a) for e in element.iter() for a in PAINT} - {None, 'none'}


def _recolor(element, old, new):
    for e in element.iter():
        for a in PAINT:
            if e.get(a) == old:
                e.set(a, new)


def knock_out(root):
    '''Each run of white top-level elements becomes a mask (white canvas, the elements in
    black) on a group of everything drawn before it.'''
    defs = root.find(f'{{{SVG}}}defs')
    x, y, w, h = root.get('viewBox').split()
    drawn, knockouts, count = [], [], 0

    def flush():
        nonlocal drawn, knockouts, count
        if not knockouts:
            return
        mask = ET.SubElement(defs, f'{{{SVG}}}mask', id=f'knockout-{count}',
                             maskUnits='userSpaceOnUse', x=x, y=y, width=w, height=h)
        ET.SubElement(mask, f'{{{SVG}}}rect', x=x, y=y, width=w, height=h, fill=WHITE)
        for k in knockouts:
            _recolor(k, WHITE, BLACK)
            mask.append(k)
        group = ET.Element(f'{{{SVG}}}g', mask=f'url(#knockout-{count})')
        group.extend(drawn)
        drawn, knockouts, count = [group], [], count + 1

    for child in [c for c in root if c is not defs]:
        root.remove(child)
        if _paints(child) == {WHITE}:
            knockouts.append(child)
        else:
            flush()
            drawn.append(child)
    flush()
    root.extend(drawn)
    return root


def main(pdf='UVBuilderLogo.pdf'):
    pdf = Path(pdf)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / 'raw.svg'
        subprocess.run(['pdftocairo', '-svg', str(pdf), str(raw)], check=True)
        root = knock_out(ET.parse(raw).getroot())
    # the drawing, without the definitions (masks, clip paths, glyphs)
    body = [c for c in root if c.tag != f'{{{SVG}}}defs']
    if any(WHITE in _paints(c) for c in body):
        sys.exit('white is still painted outside the knockouts: the dark logo would be wrong')
    light = pdf.with_name(pdf.stem + '-light.svg')
    ET.ElementTree(root).write(light, encoding='utf-8', xml_declaration=True)
    for c in body:
        _recolor(c, BLACK, WHITE)
    dark = pdf.with_name(pdf.stem + '-dark.svg')
    ET.ElementTree(root).write(dark, encoding='utf-8', xml_declaration=True)
    print(light, dark)


if __name__ == '__main__':
    main(*sys.argv[1:])
