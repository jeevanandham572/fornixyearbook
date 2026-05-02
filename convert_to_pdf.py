import os
import re
from PIL import Image

ROOT = r"c:\Users\jeeva\Desktop\Yearbook Latest - Copy"

def natural_sort_key(s):
    """Sort filenames numerically: 1.jpg, 2.jpg, ..., 10.jpg"""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]

def get_image_files(folder):
    """Get sorted image files from a folder."""
    exts = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}
    files = [f for f in os.listdir(folder) if os.path.splitext(f)[1].lower() in exts]
    files.sort(key=natural_sort_key)
    return files

def build_pdf_name(parts):
    """Build PDF name from path parts: Month_Color_Subfolder.pdf"""
    # Clean up folder names - remove parenthetical notes and extra text
    cleaned = []
    for p in parts:
        # Keep the essential part of the name
        cleaned.append(p.strip())
    return "_".join(cleaned) + ".pdf"

count = 0

for dirpath, dirnames, filenames in os.walk(ROOT):
    # Skip root
    if dirpath == ROOT:
        continue
    
    # Get image files in this directory
    images = get_image_files(dirpath)
    if not images:
        continue
    
    # Build the PDF name from the relative path
    rel = os.path.relpath(dirpath, ROOT)
    parts = rel.split(os.sep)  # e.g. ['August', 'Blue', '229-258']
    
    pdf_name = "_".join(parts) + ".pdf"
    pdf_path = os.path.join(dirpath, pdf_name)
    
    # Skip if PDF already exists
    if os.path.exists(pdf_path):
        print(f"SKIP (exists): {pdf_path}")
        continue
    
    print(f"Converting {len(images)} images -> {pdf_name}")
    
    # Open all images, convert to RGB (required for PDF)
    img_list = []
    first_img = None
    
    for i, fname in enumerate(images):
        fpath = os.path.join(dirpath, fname)
        img = Image.open(fpath)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        if i == 0:
            first_img = img
        else:
            img_list.append(img)
    
    # Save as PDF - no compression/quality loss
    if first_img:
        first_img.save(
            pdf_path,
            "PDF",
            resolution=100.0,
            save_all=True,
            append_images=img_list
        )
        count += 1
        print(f"  -> Saved: {pdf_path}")

print(f"\nDone! Created {count} PDFs.")
