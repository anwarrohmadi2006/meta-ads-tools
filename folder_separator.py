#!/usr/bin/env python3
"""
Folder Separator - Pindahkan video yang sudah digabung ke folder Ad Set
Sesuai strategi Meta Ads dari tutorial @jasonnthn

Penggunaan:
    python folder_separator.py --input ./merged --config adsets.json

Format config (adsets.json):
    [
      {
        "name": "AdSet_Anda_Pria_25-35",
        "files": ["hook_01__body_01__cta_01.mp4", "hook_02__body_01__cta_01.mp4"]
      },
      {
        "name": "AdSet_Anda_Wanita_25-35",
        "pattern": "hook_02__body_*,hook_03__body_*"
      }
    ]

Atau gunakan mode interactive untuk assign video ke ad set secara manual.
"""

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path


def load_config(config_path: Path) -> list[dict]:
    """Load ad set configuration dari JSON file."""
    with open(config_path) as f:
        return json.load(f)


def match_files(input_dir: Path, pattern: str) -> list[Path]:
    """Match video files berdasarkan pattern (comma-separated glob-like)."""
    exts = {'.mp4', '.mov', '.avi', '.mkv', '.webm'}
    all_videos = [f for f in input_dir.iterdir() if f.suffix.lower() in exts and f.is_file()]
    
    matched = []
    patterns = [p.strip() for p in pattern.split(',')]
    
    for video in sorted(all_videos):
        for pat in patterns:
            # Convert simple glob pattern to regex
            regex = pat.replace('*', '.*').replace('?', '.')
            if re.match(regex, video.stem):
                matched.append(video)
                break
    
    return matched


def separate_by_config(input_dir: Path, output_dir: Path, config: list[dict], copy: bool = False):
    """Pisahkan video ke folder ad set berdasarkan config."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    total_assigned = 0
    assigned_files = set()
    
    for adset in config:
        name = adset['name']
        adset_dir = output_dir / name
        adset_dir.mkdir(exist_ok=True)
        
        files = []
        if 'files' in adset:
            # Explicit file list
            for fname in adset['files']:
                fpath = input_dir / fname
                if fpath.exists():
                    files.append(fpath)
        elif 'pattern' in adset:
            # Pattern matching
            files = match_files(input_dir, adset['pattern'])
        
        for fpath in files:
            dest = adset_dir / fpath.name
            if copy:
                shutil.copy2(fpath, dest)
            else:
                shutil.move(str(fpath), str(dest))
            assigned_files.add(fpath.name)
            total_assigned += 1
        
        print(f"  📁 {name}: {len(files)} video")
    
    # Report unassigned
    exts = {'.mp4', '.mov', '.avi', '.mkv', '.webm'}
    remaining = [f.name for f in input_dir.iterdir() 
                 if f.suffix.lower() in exts and f.is_file() and f.name not in assigned_files]
    
    if remaining:
        unassigned_dir = output_dir / '_unassigned'
        unassigned_dir.mkdir(exist_ok=True)
        for fname in remaining:
            src = input_dir / fname
            dest = unassigned_dir / fname
            if copy:
                shutil.copy2(src, dest)
            else:
                shutil.move(str(src), str(dest))
        print(f"\n  ⚠️  {len(remaining)} video tidak ter-assign → folder '_unassigned'")
    
    print(f"\n🎉 Selesai! {total_assigned} video di-assign ke {len(config)} Ad Set")


def interactive_mode(input_dir: Path, output_dir: Path):
    """Mode interaktif: assign video ke ad set satu per satu."""
    exts = {'.mp4', '.mov', '.avi', '.mkv', '.webm'}
    videos = sorted([f for f in input_dir.iterdir() if f.suffix.lower() in exts and f.is_file()])
    
    if not videos:
        print("❌ Tidak ada video di folder input")
        return
    
    print(f"\n📹 Ditemukan {len(videos)} video\n")
    
    adsets = {}
    
    for i, video in enumerate(videos, 1):
        print(f"\n[{i}/{len(videos)}] {video.name}")
        print("  Ad Set yang tersedia:", list(adsets.keys()) if adsets else "(belum ada)")
        
        choice = input("  Masukkan nama Ad Set (atau 'skip'): ").strip()
        
        if choice.lower() == 'skip':
            continue
        
        if choice not in adsets:
            adsets[choice] = []
        adsets[choice].append(video.name)
    
    # Summary
    print("\n📊 Ringkasan:")
    for adset_name, files in adsets.items():
        print(f"  📁 {adset_name}: {len(files)} video")
    
    confirm = input("\nProses? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Dibatalkan.")
        return
    
    # Execute
    output_dir.mkdir(parents=True, exist_ok=True)
    for adset_name, file_names in adsets.items():
        adset_dir = output_dir / adset_name
        adset_dir.mkdir(exist_ok=True)
        for fname in file_names:
            shutil.move(str(input_dir / fname), str(adset_dir / fname))
    
    print("✅ Selesai!")


def main():
    parser = argparse.ArgumentParser(
        description='Folder Separator - Organisir video Meta Ads ke Ad Set folders'
    )
    parser.add_argument('--input', '-i', required=True, help='Folder berisi video merged')
    parser.add_argument('--output', '-o', default='./adsets', help='Folder output (default: ./adsets)')
    parser.add_argument('--config', '-c', help='File JSON konfigurasi Ad Set')
    parser.add_argument('--copy', action='store_true', help='Copy file (bukan move)')
    parser.add_argument('--interactive', action='store_true', help='Mode interaktif')

    args = parser.parse_args()
    input_dir = Path(args.input)
    output_dir = Path(args.output)

    if not input_dir.exists():
        print(f"❌ Folder input tidak ditemukan: {input_dir}")
        sys.exit(1)

    if args.interactive:
        interactive_mode(input_dir, output_dir)
    elif args.config:
        config_path = Path(args.config)
        if not config_path.exists():
            print(f"❌ Config tidak ditemukan: {config_path}")
            sys.exit(1)
        config = load_config(config_path)
        separate_by_config(input_dir, output_dir, config, args.copy)
    else:
        print("❌ Pilih salah satu: --config atau --interactive")
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
