import json, os, sys
sys.path.insert(0, '.')
import card
P = json.load(open('people.json'))
OUT = {'lm': 'out/Little Mermaid Jr 2027', 'bl': 'out/Bright Lights of Broadway 2027'}
for d in OUT.values(): os.makedirs(d, exist_ok=True)
done = set(); report = []
for i, p in enumerate(P):
    key = (p['show'], p['first'], p['last'], p['cast'])
    if key in done: continue
    done.add(key)
    if not p['file']:
        report.append(('NO PHOTO', p['show'], p['first'], p['last'])); continue
    cast = f"{p['cast']} cast" if p['show'] == 'lm' else p['cast']
    name = f"{p['first']} {p['last']}" + (f" ({p['cast']})" if p['show'] == 'lm' else '')
    out = os.path.join(OUT[p['show']], name + '.jpg')
    face, small = card.build(p['show'], p['first'].split()[0] if p['first'] != 'Charlie Marie' else 'Charlie Marie', cast, p['file'], out, seed=i)
    if not face or small: report.append(('CHECK', p['show'], p['first'], p['last'], 'noface' if not face else 'lowres'))
for r in report: print(*r)
print(sum(len(os.listdir(d)) for d in OUT.values()), 'cards')
