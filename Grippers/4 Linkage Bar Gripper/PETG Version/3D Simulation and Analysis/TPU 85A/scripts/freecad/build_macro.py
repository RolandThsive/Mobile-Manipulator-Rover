"""Write GripperV5d6_FEM.FCMacro from the template and load_sheet.json (geometry + jaw, link and gear-arm loads)."""
import json
import sys

here = sys.argv[1] if len(sys.argv) > 1 else '.'
ls = json.load(open(here + '/load_sheet.json'))
data = {'geometry': {k: [round(float(x), 4) for x in v] for k, v in ls['geometry'].items()},
        'cases': {c: {k: ls['cases'][c][k] for k in ('jaw', 'links', 'gear_arms')} for c in ls['cases']},
        'jaw_bond_edge': ls['jaw_bond_edge']['points'], 'grade': ls.get('grade', '95A')}
tpl = open(here + '/GripperV5d6_FEM_template.py').read()
assert "'''__DATA__'''" in tpl
out = tpl.replace('__DATA__', json.dumps(data, separators=(',', ':'))).replace('__GRADE__', data['grade'])
open(here + '/GripperV5d6_FEM.FCMacro', 'w').write(out)
print('GripperV5d6_FEM.FCMacro: %d characters' % len(out))
