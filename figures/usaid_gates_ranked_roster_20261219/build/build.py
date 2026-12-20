"""Paint only the marks and labels in record/drawing.tsv. Every element has a corresponding record."""
import argparse,hashlib,sys
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parent))
from layout import FILES, H, W, STYLE, font
from details import read,write

def paint(ops):
    image=Image.new('RGB',(W,H),STYLE['paper'])
    draw=ImageDraw.Draw(image)
    done=[]
    for row in ops:
        ink=row['colour']
        if row['kind']=='text':
            face=next(k for k in ('serif','sans') if STYLE[k]==row['font'])
            f=font(face,int(row['px']),int(row['weight']))
            x,y=int(row['x_origin']),int(row['baseline'])
            s=row['text']
            if row['glyph_offsets']:
                for c,dx in zip(s,row['glyph_offsets'].split(),strict=True):
                    draw.text((x+int(dx),y),c,font=f,fill=ink,anchor='ls')
            else:
                draw.text((x,y),s,font=f,fill=ink,anchor='ls',features=['tnum'] if face=='sans' else [])
        else:
            l,t,r,b=[int(row[c]) for c in ('left','top','right','bottom')]
            draw.rectangle((l,t,r-1,b-1),fill=ink)
        done.append({k:v for k,v in row.items() if k not in ('x_origin','baseline','glyph_offsets')})
    return image,done

def run(out,previews=None):
    rows=list(read(out/'record/drawing.tsv'))
    ledger=[]
    for name in FILES:
        ops=[r for r in rows if r['image']==name]
        assert ops and ops[0]['kind']=='background'
        image,done=paint(ops)
        ledger.extend(done)
        path=out/name
        with path.open('xb') as f: image.save(f,format='PNG',compress_level=4)
        if previews:
            for width in (390,430,560,1200):
                folder=previews/str(width)
                folder.mkdir(exist_ok=True,parents=True)
                preview=image.resize((width,round(width*H/W)),Image.Resampling.LANCZOS)
                with (folder/name).open('xb') as f: preview.save(f,format='PNG',compress_level=4)
        print(name,len(done),'marks',hashlib.sha256(path.read_bytes()).hexdigest())
    assert len(rows)==len(ledger)
    write(out/'elements.tsv',ledger)
    print('Rendered marks',len(ledger),'text',sum(r['kind']=='text' for r in ledger))
    return ledger

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('out',type=Path,help='output folder containing record/drawing.tsv')
    parser.add_argument('--previews',type=Path,help='fresh directory for 390, 430, 560 and 1200 pixel checks')
    args=parser.parse_args()
    run(args.out,args.previews)
