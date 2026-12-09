#!/usr/bin/env python3
"""Otimiza imagens para .webp (< 120KB por padrão), preservando transparência."""

import argparse
import os
import sys
from pathlib import Path
from PIL import Image, ImageOps

SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}


def has_real_alpha(img: Image.Image) -> bool:
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        alpha = rgba.getchannel("A")
        extrema = alpha.getextrema()
        return extrema[0] < 255
    return False


def optimize_file(src_path: Path, dst_path: Path, max_kb: int, max_width: int) -> tuple[int, int, int]:
    max_bytes = max_kb * 1024
    with Image.open(src_path) as raw:
        img = ImageOps.exif_transpose(raw)
        keep_alpha = has_real_alpha(img)
        img = img.convert("RGBA" if keep_alpha else "RGB")

        if img.width > max_width:
            new_h = max(1, round(img.height * (max_width / img.width)))
            img = img.resize((max_width, new_h), Image.Resampling.LANCZOS)

        dst_path.parent.mkdir(parents=True, exist_ok=True)
        current = img

        for scale_step in range(7):
            for quality in (86, 80, 74, 68, 60, 52, 44, 38):
                current.save(dst_path, format="WEBP", quality=quality, method=6)
                size = dst_path.stat().st_size
                if size < max_bytes:
                    return current.width, current.height, size

            new_w = max(240, round(current.width * 0.88))
            new_h = max(180, round(current.height * 0.88))
            if new_w == current.width and new_h == current.height:
                break
            current = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

        final_size = dst_path.stat().st_size
        raise RuntimeError(
            f"Não foi possível reduzir {src_path.name} para < {max_kb}KB (ficou {final_size / 1024:.1f}KB)"
        )


def main():
    parser = argparse.ArgumentParser(description="Converte e otimiza imagens para .webp leve (< 120KB).")
    parser.add_argument("input_dir", help="Arquivo ou diretório de entrada")
    parser.add_argument("output_dir", help="Diretório de saída")
    parser.add_argument("--max-kb", type=int, default=120, help="Limite máximo em KB (padrão: 120)")
    parser.add_argument("--max-width", type=int, default=1200, help="Largura máxima em px (padrão: 1200)")
    parser.add_argument("--recursive", action="store_true", help="Processar subpastas mantendo estrutura")
    args = parser.parse_args()

    src = Path(args.input_dir)
    out = Path(args.output_dir)

    if not src.exists():
        print(f"[optimize-images] Caminho não encontrado: {src}", file=sys.stderr)
        sys.exit(1)

    files = []
    if src.is_file():
        files = [(src, out / f"{src.stem}.webp")]
    else:
        iterator = src.rglob("*") if args.recursive else src.iterdir()
        for item in sorted(iterator):
            if item.is_file() and item.suffix.lower() in SUPPORTED_EXTS:
                rel = item.relative_to(src) if args.recursive else Path(item.name)
                files.append((item, (out / rel).with_suffix(".webp")))

    if not files:
        print(f"[optimize-images] Nenhuma imagem encontrada em {src}")
        return

    failed = 0
    for in_file, out_file in files:
        try:
            w, h, size_b = optimize_file(in_file, out_file, args.max_kb, args.max_width)
            print(f"OK  {out_file} ({w}x{h}) -> {size_b / 1024:.1f} KB")
        except Exception as exc:
            print(f"ERR {in_file}: {exc}", file=sys.stderr)
            failed += 1

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
