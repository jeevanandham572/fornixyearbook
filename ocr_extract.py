"""
OCR v6 HYBRID: Full image for name + cropped center for details.
- Full image psm 6 -> extract name (first valid uppercase line)
- Cropped center region -> extract all structured fields (DOB, place, email, etc.)
- No quality loss, maximum data extraction
"""
import os, re, json, sys
from PIL import Image, ImageEnhance
import pytesseract
from concurrent.futures import ThreadPoolExecutor, as_completed

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

ROOT = r"c:\Users\jeeva\Desktop\Yearbook Latest - Copy"
OUTPUT_JSON = os.path.join(ROOT, "students.json")
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}

BAD_NAME_WORDS = ['date', 'birth', 'place', 'email', 'instagram', 'facebook', 'social',
    'aspir', 'field', 'medicine', 'hometown', 'media', 'handles', 'from',
    'gmail', '.com', '@', 'http', 'www', 'dob', 'mail', 'credit', 'officially']

def natural_sort_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]

def clean(s):
    if not s: return ''
    return re.sub(r'[^\w\s@.,;:\'()\-\/&]', '', s).strip()

def is_valid_name(n):
    if not n or len(n) < 3: return False
    nl = n.lower()
    for b in BAD_NAME_WORDS:
        if b in nl: return False
    alpha = sum(1 for c in n if c.isalpha())
    return alpha >= len(n) * 0.5 and len(n) <= 80

def extract(text, patterns):
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE | re.MULTILINE)
        if m: return clean(m.group(1))
    return ""

def find_name(lines):
    for line in lines[:10]:
        l = line.strip()
        if len(l) < 3: continue
        ll = l.lower()
        if any(b in ll for b in BAD_NAME_WORDS): continue
        cleaned = re.sub(r'^[^A-Za-z]+', '', l)
        cleaned = re.sub(r'[^A-Za-z,.\s]+$', '', cleaned).strip()
        if is_valid_name(cleaned) and len(cleaned) >= 4:
            upper_count = sum(1 for c in cleaned if c.isupper())
            alpha_count = sum(1 for c in cleaned if c.isalpha())
            if alpha_count > 0 and upper_count / alpha_count > 0.4:
                return cleaned
    for line in lines[:10]:
        cleaned = re.sub(r'^[^A-Za-z]+', '', line.strip())
        cleaned = re.sub(r'[^A-Za-z,.\s]+$', '', cleaned).strip()
        if is_valid_name(cleaned) and len(cleaned) >= 4:
            return cleaned
    return ""

def process_image(img_path, rel_path, folder_parts):
    try:
        img = Image.open(img_path).convert('RGB')
        w, h = img.size
        
        # 1) FULL IMAGE OCR for name extraction (psm 6)
        full_text = pytesseract.image_to_string(img, config='--psm 6 --oem 3')
        full_lines = [l.strip() for l in full_text.split('\n') if l.strip()]
        name = find_name(full_lines)
        
        # 2) CROPPED CENTER for structured details (the text info area)
        # This region contains DOB, Place, Email, Social, Aspiring Field
        center = img.crop((int(w*0.25), int(h*0.08), int(w*0.75), int(h*0.65)))
        center = center.convert('RGB')
        center_text = pytesseract.image_to_string(center, config='--psm 6 --oem 3')
        
        # 3) Combine all text for maximum field extraction
        all_text = full_text + "\n" + center_text
        
        s = {}
        s['name'] = name
        s['dob'] = extract(all_text, [r'Date\s*of\s*Birth[:\s]*(.+?)(?:\n|$)'])
        s['place'] = extract(all_text, [
            r'Place\s*From[:\s]*(.+?)(?:\n|$)',
            r'Hometown[:\s]*(.+?)(?:\n|$)',
        ])
        s['email'] = extract(all_text, [
            r'Email\s*(?:id|ID)?[:\s]*([^\s]+@[^\s]+)',
            r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
        ])
        s['instagram'] = extract(all_text, [r'Instagram\s*[-:]\s*(.+?)(?:\n|$)'])
        s['facebook'] = extract(all_text, [r'Facebook\s*[-:]\s*(.+?)(?:\n|$)'])
        s['aspiring_field'] = extract(all_text, [
            r'Aspiring\s*Field\s*(?:of\s*Medicine)?[:\s]*(.+?)(?:\n|$)',
            r'Field\s*of\s*Medicine[:\s]*(.+?)(?:\n|$)',
        ])
        s['quote'] = ''
        s['raw_text'] = all_text
        s['image_path'] = rel_path.replace('\\', '/')
        s['folder'] = '/'.join(folder_parts)
        s['filename'] = os.path.basename(img_path)
        return s
    except Exception as e:
        print(f"  ERROR: {img_path}: {e}", file=sys.stderr)
        return None

def main():
    all_images = []
    for dirpath, _, filenames in os.walk(ROOT):
        if dirpath == ROOT: continue
        for fname in filenames:
            if os.path.splitext(fname)[1].lower() in IMAGE_EXTS:
                fp = os.path.join(dirpath, fname)
                rp = os.path.relpath(fp, ROOT)
                parts = os.path.relpath(dirpath, ROOT).split(os.sep)
                all_images.append((fp, rp, parts))
    
    all_images.sort(key=lambda x: natural_sort_key(x[1]))
    total = len(all_images)
    print(f"Processing {total} images (hybrid: full + center crop)...")
    
    students = []
    done = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(process_image, *a): a[1] for a in all_images}
        for f in as_completed(futs):
            done += 1
            r = f.result()
            if r: students.append(r)
            if done % 50 == 0 or done == total:
                nm = r['name'][:35] if r else '?'
                print(f"  [{done}/{total}] {nm}")
    
    students.sort(key=lambda s: natural_sort_key(s.get('image_path', '')))
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(students, f, ensure_ascii=False, indent=2)
    
    valid = sum(1 for s in students if is_valid_name(s.get('name', '')))
    emails = sum(1 for s in students if s.get('email'))
    places = sum(1 for s in students if s.get('place'))
    fields = sum(1 for s in students if s.get('aspiring_field'))
    print(f"\nDone! {len(students)} profiles.")
    print(f"  Valid names:  {valid}/{len(students)}")
    print(f"  With email:   {emails}")
    print(f"  With place:   {places}")
    print(f"  With field:   {fields}")

if __name__ == '__main__':
    main()
