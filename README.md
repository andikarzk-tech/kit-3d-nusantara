# Kit 3D Nusantara
Karakter dan latar kartun 3D bertema Nusantara, dirender dengan Blender Cycles (bpy).

- `kit.py` alat dasar, `boy.py` karakter Jaka, `world.py` kampung pesisir
- `shot.py` adegan jalan + kupu-kupu, `talk.py` adegan dialog
- `voice.py` ubah nada rekaman, `bg.py`/`snd.py` musik dan efek suara

## Membuat video dari teks
1. Tulis dialog di `naskah/NAMA.json` (`siapa`: jaka / ibu, `teks`: kalimatnya).
2. **Actions > Buat video dari naskah > Run workflow**, isi NAMA.
3. Hasil bersuara muncul di cabang `hasil`.

Suara dibuat mesin (Supertonic 3, bobot berlisensi OpenRAIL-M), gerak bibir diselaraskan otomatis (`suara.py`). Tidak ada rekaman manusia.
