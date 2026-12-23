#!/usr/bin/env python3
"""コンタクトシート生成（段5用）：frames/manifest.json の全状態フレームを
カットIDラベルつきでタイル状に並べ、複数ページの JPG を出す。

使い方:
  python3 contact_sheet.py <episode_dir> [cols] [per_page] [--font PATH] [--out-dir DIR] [--json]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from PIL import Image, ImageDraw, ImageFont

TOOL_VERSION = "2.0.0"

DEFAULT_FONT_CANDIDATES = (
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
    "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    "/Library/Fonts/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
    "C:/Windows/Fonts/YuGothB.ttc",
    "C:/Windows/Fonts/meiryob.ttc",
)

RESAMPLE_LANCZOS = getattr(getattr(Image, "Resampling", Image), "LANCZOS")


def load_label_font(font_path: str | None, size: int = 24) -> tuple[Any, str]:
    if font_path:
        return ImageFont.truetype(font_path, size), str(font_path)
    for cand in DEFAULT_FONT_CANDIDATES:
        if Path(cand).is_file():
            try:
                return ImageFont.truetype(cand, size), cand
            except OSError:
                continue
    return ImageFont.load_default(), "PIL:default"


def build_contact_sheets(
    episode_dir: str | Path,
    *,
    cols: int = 4,
    per_page: int = 16,
    font_path: str | None = None,
    preview_width: int | None = None,
    out_dir: str | Path | None = None,
) -> dict[str, Any]:
    if preview_width is not None and preview_width < 1:
        raise ValueError("preview_width must be positive")
    if cols < 1 or per_page < 1:
        raise ValueError("cols and per_page must be >= 1")
    edir = Path(episode_dir).resolve()
    frames_dir = edir / "frames"
    manifest = json.loads((frames_dir / "manifest.json").read_text(encoding="utf-8"))
    ep = json.loads((edir / "episode.json").read_text(encoding="utf-8"))
    order = [c["id"] for c in ep["cuts"]]
    items: list[tuple[str, str]] = []
    for cid in order:
        for st in manifest.get(cid, []):
            items.append((cid, st["image"]))

    tw, th, lh = 460, 259, 30
    font, resolved_font = load_label_font(font_path, 24)
    target_dir = Path(out_dir).resolve() if out_dir else frames_dir
    target_dir.mkdir(parents=True, exist_ok=True)

    pages: list[dict[str, Any]] = []
    for p0 in range(0, len(items), per_page):
        chunk = items[p0 : p0 + per_page]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + lh)), (24, 28, 36))
        d = ImageDraw.Draw(sheet)
        for i, (cid, fname) in enumerate(chunk):
            x, y = (i % cols) * tw, (i // cols) * (th + lh)
            with Image.open(frames_dir / fname) as raw:
                im = raw.convert("RGB").resize((tw, th), RESAMPLE_LANCZOS)
            sheet.paste(im, (x, y))
            d.text((x + 8, y + th + 4), f"{cid}  {fname}", font=font, fill=(255, 255, 255))
        out = target_dir / f"contact_{p0 // per_page + 1}.jpg"
        sheet.save(out, quality=88)
        pages.append({"path": str(out), "size": list(sheet.size), "frames": len(chunk)})

        if preview_width:
            preview = out.with_stem(out.stem + "_preview")
            width = min(preview_width, sheet.width)
            height = max(1, round(sheet.height * width / sheet.width))
            sheet.resize((width, height), RESAMPLE_LANCZOS).save(preview, quality=88)
            pages[-1]["preview"] = str(preview)

    return {
        "tool_version": TOOL_VERSION,
        "frames": len(items),
        "pages": pages,
        "font": resolved_font,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="段5用コンタクトシート（JPG）生成ツール")
    parser.add_argument("episode_dir", help="エピソードディレクトリ（episode.json / frames/manifest.json を含む）")
    parser.add_argument("cols", nargs="?", type=int, default=4, help="1行あたりの列数（既定: 4）")
    parser.add_argument("per_page", nargs="?", type=int, default=16, help="1ページあたりのフレーム数（既定: 16）")
    parser.add_argument("--preview-width", type=int, help="縮小版の最大幅（px）")
    parser.add_argument("--font", default=None, help="ラベル用フォントパス（省略時は自動探索→既定フォント）")
    parser.add_argument("--out-dir", default=None, help="出力先ディレクトリ（既定: <episode_dir>/frames）")
    parser.add_argument("--json", action="store_true", help="結果を JSON で出力する")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = build_contact_sheets(
            args.episode_dir,
            cols=args.cols,
            per_page=args.per_page,
            font_path=args.font,
            preview_width=args.preview_width,
            out_dir=args.out_dir,
        )
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for p in result["pages"]:
            print("saved", p["path"], tuple(p["size"]))
        print(f"{result['frames']} frames, {len(result['pages'])} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
