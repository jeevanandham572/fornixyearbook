"""
Build images.json - just image paths + folder structure, no OCR.
"""
import os, re, json

ROOT = r"c:\Users\jeeva\Desktop\Yearbook Latest - Copy"
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}

def natural_sort_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]

images = []
for dirpath, _, filenames in os.walk(ROOT):
    if dirpath == ROOT: continue
    for fname in filenames:
        if os.path.splitext(fname)[1].lower() in IMAGE_EXTS:
            rel = os.path.relpath(os.path.join(dirpath, fname), ROOT).replace('\\', '/')
            parts = os.path.relpath(dirpath, ROOT).replace('\\', '/').split('/')
            images.append({
                'path': rel,
                'filename': fname,
                'month': parts[0] if len(parts) > 0 else '',
                'color': parts[1] if len(parts) > 1 else '',
                'group': parts[2] if len(parts) > 2 else parts[1] if len(parts) > 1 else '',
                'folder': '/'.join(parts),
            })

images.sort(key=lambda x: natural_sort_key(x['path']))

with open(os.path.join(ROOT, 'images.json'), 'w', encoding='utf-8') as f:
    json.dump(images, f, ensure_ascii=False, indent=2)

print(f"Indexed {len(images)} images.")

# Show folder tree
folders = {}
for img in images:
    f = img['folder']
    folders[f] = folders.get(f, 0) + 1
for f in sorted(folders, key=natural_sort_key):
    print(f"  {f}: {folders[f]} images")
