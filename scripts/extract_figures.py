"""Render a selected PDF area. Coordinates in points from top left."""
import argparse
from pathlib import Path
import fitz

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('pdf',type=Path)
parser.add_argument('page',type=int,help='1-based page number')
parser.add_argument('output',type=Path)
parser.add_argument('--rect',type=float,nargs=4,required=True,metavar=('X0','Y0','X1','Y1'))
parser.add_argument('--scale',type=float,default=2)
a=parser.parse_args()
with fitz.open(a.pdf) as doc:
    if not 1 <= a.page <= len(doc):
        parser.error('Page out of range')
    page=doc[a.page-1]
    area=fitz.Rect(*a.rect)
    if area.is_empty or not page.rect.contains(area) or not 0 < a.scale <= 8:
        parser.error(f'Invalid region or scale. Page bounds: {page.rect}')
    if a.output.suffix.lower() != '.png':
        parser.error('Expected .png output')
    pix=page.get_pixmap(clip=area,matrix=fitz.Matrix(a.scale,a.scale),alpha=False)
    with a.output.open('xb') as f:
        f.write(pix.tobytes('png'))
    print(f'{pix.width}x{pix.height} PNG')
