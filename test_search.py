import json
d = json.load(open('students.json', 'r', encoding='utf-8'))

# Check 231.jpg specifically
for s in d:
    if s['filename'] == '231.jpg':
        print(f"Name: [{s['name']}]")
        print(f"Raw text:\n{s['raw_text'][:500]}")
        print("---")

# Also check entry 229.jpg (NIKHIL)
for s in d:
    if s['filename'] == '229.jpg' and 'Blue' in s['folder']:
        print(f"Name: [{s['name']}]")
        print(f"DOB: [{s['dob']}]")
        print(f"Place: [{s['place']}]")
        print(f"Email: [{s['email']}]")
        print(f"Aspiring: [{s['aspiring_field']}]")
        print(f"Raw text:\n{s['raw_text'][:500]}")
