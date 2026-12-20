"""Rebuild into a new directory. Compare against the files alongside this script's folder."""
from pathlib import Path
import argparse
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from amounts import ROOT, read, need, sha
from card import IMAGE, render
from check import check
from statements import source_bytes
import self_test

OUTPUTS = ('organizations.tsv', 'groups.tsv', 'elements.tsv', 'claims.tsv', 'ALT.txt', IMAGE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path, help='new output directory')
    args = parser.parse_args()
    try:
        args.out.mkdir()
    except FileExistsError:
        parser.error('Choose a new output directory.')
    source_bytes()
    render(args.out)
    rows = check(args.out)
    print('Statements', len(read(args.out/'claims.tsv')), 'text labels',
          sum(r['kind']=='text' for r in rows), 'bars', sum(r['kind']=='bar' for r in rows))
    for name in OUTPUTS:
        need(sha(args.out/name) == sha(ROOT/name), 'rebuilt bytes '+name)
    print('Identical rebuilt files', len(OUTPUTS))
    self_test.run(rows)
    print('Reproduction passed.')


if __name__ == '__main__':
    main()
