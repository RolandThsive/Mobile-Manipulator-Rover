"""Fill index_alu.tmpl.md (the top-level README of the Aluminium Version's '3D Simulation and Analysis') with the three
grades' numbers. python render_index_alu.py TEMPLATE OUT numbers_95A.json numbers_85A.json numbers_60A.json extra_index_alu.json"""
import json, sys


class Obj(dict):
    def __getattr__(self, k):
        return self[k]


tmpl, out, f95, f85, f60, fx = sys.argv[1:7]
a, b, s = (json.load(open(f)) for f in (f95, f85, f60))
X = Obj(json.load(open(fx)))
txt = open(tmpl).read().format(a=a, b=b, s=s, pa=a['_parts'], pb=b['_parts'], ps=s['_parts'], X=X)
txt = txt.replace('| -', '| −').replace(' / -', ' / −')
open(out, 'w').write(txt)
print('written', out, len(txt.splitlines()), 'lines')
