"""Rebuild from saved files, compare the exact result and optionally save a new copy."""
import argparse
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image, ImageColor
sys.path.insert(0,str(Path(__file__).resolve().parent))
import card
import check_claims
import evidence
import self_test
from record import ROOT, check, digest, frozen_write, rows

def verify_pixels(files):
    squares = rows(files['marks.tsv'])
    accent = ImageColor.getrgb(card.PALETTE['accent'])
    for width in (card.W,*card.PREVIEWS):
        name = 'card.png' if width==card.W else f'card-{width}.png'
        with Image.open(BytesIO(files[name])) as im:
            check(im.size==(width,round(card.H*width/card.W)) and im.height/im.width<=1.25,'picture shape')
            for m in squares:
                x,y,d = map(int,(m['left'],m['top'],m['size']))
                center = round((x+d/2)*im.width/card.W),round((y+d/2)*im.height/card.H)
                check(max(abs(a-b) for a,b in zip(im.getpixel(center),accent,strict=True))<=6,
                      'square pixel '+name+' '+m['square'])
    for p in (96,97):
        with Image.open(BytesIO(files[f'record/inputs/sheet-p{p}.png'])) as im:
            edges(im)

def edges(im):
    ink = im.convert('L').point(lambda p:255 if p<110 else 0)
    left,top,right,bottom = ink.getbbox()
    check(min(left,top,im.width-right,im.height-bottom)>=3,'source glyph clipped')

def build(prime,batch,extracts):
    files = evidence.tables(prime,batch,extracts)
    drawn,layers = card.render(prime,batch,extracts)
    files.update(drawn)
    files['elements.tsv'] = evidence.elements(files,layers,card.PALETTE,card.TYPE)
    check_claims.report(files,prime,batch)
    verify_pixels(files)
    return files

def save(files,directory):
    directory.mkdir(exist_ok=True)
    for name,data in files.items():
        path = directory/name
        path.parent.mkdir(parents=True,exist_ok=True)
        frozen_write(path,data)
    lines = ''.join(f'{digest(data)}  {name}\n' for name,data in sorted(files.items()))
    frozen_write(directory/'SHA256SUMS',lines.encode())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',choices=['rebuilt','rebuild'],nargs='?',
                        help='optionally save regenerated files in this subfolder')
    parser.add_argument('--pages',type=Path,help='optional directory of original saved FYyyyy/pNNNN.json pages')
    args = parser.parse_args()
    check_claims.manifest()
    prime,batch,extracts = check_claims.read_sources(args.pages,pictures=True)
    files = build(prime,batch,extracts)
    check_claims.same_as_saved(files)
    self_test.controls(files,prime,batch)
    if args.output:
        save(files,ROOT/args.output)
    print('Card SHA-256',digest(files['card.png']))
    print(f'Reproduction passed. {len(files)} files match byte for byte.')

if __name__=='__main__':
    main()
