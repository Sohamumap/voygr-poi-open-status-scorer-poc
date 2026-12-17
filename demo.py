import json
from poi import dedupe, open_probability, label
clusters = dedupe(json.load(open("data/records.json")))
print(f"8 records -> {len(clusters)} places\n")
for c in clusters:
    p, ev = open_probability(c)
    print(f"{c[0]['name']:24} {len(c)} sources  P(open) = {p:.2f}  -> {label(p)}")
    for contrib, src, kind, age in ev[:2]:
        print(f"      {contrib:+.2f}  {src}: {kind}, {age} days old")
