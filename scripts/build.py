#!/usr/bin/env python3
"""Build an offline HTML architecture map from a JSON graph. Standard library only."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = re.compile(r'(<script type="application/json" id="model-data">).*?(</script>)', re.S)
ENGINE = re.compile(r'<script id="atlas-math">\s*(.*?)\s*</script>', re.S)


def check_document(spec):
    for k in ('title', 'summary', 'input', 'inputCaption', 'exampleNote'):
        if not isinstance(spec.get(k), str) or not spec[k].strip():
            raise ValueError('Missing text field: ' + k)
    if spec.get('version') != 1:
        raise ValueError('Expected schema version 1')
    collections = {}
    for k in ('groups', 'sources', 'nodes', 'routes'):
        items = spec.get(k)
        if not isinstance(items, list) or not items:
            raise ValueError('Missing list: ' + k)
        ids = [x['id'] for x in items]
        if len(set(ids)) != len(ids) or any(not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*', x) for x in ids):
            raise ValueError('Invalid or duplicate ID in ' + k)
        collections[k] = {v['id']: v for v in items}
    nodes = collections['nodes']
    if spec['input'] not in nodes:
        raise ValueError('Unknown input')
    for n in nodes.values():
        if n['ref'] not in collections['sources'] or n['group'] not in collections['groups']:
            raise ValueError('Missing source or group for ' + n['id'])
        if not isinstance(n['shape'],list) or not isinstance(n['axes'],list) or len(n['axes']) != len(n['shape']):
            raise ValueError('Real axes differ from real rank for ' + n['id'])
        if any(e['id'] not in nodes for e in n['inputs']):
            raise ValueError('Unresolved input for ' + n['id'])
    for route in spec['routes']:
        steps = route['steps']
        if (not steps or steps[0] != spec['input'] or steps[-1] != route['out'] or
            any(x not in nodes for x in steps)):
            raise ValueError('Invalid route ' + route['id'])
        for a,b in zip(steps,steps[1:]):
            if a not in [e['id'] for e in nodes[b]['inputs']]:
                raise ValueError('Disconnected route step: ' + a + ' -> ' + b)


def embed(spec):
    s = json.dumps(spec, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    for ch in ('<','>','&','\u2028','\u2029'):
        s = s.replace(ch, '\\u%04x' % ord(ch))
    return s


def test_math(source, spec):
    node = shutil.which('node')
    if not node:
        return False
    matched = ENGINE.search(source)
    if not matched:
        raise ValueError('Template math engine is missing')
    # Only the bundled engine is executable. A model specification is passed via JSON.
    program = matched.group(1) + '\nconst db=AtlasMath.compile(JSON.parse(require("fs").readFileSync(0,"utf8")));\n' + '''
for (const r of db.routes.values()) {
  const [row, col] = r.readout;
  const value = db.computed.get(r.out).cells[row][col].value;
  console.log(r.id + " -> " + r.out + "["+row+","+col+"] = " + value);
}
'''
    proc = subprocess.run([node,'-e',program],input=embed(spec),text=True,capture_output=True)
    if proc.returncode:
        reason = next((line for line in proc.stderr.splitlines() if line.startswith('Error:')), proc.stderr[-600:])
        raise ValueError(reason)
    print(proc.stdout, end='')
    return True


def build(inp, out, check_only):
    source = (ROOT/'assets'/'atlas.html').read_text(encoding='utf-8')
    with inp.open(encoding='utf-8') as f:
        spec = json.load(f)
    check_document(spec)
    sample = embed(spec)
    rendered, count = PAYLOAD.subn(lambda m: m[1]+sample+m[2],source)
    if count != 1:
        raise ValueError('Expected one model-data block')
    if not test_math(source,spec):
        print('Checked graph structure. The browser will validate numerical operators when opened.')
    if check_only:
        return
    if out.resolve() in (inp.resolve(), (ROOT/'assets'/'atlas.html').resolve(), (ROOT/'examples'/'AlphaGenome2.html').resolve()):
        raise ValueError('Choose a new output filename')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=out.parent,prefix='.atlas-',encoding='utf-8',delete=False) as f:
        name=f.name
        try:
            f.write(rendered)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            os.unlink(name)
            raise
    try:
        os.replace(name,out)
    finally:
        if os.path.exists(name): os.unlink(name)
    print(out)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec',type=Path)
    parser.add_argument('output',type=Path,nargs='?')
    parser.add_argument('--check',action='store_true',help='validate without writing HTML')
    args=parser.parse_args()
    if not args.check and not args.output: parser.error('supply OUTPUT.html or --check')
    try:
        build(args.spec,args.output,args.check)
    except (OSError,ValueError,KeyError,TypeError,IndexError) as ex:
        parser.exit(1,'Map build failed: '+str(ex)+'\n')
