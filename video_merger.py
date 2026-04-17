#!/usr/bin/env python3
"""
Video Merger - Gabungkan semua kombinasi Hook + Body + CTA
Sesuai strategi A/B testing Meta Ads dari tutorial @jasonnthn

Penggunaan:
    python video_merger.py --hook ./HOOK --body ./BODY --cta ./CTA --output ./OUTPUT

Struktur folder input:
    HOOK/
      hook_01.mp4
      hook_02.mp4
    BODY/
      body_01.mp4
      body_02.mp4
    CTA/
      cta_01.mp4

Output:
    OUTPUT/
      hook_01__body_01__cta_01.mp4
      hook_01__body_02__cta_01.mp4
      ...
"""

import argparse
import os
import subprocess
import sys
import tempfile
from itertools import product
from pathlib import Path


def get_videos(folder: Path) -> list[Path]:
    """Ambil semua file video dari folder, diurutkan berdasarkan nama."""
    exts = {'.mp4', '.mov', '.avi', '.mkv', '.webm', '.ts'}
    videos = sorted([f for f in folder.iterdir() if f.suffix.lower() in exts and f.is_file()])
    return videos


def normalize_clip(video: Path, temp_dir: Path) -> Path:
    """Normalisasi clip agar kompatibel untuk concat (resolusi, fps, codec)."""
    out = temp_dir / f"norm_{video.name}.ts"
    cmd = [
        'ffmpeg', '-y', '-i', str(video),
        '-vf', 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2',
        '-r', '30',
        '-c:v', 'libx264', '-preset', 'fast', '-crf', '23',
        '-c:a', 'aac', '-b:a', '128k', '-ar', '44100',
        '-f', 'mpegts',
        str(out)
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return out


def merge_videos(hooks: list[Path], bodies: list[Path], ctas: list[Path], output_dir: Path, dry_run: bool = False):
    """Gabungkan semua kombinasi Hook × Body × CTA."""
    total = len(hooks) * len(bodies) * len(ctas)
    print(f"\n📊 Total kombinasi: {len(hooks)} hook × {len(bodies)} body × {len(ctas)} cta = {total} video\n")

    if dry_run:
        print("🔍 Dry run - menampilkan kombinasi tanpa memproses:\n")
        for h, b, c in product(hooks, bodies, ctas):
            name = f"{h.stem}__{b.stem}__{c.stem}.mp4"
            print(f"  → {name}")
        return

    output_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        for h, b, c in product(hooks, bodies, ctas):
            count += 1
            out_name = f"{h.stem}__{b.stem}__{c.stem}.mp4"
            out_path = output_dir / out_name

            if out_path.exists():
                print(f"  ⏭️  [{count}/{total}] Skip (sudah ada): {out_name}")
                continue

            print(f"  🔧 [{count}/{total}] Processing: {out_name}")

            try:
                # Normalize each clip for safe concatenation
                h_norm = normalize_clip(h, tmpdir)
                b_norm = normalize_clip(b, tmpdir)
                c_norm = normalize_clip(c, tmpdir)

                # Concatenate using ts protocol
                concat_list = tmpdir / 'concat.txt'
                concat_list.write_text(
                    f"file '{h_norm}'\nfile '{b_norm}'\nfile '{c_norm}'\n"
                )

                cmd = [
                    'ffmpeg', '-y',
                    '-f', 'concat', '-safe', '0',
                    '-i', str(concat_list),
                    '-c:v', 'libx264', '-preset', 'fast', '-crf', '23',
                    '-c:a', 'aac', '-b:a', '128k',
                    '-movflags', '+faststart',
                    str(out_path)
                ]
                subprocess.run(cmd, capture_output=True, check=True)

                size_mb = out_path.stat().st_size / (1024 * 1024)
                print(f"  ✅ [{count}/{total}] Done: {out_name} ({size_mb:.1f} MB)")

            except subprocess.CalledProcessError as e:
                print(f"  ❌ [{count}/{total}] Gagal: {out_name}")
                print(f"     Error: {e.stderr.decode()[-200:] if e.stderr else 'unknown'}")

    print(f"\n🎉 Selesai! {count} video tersimpan di: {output_dir}")


def main():
    parser = argparse.ArgumentParser(
        description='Video Merger - Gabungkan Hook + Body + CTA untuk Meta Ads A/B Testing'
    )
    parser.add_argument('--hook', required=True, help='Folder berisi video Hook')
    parser.add_argument('--body', required=True, help='Folder berisi video Body')
    parser.add_argument('--cta', required=True, help='Folder berisi video CTA')
    parser.add_argument('--output', '-o', default='./merged', help='Folder output (default: ./merged)')
    parser.add_argument('--dry-run', action='store_true', help='Tampilkan kombinasi tanpa memproses')

    args = parser.parse_args()

    hook_dir = Path(args.hook)
    body_dir = Path(args.body)
    cta_dir = Path(args.cta)
    output_dir = Path(args.output)

    # Validasi folder
    for name, folder in [('HOOK', hook_dir), ('BODY', body_dir), ('CTA', cta_dir)]:
        if not folder.exists():
            print(f"❌ Folder {name} tidak ditemukan: {folder}")
            sys.exit(1)

    hooks = get_videos(hook_dir)
    bodies = get_videos(body_dir)
    ctas = get_videos(cta_dir)

    if not hooks:
        print(f"❌ Tidak ada video di folder HOOK: {hook_dir}")
        sys.exit(1)
    if not bodies:
        print(f"❌ Tidak ada video di folder BODY: {body_dir}")
        sys.exit(1)
    if not ctas:
        print(f"❌ Tidak ada video di folder CTA: {cta_dir}")
        sys.exit(1)

    print(f"📁 Hook: {len(hooks)} video")
    print(f"📁 Body: {len(bodies)} video")
    print(f"📁 CTA:  {len(ctas)} video")

    merge_videos(hooks, bodies, ctas, output_dir, args.dry_run)


if __name__ == '__main__':
    main()
