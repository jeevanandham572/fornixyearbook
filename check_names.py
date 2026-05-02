import json

d = json.load(open('students.json', 'r', encoding='utf-8'))

# Count problematic names
bad_indicators = [':', 'nstagram', 'ateofb', 'mail', 'aspir', 'place', 'acebook', 'ocial']
bad = []
for s in d:
    name = s.get('name', '')
    is_bad = False
    if not name or len(name) < 3:
        is_bad = True
    else:
        nl = name.lower()
        for ind in bad_indicators:
            if ind in nl:
                is_bad = True
                break
        # Check if name is mostly non-alpha
        alpha_count = sum(1 for c in name if c.isalpha())
        if alpha_count < len(name) * 0.5:
            is_bad = True
    if is_bad:
        bad.append(s)

print(f"Bad/suspicious names: {len(bad)} out of {len(d)} total")
print()
for s in bad[:20]:
    print(f"  {s['filename']:30s} -> [{s['name'][:50]}]")
