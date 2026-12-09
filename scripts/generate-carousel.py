#!/usr/bin/env python3
"""Gera 10 imagens .webp (900x1200, 3:4, < 120KB) das melhores fichas diagramadas para o carrossel."""

import base64
import html
import io
import json
import os
import shutil
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT_DIR / "config"
WEBAPP_PUBLIC = ROOT_DIR / "webapp" / "public"
CAROUSEL_OUT_DIR = ROOT_DIR / "carrossel_pagina"
SALES_CAROUSEL_DIR = ROOT_DIR / "pagina-vendas" / "public" / "images" / "carousel"

CHROME_PATH = "/usr/bin/google-chrome"


def load_json(name: str) -> dict:
    return json.loads((CONFIG_DIR / name).read_text("utf-8"))


def to_data_uri(image_rel_path: str) -> str:
    clean = image_rel_path.lstrip("/")
    file_path = WEBAPP_PUBLIC / clean
    if not file_path.exists():
        raise FileNotFoundError(f"Imagem não encontrada: {file_path}")
    ext = file_path.suffix.lower().lstrip(".")
    mime = "image/webp" if ext == "webp" else f"image/{'jpeg' if ext in ('jpg', 'jpeg') else ext}"
    b64 = base64.b64encode(file_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def save_webp_under_limit(png_bytes: bytes, dst_path: Path, max_kb: int = 118) -> tuple[int, int, int]:
    max_bytes = max_kb * 1024
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(io.BytesIO(png_bytes)) as raw:
        img = raw.convert("RGB")
        current = img
        for _ in range(6):
            for quality in (86, 80, 74, 68, 60, 52, 44):
                current.save(dst_path, format="WEBP", quality=quality, method=6)
                size = dst_path.stat().st_size
                if size < max_bytes:
                    return current.width, current.height, size
            new_w = max(450, round(current.width * 0.9))
            new_h = max(600, round(current.height * 0.9))
            current = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        raise RuntimeError(f"Card do carrossel excedeu {max_kb}KB: {dst_path}")


def render_card_html(card: dict, module_name: str, theme: dict, brand_title: str) -> str:
    c = theme["colors"]
    ok_c = c.get("statusOk", "#10B981")
    err_c = c.get("statusDefect", "#EF4444")
    primary = c.get("primary", "#005B96")
    accent = c.get("accent", "#FFAA00")

    ok_uri = to_data_uri(card["imageOk"])
    def_uri = to_data_uri(card["imageDefect"])

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 900px;
      height: 1200px;
      font-family: Inter, system-ui, -apple-system, sans-serif;
      background: #ffffff;
      color: #111827;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      border: 4px solid #e2e8f0;
    }}
    .topbar {{
      background: {primary};
      color: #ffffff;
      padding: 20px 28px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }}
    .mod {{
      font-size: 19px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #ffe08a;
    }}
    .idbadge {{
      background: rgba(255,255,255,0.16);
      border: 2px solid rgba(255,255,255,0.3);
      padding: 6px 16px;
      border-radius: 999px;
      font-weight: 900;
      font-size: 18px;
    }}
    .title-wrap {{
      padding: 20px 28px 14px;
      border-bottom: 2px solid #f1f5f9;
    }}
    h1 {{
      font-size: 31px;
      font-weight: 900;
      line-height: 1.15;
      letter-spacing: -0.02em;
      color: #0f172a;
    }}
    .body {{
      flex: 1;
      padding: 16px 26px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      justify-content: space-between;
    }}
    .panel {{
      flex: 1;
      border-radius: 20px;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      position: relative;
    }}
    .panel-ok {{
      background: #ecfdf5;
      border: 3.5px solid {ok_c};
    }}
    .panel-def {{
      background: #fef2f2;
      border: 3.5px solid {err_c};
    }}
    .panel-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
    }}
    .status-pill {{
      color: #ffffff;
      font-size: 16px;
      font-weight: 900;
      padding: 6px 16px;
      border-radius: 999px;
      letter-spacing: 0.03em;
      text-transform: uppercase;
    }}
    .img-box {{
      width: 100%;
      height: 270px;
      border-radius: 14px;
      overflow: hidden;
      background: #f8fafc;
      border: 2px solid rgba(15,23,42,0.08);
      display: flex;
      align-items: center;
      justify-content: center;
      position: relative;
    }}
    .panel-ok .img-box {{ background: #ecfdf5; }}
    .panel-def .img-box {{ background: #fef2f2; }}
    .img-box img {{
      width: 100%;
      height: 100%;
      object-fit: contain;
      display: block;
    }}
    .arrow-callout {{
      display: flex;
      align-items: center;
      gap: 12px;
      background: #ffffff;
      border-radius: 12px;
      padding: 10px 14px;
      box-shadow: 0 4px 12px rgba(15,23,42,0.06);
    }}
    .arrow-icon {{
      width: 34px;
      height: 34px;
      border-radius: 999px;
      color: #ffffff;
      font-size: 20px;
      font-weight: 900;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }}
    .arrow-text {{
      font-size: 16px;
      font-weight: 700;
      line-height: 1.3;
      color: #0f172a;
    }}
    .footer {{
      background: #0f172a;
      color: #ffffff;
      padding: 16px 26px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
    }}
    .test30 {{
      font-size: 15px;
      line-height: 1.35;
      color: #f1f5f9;
      font-weight: 600;
    }}
    .test30 strong {{
      color: {accent};
    }}
    .brand-tag {{
      flex-shrink: 0;
      font-size: 14px;
      font-weight: 900;
      background: {primary};
      padding: 8px 14px;
      border-radius: 10px;
      border: 1.5px solid rgba(255,255,255,0.25);
    }}
  </style>
</head>
<body>
  <div class="topbar">
    <span class="mod">{html.escape(module_name)}</span>
    <span class="idbadge">FICHA #{html.escape(str(card['id']))}</span>
  </div>
  <div class="title-wrap">
    <h1>{html.escape(card['title'])}</h1>
  </div>
  <div class="body">
    <div class="panel panel-ok">
      <div class="panel-head">
        <span class="status-pill" style="background:{ok_c};">✓ Padrão Original / OK</span>
      </div>
      <div class="img-box">
        <img src="{ok_uri}" alt="Padrão Original OK" />
      </div>
      <div class="arrow-callout" style="border-left: 6px solid {ok_c};">
        <span class="arrow-icon" style="background:{ok_c};">➜</span>
        <div class="arrow-text">{html.escape(card['arrowTextOk'])}</div>
      </div>
    </div>

    <div class="panel panel-def">
      <div class="panel-head">
        <span class="status-pill" style="background:{err_c};">⚠ Alerta de Defeito</span>
      </div>
      <div class="img-box">
        <img src="{def_uri}" alt="Alerta de Defeito" />
      </div>
      <div class="arrow-callout" style="border-left: 6px solid {err_c};">
        <span class="arrow-icon" style="background:{err_c};">➜</span>
        <div class="arrow-text">{html.escape(card['arrowTextDefect'])}</div>
      </div>
    </div>
  </div>
  <div class="footer">
    <div class="test30"><strong>⏱ Teste 30s:</strong> {html.escape(card['quickTest30s'])}</div>
    <div class="brand-tag">{html.escape(brand_title)}</div>
  </div>
</body>
</html>"""


def main():
    theme = load_json("theme.json")
    deliverable = load_json("deliverable.json")
    modules_by_id = {m["id"]: m["name"] for m in deliverable["modules"]}

    cards = [c for c in deliverable["cards"] if c.get("featuredForCarousel")]
    if len(cards) < 10:
        cards = deliverable["cards"][:10]
    cards = cards[:10]

    CAROUSEL_OUT_DIR.mkdir(parents=True, exist_ok=True)
    SALES_CAROUSEL_DIR.mkdir(parents=True, exist_ok=True)

    kwargs = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
    if os.path.exists(CHROME_PATH):
        kwargs["executable_path"] = CHROME_PATH

    with sync_playwright() as p:
        browser = p.chromium.launch(**kwargs)
        try:
            page = browser.new_page(viewport={"width": 900, "height": 1200}, device_scale_factor=1)
            for idx, card in enumerate(cards, start=1):
                mod_name = modules_by_id.get(card["moduleId"], card["moduleId"])
                card_html = render_card_html(card, mod_name, theme, deliverable["productTitle"])
                page.set_content(card_html, wait_until="load")
                broken = page.evaluate(
                    "Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).length"
                )
                if broken:
                    raise RuntimeError(f"Imagem quebrada ao renderizar card {card['id']}")
                png_bytes = page.screenshot()
                out_name = f"ficha-{idx:02d}.webp"
                out_carousel = CAROUSEL_OUT_DIR / out_name
                w, h, sz = save_webp_under_limit(png_bytes, out_carousel, max_kb=118)
                shutil.copy2(out_carousel, SALES_CAROUSEL_DIR / out_name)
                print(f"OK {out_name} ({w}x{h}) -> {sz / 1024:.1f} KB")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
