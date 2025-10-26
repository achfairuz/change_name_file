import os
import shutil
from PIL import Image, ExifTags
from datetime import datetime
from pillow_heif import register_heif_opener

register_heif_opener()

# === SETTING ===
folder_path = r'file'            # Folder asal foto
target_folder = r'target_file'   # Folder tujuan rename & convert
prefix = 'melon_'                # Prefix nama file

# Pastikan folder tujuan ada
os.makedirs(target_folder, exist_ok=True)

# Pastikan folder sumber ada
if not os.path.isdir(folder_path):
    print(f"❌ Folder {folder_path!r} tidak ditemukan. Pastikan path benar.")
    files = []
else:
    files = [f for f in os.listdir(folder_path)
             if f.lower().endswith(('.jpg', '.jpeg', '.png', '.heic'))]

files.sort()
print(f"📸 Menemukan {len(files)} file di '{folder_path}'")

count = 1

for filename in files:
    file_path = os.path.join(folder_path, filename)
    try:
        date_taken = None

        # Ambil metadata EXIF (jika ada)
        try:
            with Image.open(file_path) as img:
                exif_data = img._getexif()
                if exif_data:
                    for tag_id, value in exif_data.items():
                        tag = ExifTags.TAGS.get(tag_id, tag_id)
                        if tag == "DateTimeOriginal":
                            date_taken = value
                            break
        except Exception:
            date_taken = None

        # Jika tidak ada EXIF, pakai tanggal file dibuat
        if date_taken:
            date_obj = datetime.strptime(date_taken, "%Y:%m:%d %H:%M:%S")
        else:
            ctime = os.path.getctime(file_path)
            date_obj = datetime.fromtimestamp(ctime)

        formatted_date = date_obj.strftime("%Y-%m-%d_%H-%M-%S")
        num = f"{count:02d}"
        new_name = f"{prefix}{num}_{formatted_date}.jpg"
        new_path = os.path.join(target_folder, new_name)

        # === KONVERSI ke JPG ===
        with Image.open(file_path) as img:
            # ubah ke RGB biar aman dari mode RGBA/CMYK
            rgb_img = img.convert("RGB")
            rgb_img.save(new_path, format="JPEG", quality=95)

        print(f"✅ {filename} → {new_name}")
        count += 1

    except Exception as e:
        print(f"❌ Gagal memproses {filename}: {e}")

print(f"\n🎉 Selesai! Total file berhasil diubah: {count - 1}")
