#!/usr/bin/env python3
"""Gera o Manual 1:1 completo em PDF (ESPECIFICACAO_1A1_TEMPLATE_LOWTICKET.pdf) para Designer e IA."""

import base64
import html
import http.server
import io
import json
import os
import socketserver
import threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT_DIR / "config"
SALES_DIST = ROOT_DIR / "pagina-vendas" / "dist"
SALES_IMAGES = ROOT_DIR / "pagina-vendas" / "public" / "images"
CAROUSEL_DIR = ROOT_DIR / "carrossel_pagina"
PDF_OUT = ROOT_DIR / "ESPECIFICACAO_1A1_TEMPLATE_LOWTICKET.pdf"

CHROME_PATH = "/usr/bin/google-chrome"


def load_json(name: str) -> dict:
    return json.loads((CONFIG_DIR / name).read_text("utf-8"))


def launch_browser(playwright):
    kwargs = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
    if os.path.exists(CHROME_PATH):
        kwargs["executable_path"] = CHROME_PATH
    return playwright.chromium.launch(**kwargs)


def png_to_jpeg_data_uri(png_bytes: bytes, max_width: int = 920, quality: int = 84) -> str:
    with Image.open(io.BytesIO(png_bytes)) as img:
        rgb = img.convert("RGB")
        if rgb.width > max_width:
            new_h = max(1, round(rgb.height * (max_width / rgb.width)))
            rgb = rgb.resize((max_width, new_h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        rgb.save(buf, format="JPEG", quality=quality, optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"


def file_to_data_uri(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Arquivo de imagem não encontrado: {path}")
    ext = path.suffix.lower().lstrip(".")
    mime = "image/webp" if ext == "webp" else f"image/{'jpeg' if ext in ('jpg', 'jpeg') else ext}"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def start_server(directory: Path):
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def log_message(self, format, *args):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def capture_live_snapshots(playwright) -> dict[str, str]:
    if not (SALES_DIST / "index.html").exists():
        raise RuntimeError("pagina-vendas/dist não encontrado. Execute `npm run build:sales` antes.")

    httpd, port = start_server(SALES_DIST)
    url = f"http://127.0.0.1:{port}/"
    snaps: dict[str, str] = {}

    selectors = [
        ("secao_0", "#secao-0"),
        ("secao_1", "#secao-1"),
        ("demo_carousel", "#demo-carousel"),
        ("secao_3", "#secao-3"),
        ("secao_4", "#secao-4"),
        ("secao_5", "#secao-5"),
        ("secao_6", "#secao-6"),
        ("secao_7", "#secao-7"),
        ("secao_9", "#secao-9"),
        ("secao_10", "#secao-10"),
        ("secao_11", "#secao-11"),
        ("footer", "footer"),
    ]

    try:
        browser = launch_browser(playwright)
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
            page.goto(url, wait_until="networkidle")

            total_h = page.evaluate("document.body.scrollHeight")
            for y in range(0, total_h + 600, 650):
                page.evaluate(f"window.scrollTo(0, {y})")
                page.wait_for_timeout(100)
            page.evaluate("window.scrollTo(0, 0)")
            page.add_style_tag(content='[data-testid="scroll-offer-nudge"] { display: none !important; }')
            page.wait_for_timeout(300)

            for key, sel in selectors:
                loc = page.locator(sel).first
                loc.scroll_into_view_if_needed()
                page.wait_for_timeout(150)
                png = loc.screenshot()
                snaps[key] = png_to_jpeg_data_uri(png, max_width=880, quality=84)

            # Capture UpsellModal
            page.locator('[data-testid="plan-basic-cta"]').scroll_into_view_if_needed()
            page.locator('[data-testid="plan-basic-cta"]').click()
            page.wait_for_timeout(300)
            modal_png = page.screenshot()
            snaps["upsell_modal"] = png_to_jpeg_data_uri(modal_png, max_width=880, quality=84)
            page.locator('[data-testid="upsell-modal-close"]').click()
            page.wait_for_timeout(150)
        finally:
            browser.close()
    finally:
        httpd.shutdown()

    return snaps


def esc(val) -> str:
    return html.escape(str(val))


def build_spec_html(theme: dict, offer: dict, sales: dict, deliverable: dict, snaps: dict[str, str]) -> str:
    colors = theme["colors"]
    fonts = theme["fonts"]
    layout = theme["layout"]

    hero_uri = file_to_data_uri(SALES_IMAGES / "hero-mockup.webp")
    pkg_uri = file_to_data_uri(SALES_IMAGES / "package-mockup.webp")
    bonus1_uri = file_to_data_uri(SALES_IMAGES / "bonus-1.webp")
    ficha1_uri = file_to_data_uri(CAROUSEL_DIR / "ficha-01.webp")

    # 29 Theme Color Tokens Metadata
    color_meta = [
        ("topBarBg", "--pv-top-bg", "Fundo da Barra de Anúncio Topo (#secao-0) — urgência máxima."),
        ("topBarText", "--pv-top-text", "Texto da Barra de Anúncio Topo (contraste sobre topBarBg)."),
        ("primary", "--pv-primary", "Cor principal da marca: fundo Hero, Features, Cards Ideais, Pacote e Plano Completo."),
        ("primaryDark", "--pv-primary-dark", "Tom escuro da marca: barra flutuante ScrollOfferNudge e gradientes escuros."),
        ("primaryText", "--pv-primary-text", "Texto sobre fundos primary (padrão branco #FFFFFF)."),
        ("accent", "--pv-accent", "Cor de destaque quente: fundo da Faixa de Dor (#secao-4), badges de Bônus e Urgência."),
        ("accentText", "--pv-accent-text", "Token de texto auxiliar sobre accent (na faixa de dor usa-se #111827 para alto contraste)."),
        ("ctaGreen", "--pv-cta-green", "Cor dos botões CTA principais (pílulas), badges de checks e Acesso Imediato."),
        ("ctaGreenShadow", "--pv-cta-green-shadow", "Tom de sombra/hover do CTA verde."),
        ("ctaText", "--pv-cta-text", "Texto interno dos botões CTA (padrão branco)."),
        ("statusOk", "—", "FIXO NO ENTREGÁVEL: Verde obrigatório para PADRÃO ORIGINAL / OK (#10B981)."),
        ("statusDefect", "—", "FIXO NO ENTREGÁVEL: Vermelho obrigatório para ALERTA / DEFEITO (#EF4444)."),
        ("background", "--pv-bg", "Fundo neutro geral da página e da seção de Planos (#secao-9)."),
        ("surface", "--pv-surface", "Fundo branco de seções alternadas (Carrossel, Ideal, Pacote, Bônus, Garantia, FAQ)."),
        ("text", "--pv-text", "Cor padrão de títulos e parágrafos sobre fundos claros."),
        ("textMuted", "--pv-text-muted", "Cor de textos secundários e legendas."),
        ("heroPillBg", "--pv-hero-pill-bg", "Fundo da pílula de segurança no topo do Hero."),
        ("heroPillText", "--pv-hero-pill-text", "Texto da pílula de segurança no topo do Hero."),
        ("heroListText", "--pv-hero-list", "Texto dos 3 bullets de destaque no Hero sobre primary."),
        ("bonusCardBg", "--pv-bonus-card-bg", "Fundo dos 6 cards da seção Bônus Exclusivos (#secao-7)."),
        ("bonusTagBg", "--pv-bonus-tag-bg", "Fundo da etiqueta BÔNUS #1..#6 e selo MAIS VENDIDO."),
        ("bonusTagText", "--pv-bonus-tag-text", "Texto da etiqueta BÔNUS #N."),
        ("bonusValueBg", "--pv-bonus-value-bg", "Fundo da pílula escura 'Valor: R$27 GRÁTIS' nos cards de bônus."),
        ("mintBg", "--pv-mint", "Fundo do quadro ROI abaixo dos planos e dos boxes internos de Upsell/Exit Modal."),
        ("mintBorder", "--pv-mint-border", "Borda do quadro ROI e dos cards da seção Ideal Para Você."),
        ("footerBg", "--pv-footer-bg", "Fundo escuro do Rodapé Legal (footer)."),
        ("footerText", "--pv-footer-text", "Texto claro do Rodapé Legal."),
        ("gold", "--pv-gold", "Cor dourada de destaque auxiliar / selos."),
        ("danger", "--pv-danger", "Cor de alerta/urgência auxiliar."),
    ]

    color_rows_html = []
    for key, css_var, usage in color_meta:
        hex_val = colors.get(key, "")
        color_rows_html.append(f"""
        <tr>
          <td><span class="swatch" style="background:{esc(hex_val)};"></span></td>
          <td><code>colors.{esc(key)}</code></td>
          <td><code>{esc(css_var)}</code></td>
          <td><code>{esc(hex_val)}</code></td>
          <td>{esc(usage)}</td>
        </tr>
        """)

    def field_table(rows: list[tuple[str, str, str]]) -> str:
        trs = "".join(
            f"<tr><td><code>{esc(k)}</code></td><td>{esc(cur)}</td><td>{esc(rule)}</td></tr>"
            for k, cur, rule in rows
        )
        return f"""
        <table class="spec-table">
          <thead><tr><th style="width:31%;">Campo JSON</th><th style="width:40%;">Valor Atual no Modelo</th><th style="width:29%;">Regra / Limite Recomendado</th></tr></thead>
          <tbody>{trs}</tbody>
        </table>
        """

    def block_card(num: str, title: str, selector: str, snap_key: str, layout_desc: str, rows: list[tuple[str, str, str]]) -> str:
        snap_html = (
            f'<div class="snap-box"><img src="{snaps[snap_key]}" alt="{esc(title)}" /></div>'
            if snap_key in snaps
            else ""
        )
        return f"""
        <div class="block-spec">
          <div class="block-head">
            <span class="block-badge">BLOCO {esc(num)}</span>
            <h3>{esc(title)}</h3>
            <code class="sel-pill">{esc(selector)}</code>
          </div>
          <p class="layout-desc"><strong>Layout & Comportamento:</strong> {layout_desc}</p>
          {snap_html}
          {field_table(rows)}
        </div>
        """

    # Build Block 1..12 specs
    blocks_html = []

    blocks_html.append(block_card(
        "01",
        "Barra de Anúncio no Topo (AnnouncementBar)",
        "#secao-0 • config/sales-page.json -> announcementBar",
        "secao_0",
        "Faixa de largura total (100%) no topo com fundo <code>topBarBg</code> (#E22400) e texto centralizado branco. Quando <code>showDate</code> é <code>true</code>, o JavaScript injeta automaticamente a data atual do navegador no padrão brasileiro (DD/MM/AAAA).",
        [
            ("announcementBar.prefix", sales["announcementBar"]["prefix"], "1 frase curta em caixa alta (40–65 caracteres)."),
            ("announcementBar.showDate", str(sales["announcementBar"]["showDate"]), "true para exibir data dinâmica do dia (DD/MM/AAAA)."),
        ]
    ))

    blocks_html.append(block_card(
        "02",
        "Hero Principal (HeroSection)",
        "#secao-1 • config/sales-page.json -> hero",
        "secao_1",
        "Coluna única centralizada (<code>max-w-3xl</code>) sobre fundo <code>primary</code> (#005B96). Ordem vertical: Pílula de Segurança → H1 (Archivo Black 900) → Subheadline → Mockup Principal (<code>hero-mockup.webp</code> com sombra projetada) → Parágrafo explicativo → Lista de <strong>3 checks</strong> → Botão CTA verde em pílula (rola suavemente até <code>#planos</code>) → Subtexto de entrega imediata.",
        [
            ("hero.badge", sales["hero"]["badge"], "Selo pílula topo (25–45 caracteres)."),
            ("hero.headline", sales["hero"]["headline"], "Promessa principal em CAIXA ALTA (90–125 caracteres)."),
            ("hero.subheadline", sales["hero"]["subheadline"], "Mecanismo + uso na prática (100–150 caracteres)."),
            ("hero.mockupImage", sales["hero"]["mockupImage"], "Imagem 1000×1000 px, 1:1, WebP transparente < 120KB."),
            ("hero.mockupAlt", sales["hero"]["mockupAlt"], "Texto alternativo de acessibilidade/SEO."),
            ("hero.paragraph", sales["hero"]["paragraph"], "Explicação objetiva do benefício (120–180 caracteres)."),
            ("hero.checklist[0..2]", f"3 itens: {' | '.join(sales['hero']['checklist'])}", "Exatamente 3 bullets curtos (40–75 chars cada)."),
            ("hero.ctaText", sales["hero"]["ctaText"], "Verbo de ação em CAIXA ALTA (20–32 chars)."),
            ("hero.ctaSubtext", sales["hero"]["ctaSubtext"], "Micro-prova de entrega imediata (35–55 chars)."),
        ]
    ))

    blocks_html.append(block_card(
        "03",
        "Carrossel Duplo de Fichas na Prática (CarouselSection)",
        "#demo-carousel • config/sales-page.json -> carousel",
        "demo_carousel",
        "Fundo branco <code>surface</code>. Exibe título + subtítulo + <strong>2 fileiras infinitas (marquee CSS)</strong> rolando em direções opostas (Fileira 1: cards 01–05 para a direita; Fileira 2: cards 06–10 para a esquerda). Usa <code>object-contain</code> (280px mobile / 400px desktop) para <strong>zero corte de texto</strong>, pausa no hover e abre zoom lightbox ao clicar em qualquer ficha.",
        [
            ("carousel.title", sales["carousel"]["title"], "Título da dobra em CAIXA ALTA (45–70 chars)."),
            ("carousel.subtitle", sales["carousel"]["subtitle"], "Instrução de interação (80–130 chars)."),
            ("carousel.items[0..9]", f"10 itens obrigatórios ({sales['carousel']['items'][0]['image']} .. ficha-10.webp)", "10 cards 900×1200 px (3:4), WebP < 120KB cada, com alt descritivo."),
        ]
    ))

    blocks_html.append(block_card(
        "04",
        "Diferenciais das Fichas (FeaturesSection)",
        "#secao-3 • config/sales-page.json -> features",
        "secao_3",
        "Fundo <code>primary</code>, título branco e grid de 2 colunas com <strong>5 cards brancos</strong> contendo ícone à esquerda (48×48 px) e texto em negrito preto à direita.",
        [
            ("features.title", sales["features"]["title"], "Título curto em CAIXA ALTA (20–40 chars)."),
            ("features.items[0..4].icon", "eye, layers, smartphone, timer, trendingDown", "5 ícones Lucide nativos OU caminhos /images/icon-N.webp (240×240 px)."),
            ("features.items[0..4].text", f"5 itens: {sales['features']['items'][0]['text']} ...", "5 frases diretas 'Recurso — benefício' (60–95 chars cada)."),
        ]
    ))

    blocks_html.append(block_card(
        "05",
        "Faixa de Dor Amplificada + Cronômetro (PainTimerSection)",
        "#secao-4 • config/sales-page.json -> painTimer",
        "secao_4",
        "Fundo quente <code>accent</code> (#FFAA00) com título escuro <code>#111827</code> de altíssimo contraste, subtítulo, caixa escura central com <strong>cronômetro regressivo real de 15:00</strong> (persistido na sessão) e botão CTA verde que rola até <code>#planos</code>.",
        [
            ("painTimer.title", sales["painTimer"]["title"], "Pergunta forte sobre prejuízo/tempo perdido (65–95 chars)."),
            ("painTimer.subtitle", sales["painTimer"]["subtitle"], "Frase de urgência curta (25–45 chars)."),
            ("painTimer.initialMinutes", str(sales["painTimer"]["initialMinutes"]), "Minutos iniciais do timer (padrão: 15)."),
            ("painTimer.ctaText", sales["painTimer"]["ctaText"], "Texto do botão CTA em CAIXA ALTA (22–38 chars)."),
        ]
    ))

    blocks_html.append(block_card(
        "06",
        "Para Quem É o Pacote (IdealForYouSection)",
        "#secao-5 • config/sales-page.json -> idealForYou",
        "secao_5",
        "Fundo branco, título em caixa alta e grid responsivo (1 col mobile / 2 tablet / 3 desktop) exibindo <strong>6 cards azuis (<code>primary</code>)</strong> com check verde, título curto em caixa alta e parágrafo explicativo.",
        [
            ("idealForYou.title", sales["idealForYou"]["title"], "Título da seção em CAIXA ALTA (30–50 chars)."),
            ("idealForYou.items[0..5].title", f"6 títulos: {sales['idealForYou']['items'][0]['title']} ...", "Exatamente 6 títulos curtos em CAIXA ALTA (22–35 chars)."),
            ("idealForYou.items[0..5].description", f"6 descrições: {sales['idealForYou']['items'][0]['description']}", "1 frase objetiva por card (70–115 chars)."),
        ]
    ))

    blocks_html.append(block_card(
        "07",
        "Tudo o Que Você Vai Receber (PackageSection)",
        "#secao-6 • config/sales-page.json -> packageSection",
        "secao_6",
        "Fundo branco com card central único (<code>max-w-2xl</code>) na cor <code>primary</code>, contendo selo verde no topo, título e subtítulo do card, <strong>mockup da composição completa</strong> (<code>package-mockup.webp</code>) e checklist divisório de <strong>10 entregáveis</strong>.",
        [
            ("packageSection.title", sales["packageSection"]["title"], "Título da seção em CAIXA ALTA."),
            ("packageSection.badge", sales["packageSection"]["badge"], "Pílula verde topo (ex.: ⚡ ACESSO IMEDIATO)."),
            ("packageSection.cardTitle", sales["packageSection"]["cardTitle"], "Título interno em CAIXA ALTA (40–65 chars)."),
            ("packageSection.cardSubtitle", sales["packageSection"]["cardSubtitle"], "Subtítulo de facilidade de uso (45–75 chars)."),
            ("packageSection.mockupImage", sales["packageSection"]["mockupImage"], "800×800 px (1:1), WebP transparente < 120KB."),
            ("packageSection.mockupAlt", sales["packageSection"]["mockupAlt"], "Descrição da composição do pacote."),
            ("packageSection.items[0..9]", f"10 itens (de '{sales['packageSection']['items'][0]}' até '{sales['packageSection']['items'][-1]}')", "Lista exata com 10 itens terminando em 'E muito mais…'."),
        ]
    ))

    blocks_html.append(block_card(
        "08",
        "Grade dos 6 Bônus Exclusivos (BonusSection)",
        "#secao-7 • config/sales-page.json -> bonusSection",
        "secao_7",
        "Fundo branco, título + subtítulo em itálico + badge <code>accent</code>. Abaixo, grid de 3 colunas × 2 linhas com <strong>6 cards</strong> (fundo <code>bonusCardBg</code>), cada um com imagem do bônus, tag amarela <code>BÔNUS #N</code> fixa no canto superior direito, título, descrição e pílula escura <code>Valor: R$27 GRÁTIS</code>.",
        [
            ("bonusSection.title", sales["bonusSection"]["title"], "Cabeçalho de transição (25–40 chars)."),
            ("bonusSection.subtitle", sales["bonusSection"]["subtitle"], "Subtítulo introdutório curto."),
            ("bonusSection.badge", sales["bonusSection"]["badge"], "Badge de destaque (ex.: 🎁 6 BÔNUS EXCLUSIVOS)."),
            ("bonusSection.items[0..5].number", "1 a 6", "Numeração sequencial dos 6 bônus."),
            ("bonusSection.items[0..5].title", f"6 títulos (ex.: {sales['bonusSection']['items'][0]['title']})", "Nome claro e vendável de cada bônus (25–50 chars)."),
            ("bonusSection.items[0..5].description", "1 a 2 linhas explicando a utilidade prática", "Descrição objetiva (75–115 chars)."),
            ("bonusSection.items[0..5].value", "R$27", "Valor ancorado riscado (exibido antes de GRÁTIS)."),
            ("bonusSection.items[0..5].image", "/images/bonus-1.webp .. /images/bonus-6.webp", "6 imagens 700×700 px (1:1), WebP transparente < 120KB."),
        ]
    ))

    blocks_html.append(block_card(
        "09",
        "Planos Básico & Completo + ROI (PricingSection)",
        "#secao-9 (#planos) • config/sales-page.json -> pricing + config/offer.json",
        "secao_9",
        "Fundo neutro <code>#F4F4F4</code> com badge de urgência, título e 2 cards lado a lado: <strong>Plano Básico</strong> (fundo branco, borda preta 2px, 4 itens, sem bônus — clique abre <code>UpsellModal</code>) e <strong>Plano Completo</strong> (fundo <code>primary</code>, 2 badges, mockup, pílula 2x, 8 itens, CTA direto Hotmart + ícones PIX/Cartão/Boleto). Abaixo: quadro verde menta de ROI + selo Compra Segura.",
        [
            ("pricing.urgencyBadge / title", f"{sales['pricing']['urgencyBadge']} | {sales['pricing']['title']}", "Cabeçalho da seção de oferta."),
            ("pricing.basic.name / subtitle / ctaText", f"{sales['pricing']['basic']['name']} | {sales['pricing']['basic']['subtitle']} | {sales['pricing']['basic']['ctaText']}", "Card esquerdo (dispara Popup Upsell antes do checkout)."),
            ("pricing.basic.items[0..3]", "4 itens", "Exatamente 4 benefícios do pacote básico (sem bônus)."),
            ("pricing.complete.badgeTop / urgencyBadge / highlightPill", f"{sales['pricing']['complete']['badgeTop']} | {sales['pricing']['complete']['urgencyBadge']} | {sales['pricing']['complete']['highlightPill']}", "Pílulas visuais de destaque do Plano Completo."),
            ("pricing.complete.mockupImage", sales["pricing"]["complete"]["mockupImage"], "800×800 px (1:1), WebP transparente < 120KB."),
            ("pricing.complete.items[0..7]", "8 itens (produto principal + 6 bônus + acesso vitalício)", "8 linhas completas listando tudo do Plano Completo."),
            ("pricing.complete.ctaText", sales["pricing"]["complete"]["ctaText"], "Botão principal apontando para checkoutLinks.complete."),
            ("pricing.callout.title / description", f"{sales['pricing']['callout']['title']} — {sales['pricing']['callout']['description']}", "Quadro de retorno sobre investimento (fundo mintBg)."),
            ("pricing.securityFooter", sales["pricing"]["securityFooter"], "Texto de rodapé da oferta com cadeado 🔒."),
        ]
    ))

    blocks_html.append(block_card(
        "10",
        "Garantia Incondicional de 15 Dias (GuaranteeSection)",
        "#secao-10 • config/sales-page.json -> guarantee",
        "secao_10",
        "Fundo branco em layout de 2 colunas: à esquerda, <strong>Selo Dourado Vetorial SVG automático</strong> exibindo os dias (<code>badgeDays</code>); à direita, título em caixa alta, introdução, <strong>3 bullets</strong> de isenção de burocracia e frase final de risco zero.",
        [
            ("guarantee.badgeDays", sales["guarantee"]["badgeDays"], "Texto central do selo dourado SVG (ex.: 15 DIAS)."),
            ("guarantee.title", sales["guarantee"]["title"], "Título da garantia em CAIXA ALTA."),
            ("guarantee.introBold / introText", f"{sales['guarantee']['introBold']} {sales['guarantee']['introText']}", "Abertura da lista de motivos."),
            ("guarantee.bullets[0..2]", "3 bullets curtos", "Exatamente 3 motivos objetivos de reembolso."),
            ("guarantee.closing", sales["guarantee"]["closing"], "Fechamento reforçando zero burocracia."),
        ]
    ))

    blocks_html.append(block_card(
        "11",
        "Perguntas Frequentes — FAQ (FAQSection)",
        "#secao-11 • config/sales-page.json -> faq",
        "secao_11",
        "Fundo branco, título centralizado e lista vertical retrátil (elemento nativo HTML <code>&lt;details&gt;</code> acessível com ícone <code>+</code> que rotaciona ao abrir). Alimenta também o JSON-LD <code>FAQPage</code> do Google.",
        [
            ("faq.title", sales["faq"]["title"], "Título da seção (PERGUNTAS FREQUENTES)."),
            ("faq.items[0..5].question", f"6 perguntas (ex.: {sales['faq']['items'][0]['question']})", "6 objeções principais do nicho (acesso, celular, formato, garantia, facilidade, nível técnico)."),
            ("faq.items[0..5].answer", "Respostas claras e diretas", "1–3 linhas cada (110–220 chars)."),
        ]
    ))

    blocks_html.append(block_card(
        "12",
        "Rodapé Legal & Aviso de Plataforma (Footer)",
        "footer • config/sales-page.json -> footer",
        "footer",
        "Faixa final escura (<code>footerBg</code> #111111) com texto branco centralizado contendo direitos autorais e disclaimer padrão para tráfego pago (Meta Ads / suporte em horário comercial).",
        [
            ("footer.copyright", sales["footer"]["copyright"], "Linha de copyright."),
            ("footer.disclaimer", sales["footer"]["disclaimer"][:140] + "...", "Aviso legal completo de não afiliação ao Facebook, privacidade e atendimento."),
        ]
    ))

    # CRO components + offer.json fields
    upsell_snap_html = (
        f'<div class="snap-box"><img src="{snaps["upsell_modal"]}" alt="UpsellModal" /></div>'
        if "upsell_modal" in snaps
        else ""
    )

    upsell_rows = [
        ("upsellModal.eyebrow", sales["upsellModal"]["eyebrow"], "Alerta vermelho no topo do popup."),
        ("upsellModal.titlePrefix", sales["upsellModal"]["titlePrefix"], "Concatenado automaticamente com prices.upsellComplete."),
        ("upsellModal.description", sales["upsellModal"]["description"], "Texto de reforço para aceitar o upgrade."),
        ("upsellModal.badge / sublabel", f"{sales['upsellModal']['badge']} | {sales['upsellModal']['sublabel']}", "Rótulos da caixa verde de oferta."),
        ("upsellModal.acceptCtaPrefix", sales["upsellModal"]["acceptCtaPrefix"], "Botão verde principal (usa checkoutLinks.upsellComplete)."),
        ("upsellModal.declineIntro / declineCtaPrefix", f"{sales['upsellModal']['declineIntro']} | {sales['upsellModal']['declineCtaPrefix']}", "Botão secundário discreto para manter o Básico (checkoutLinks.basic)."),
    ]

    exit_rows = [
        ("exitOfferModal.eyebrow / title", f"{sales['exitOfferModal']['eyebrow']} | {sales['exitOfferModal']['title']}", "Cabeçalho do popup de saída / voltar no celular."),
        ("exitOfferModal.description", sales["exitOfferModal"]["description"], "Descrição da última chance antes de fechar a página."),
        ("exitOfferModal.timerLabel / initialSeconds", f"{sales['exitOfferModal']['timerLabel']} | {sales['exitOfferModal']['initialSeconds']}s (05:00)", "Cronômetro regressivo exibido no modal."),
        ("exitOfferModal.ctaPrefix / sublabel", f"{sales['exitOfferModal']['ctaPrefix']} | {sales['exitOfferModal']['sublabel']}", "Botão principal (usa checkoutLinks.exitComplete e prices.exitComplete)."),
        ("exitOfferModal.dismissText", sales["exitOfferModal"]["dismissText"], "Link de fechar modal e continuar na página."),
    ]

    nudge_rows = [
        ("scrollNudge.defaultTitle / defaultSubtitle", f"{sales['scrollNudge']['defaultTitle']} | {sales['scrollNudge']['defaultSubtitle']}", "Exibido após passar o carrossel e antes de chegar aos planos."),
        ("scrollNudge.endTitle / endSubtitle", f"{sales['scrollNudge']['endTitle']} | {sales['scrollNudge']['endSubtitle']}", "Exibido quando o usuário já passou da seção #planos."),
        ("scrollNudge.ctaText", sales["scrollNudge"]["ctaText"], "Botão compacto verde que rola de volta até #planos."),
    ]

    offer_rows = [
        ("productName", offer["productName"], "Nome do produto (usado também no schema Product do Google)."),
        ("bonusesIncludedByPlan", "basic: false | complete: true", "Regra protegida: bônus pertencem somente ao Plano Completo."),
        ("checkoutLinks.basic", offer["checkoutLinks"]["basic"], "URL Hotmart do Plano Básico (NÃO incluir utm_)."),
        ("checkoutLinks.complete", offer["checkoutLinks"]["complete"], "URL Hotmart do Plano Completo (NÃO incluir utm_)."),
        ("checkoutLinks.upsellComplete", offer["checkoutLinks"]["upsellComplete"], "URL Hotmart do Upsell (Completo com desconto ao clicar no Básico)."),
        ("checkoutLinks.exitComplete", offer["checkoutLinks"]["exitComplete"], "URL Hotmart do Exit Offer / Back-Redirect."),
        ("prices.basicOriginal / basicCurrent / basicNumeric", f"{offer['prices']['basicOriginal']} / {offer['prices']['basicCurrent']} / {offer['prices']['basicNumeric']}", "Preço âncora, atual formatado e numérico JSON-LD."),
        ("prices.basicInstallments / basicSavings", f"{offer['prices']['basicInstallments']} | {offer['prices']['basicSavings']}", "Parcelamento e economia do Básico."),
        ("prices.completeOriginal / completeCurrent / completeNumeric", f"{offer['prices']['completeOriginal']} / {offer['prices']['completeCurrent']} / {offer['prices']['completeNumeric']}", "Preço âncora, atual formatado e numérico JSON-LD."),
        ("prices.completeInstallments / completeSavings", f"{offer['prices']['completeInstallments']} | {offer['prices']['completeSavings']}", "Parcelamento e economia do Completo."),
        ("prices.upsellComplete / exitComplete", f"{offer['prices']['upsellComplete']} | {offer['prices']['exitComplete']}", "Preços exibidos dentro do Popup 1 e Popup 2."),
        ("tracking.utmScriptUrl / pixelScriptUrl / siteUrl", f"{offer['tracking']['utmScriptUrl']} | {offer['tracking']['pixelScriptUrl']} | {offer['tracking']['siteUrl']}", "Scripts rrbfyutm injetados automaticamente pelo sync-config.mjs."),
        ("seo.title / description / brandName / category", f"{sales['seo']['title']} | {sales['seo']['brandName']}", "Meta tags OG/HTML e dados estruturados Schema.org."),
    ]

    master_prompt = """Você é especialista em Copywriting, Design System e Criação de Produtos Digitais Low-Ticket.
Vou te enviar as informações do meu NOVO PRODUTO abaixo e preciso que você gere toda a adaptação 1:1 para o meu repositório `template-lowticket`, seguindo RIGOROSAMENTE a estrutura deste manual:

=== DADOS DO MEU NOVO PRODUTO ===
- Nome do Produto: [PREENCHER]
- Público-Alvo / Dor Principal: [PREENCHER]
- Concepção ACO / Cores Desejadas: [PREENCHER]
- Quantidade Total de Fichas / Módulos: [PREENCHER]
- Preços (Básico / Upsell / Completo / Exit): [EX: R$ 17,90 / R$ 21,99 / R$ 27,90 / R$ 19,90]
- Links de Checkout Hotmart (ou deixar placeholders LINK_CHECKOUT_*): [PREENCHER]

=== O QUE VOCÊ DEVE ME ENTREGAR ===
1. `config/theme.json`: Todos os 29 tokens de cor adaptados à minha Concepção ACO com alto contraste (mantendo `statusOk: "#10B981"` e `statusDefect: "#EF4444"`).
2. `config/offer.json`: Preços, parcelas, economia e os 4 slots de checkout sem parâmetros `utm_`.
3. `config/sales-page.json`: Substituição linha por linha dos 12 blocos + 3 componentes CRO + SEO sem resumir e respeitando exatamente:
   - Hero: 1 badge, 1 headline, 1 subheadline, 1 parágrafo, EXATAMENTE 3 checks, 1 CTA
   - Carrossel: EXATAMENTE 10 itens (`ficha-01.webp` a `ficha-10.webp`)
   - Features: EXATAMENTE 5 diferenciais
   - PainTimer: título de dor + timer de 15 minutos + CTA
   - IdealForYou: EXATAMENTE 6 cards (título + descrição)
   - PackageSection: selo + título + subtítulo + EXATAMENTE 10 itens
   - BonusSection: EXATAMENTE 6 bônus (título, descrição, valor ancorado)
   - Pricing: Plano Básico (4 itens, sem bônus) + Plano Completo (8 itens, com 6 bônus) + callout ROI
   - Guarantee: 15 dias + 3 bullets
   - FAQ: EXATAMENTE 6 perguntas e respostas
   - Modais CRO: UpsellModal, ExitOfferModal (5 min) e ScrollOfferNudge
4. Prompts detalhados de criação de imagens para o meu Designer / IA de imagem gerar:
   - `hero-mockup.webp`: 1000×1000 px (1:1), FUNDO TRANSPARENTE (PNG/RGBA), smartphone exibindo o Web App + capa do Guia PDF ao lado.
   - `package-mockup.webp`: 800×800 px (1:1), FUNDO TRANSPARENTE (PNG/RGBA), composição completa (Web App + PDF + 6 bônus).
   - `bonus-1.webp` a `bonus-6.webp`: 6 imagens 700×700 px (1:1), FUNDO TRANSPARENTE (PNG/RGBA), deixando o CANTO SUPERIOR DIREITO livre para o selo automático `BÔNUS #N`.
   - Diretriz visual dos 10 cards do carrossel: 900×1200 px (3:4 vertical), comparativo verde `#10B981` vs vermelho `#EF4444` com setas e sem texto perto das bordas."""

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <style>
    @page {{
      size: A4 portrait;
      margin: 16mm 13mm 16mm 13mm;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: Inter, system-ui, -apple-system, sans-serif;
      font-size: 9pt;
      line-height: 1.45;
      color: #0f172a;
      background: #ffffff;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 7.8pt;
      background: #f1f5f9;
      color: #0f172a;
      padding: 1px 4px;
      border-radius: 4px;
      word-break: break-word;
    }}
    .page-break {{ page-break-before: always; }}
    /* COVER */
    .cover {{
      background: linear-gradient(155deg, {esc(colors['primary'])} 0%, {esc(colors['primaryDark'])} 100%);
      color: #ffffff;
      border-radius: 16px;
      padding: 14mm 12mm;
      margin-bottom: 7mm;
    }}
    .cover-kicker {{
      display: inline-block;
      background: {esc(colors['accent'])};
      color: #111827;
      font-weight: 900;
      font-size: 8.5pt;
      padding: 4px 12px;
      border-radius: 999px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
    }}
    .cover h1 {{
      font-size: 23pt;
      font-weight: 900;
      line-height: 1.1;
      margin-top: 5mm;
      letter-spacing: -0.02em;
    }}
    .cover-sub {{
      margin-top: 3.5mm;
      font-size: 10.5pt;
      line-height: 1.45;
      color: rgba(255,255,255,0.9);
    }}
    .cover-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 3mm;
      margin-top: 6mm;
    }}
    .stat-box {{
      background: rgba(255,255,255,0.12);
      border: 1px solid rgba(255,255,255,0.22);
      border-radius: 10px;
      padding: 3mm;
    }}
    .stat-box strong {{ display: block; font-size: 14pt; font-weight: 900; color: #ffe08a; }}
    .stat-box span {{ font-size: 7.5pt; font-weight: 600; color: rgba(255,255,255,0.9); }}
    /* HEADINGS */
    .sec-title {{
      margin-top: 2mm;
      margin-bottom: 3.5mm;
      padding-bottom: 2mm;
      border-bottom: 2.5px solid {esc(colors['primary'])};
    }}
    .sec-title small {{
      display: block;
      font-size: 7.5pt;
      font-weight: 900;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: {esc(colors['primary'])};
    }}
    .sec-title h2 {{
      font-size: 15pt;
      font-weight: 900;
      color: #0f172a;
      line-height: 1.15;
    }}
    p.lead {{
      margin-bottom: 3.5mm;
      color: #334155;
      font-size: 9pt;
    }}
    /* TABLES */
    table.spec-table {{
      width: 100%;
      border-collapse: collapse;
      margin-bottom: 4.5mm;
      font-size: 7.8pt;
    }}
    table.spec-table th {{
      background: #0f172a;
      color: #ffffff;
      text-align: left;
      padding: 2mm 2.5mm;
      font-weight: 800;
      font-size: 7.5pt;
    }}
    table.spec-table td {{
      border: 1px solid #e2e8f0;
      padding: 1.7mm 2.2mm;
      vertical-align: top;
      line-height: 1.35;
    }}
    table.spec-table code {{
      font-size: 7.1pt;
      word-break: normal;
      overflow-wrap: break-word;
    }}
    table.spec-table.compact td {{
      padding: 1.35mm 2mm;
      font-size: 7.4pt;
      line-height: 1.3;
    }}
    table.spec-table tr:nth-child(even) td {{
      background: #f8fafc;
    }}
    table.spec-table tr {{
      break-inside: avoid;
    }}
    .swatch {{
      display: inline-block;
      width: 16px;
      height: 16px;
      border-radius: 4px;
      border: 1px solid #94a3b8;
      vertical-align: middle;
    }}
    /* ASSET ANATOMY CARDS */
    .asset-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 4mm;
      margin-bottom: 4.5mm;
    }}
    .asset-card {{
      border: 1.5px solid #cbd5e1;
      border-radius: 12px;
      padding: 3.5mm;
      background: #f8fafc;
      break-inside: avoid;
      display: flex;
      flex-direction: column;
      gap: 2mm;
    }}
    .asset-card h3 {{
      font-size: 10pt;
      font-weight: 900;
      color: {esc(colors['primary'])};
    }}
    .asset-preview {{
      height: 44mm;
      border-radius: 8px;
      border: 1px dashed #94a3b8;
      background-image: linear-gradient(45deg, #e2e8f0 25%, transparent 25%),
                        linear-gradient(-45deg, #e2e8f0 25%, transparent 25%),
                        linear-gradient(45deg, transparent 75%, #e2e8f0 75%),
                        linear-gradient(-45deg, transparent 75%, #e2e8f0 75%);
      background-size: 12px 12px;
      background-position: 0 0, 0 6px, 6px -6px, -6px 0px;
      background-color: #ffffff;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 2mm;
      overflow: hidden;
    }}
    .asset-preview.solid {{ background: #ffffff; background-image: none; }}
    .asset-preview img {{ max-height: 100%; max-width: 100%; object-fit: contain; }}
    .pill-row {{ display: flex; flex-wrap: wrap; gap: 1.5mm; }}
    .mini-pill {{
      background: #e0f2fe;
      color: #075985;
      font-weight: 800;
      font-size: 7.2pt;
      padding: 1.5px 6px;
      border-radius: 999px;
    }}
    .mini-pill.warn {{ background: #fef3c7; color: #92400e; }}
    .asset-card p {{ font-size: 8pt; color: #334155; line-height: 1.38; }}
    /* BLOCK SPECS */
    .block-spec {{
      border: 1.5px solid #cbd5e1;
      border-radius: 12px;
      padding: 3.5mm;
      margin-bottom: 4.5mm;
      background: #ffffff;
      break-inside: avoid;
    }}
    .block-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 2.5mm;
      margin-bottom: 2mm;
    }}
    .block-badge {{
      background: {esc(colors['primary'])};
      color: #ffffff;
      font-size: 7.5pt;
      font-weight: 900;
      padding: 2px 8px;
      border-radius: 999px;
    }}
    .block-head h3 {{ font-size: 10.5pt; font-weight: 900; color: #0f172a; }}
    .sel-pill {{ margin-left: auto; font-size: 7pt; }}
    .layout-desc {{ font-size: 8pt; color: #334155; margin-bottom: 2.5mm; }}
    .snap-box {{
      background: #f1f5f9;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      padding: 2mm;
      margin-bottom: 2.5mm;
      text-align: center;
    }}
    .snap-box img {{
      max-height: 44mm;
      max-width: 100%;
      object-fit: contain;
      border-radius: 4px;
      box-shadow: 0 2px 8px rgba(15,23,42,0.12);
    }}
    /* CALLOUT & PROMPT */
    .callout {{
      background: #eff6ff;
      border-left: 4px solid {esc(colors['primary'])};
      border-radius: 6px;
      padding: 3mm 3.5mm;
      margin-bottom: 4mm;
      font-size: 8.2pt;
      break-inside: avoid;
    }}
    .callout.warn {{
      background: #fffbeb;
      border-left-color: #d97706;
    }}
    pre.prompt-box {{
      background: #0f172a;
      color: #f8fafc;
      border-radius: 10px;
      padding: 4mm;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 7.5pt;
      line-height: 1.45;
      white-space: pre-wrap;
      word-break: break-word;
    }}
    .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 3.5mm; margin-bottom: 4mm; }}
    .info-box {{
      border: 1px solid #cbd5e1;
      border-radius: 10px;
      padding: 3mm;
      background: #f8fafc;
      break-inside: avoid;
    }}
    .info-box h4 {{ font-size: 8.8pt; font-weight: 900; margin-bottom: 1.5mm; color: {esc(colors['primary'])}; }}
    .info-box ul {{ padding-left: 4mm; font-size: 8pt; color: #334155; }}
    .info-box li {{ margin-bottom: 1mm; }}
  </style>
</head>
<body>

  <!-- SEÇÃO 1: CAPA & VISÃO GERAL -->
  <div class="cover">
    <span class="cover-kicker">Especificação Técnica &amp; Visual 1:1 • rrblowticket/template-lowticket</span>
    <h1>MANUAL COMPLETO DA PÁGINA MODELO (PARA DESIGNER &amp; IA)</h1>
    <p class="cover-sub">
      Documento mestre com o raio-X completo de todos os 12 blocos da página de vendas, os 3 modais/gatilhos CRO,
      todos os campos de texto editáveis, medidas exatas de cada mockup e card do carrossel, paleta de cores,
      estrutura dos entregáveis (Web App + PDF) e todos os scripts do sistema.
    </p>
    <div class="cover-grid">
      <div class="stat-box"><strong>12 + 3</strong><span>12 blocos fixos + 3 gatilhos CRO flutuantes</span></div>
      <div class="stat-box"><strong>10 Cards</strong><span>Carrossel duplo 3:4 (900×1200 px, &lt;120KB)</span></div>
      <div class="stat-box"><strong>8 Mockups</strong><span>1 Hero + 1 Pacote + 6 Bônus (WebP RGBA)</span></div>
      <div class="stat-box"><strong>4 JSONs</strong><span>Toda alteração feita apenas em config/*.json</span></div>
    </div>
  </div>

  <div class="sec-title">
    <small>Seção 1 • Arquitetura &amp; Ordem da Página</small>
    <h2>Mapa Sequencial da Página Modelo (De Cima para Baixo)</h2>
  </div>
  <p class="lead">
    Todo o template foi estruturado para que você (ou outra IA/Designer) altere apenas os 4 arquivos da pasta
    <code>config/</code> (<code>theme.json</code>, <code>offer.json</code>, <code>sales-page.json</code> e <code>deliverable.json</code>) e as imagens em <code>pagina-vendas/public/images/</code> e <code>webapp/public/assets/fichas/</code>, sem precisar reescrever código.
  </p>

  <table class="spec-table">
    <thead>
      <tr><th style="width:8%;">Ordem</th><th style="width:24%;">Bloco / Componente</th><th style="width:20%;">ID / Arquivo</th><th style="width:48%;">Função na Conversão &amp; Elementos Obrigatórios</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>01</strong></td><td>Barra de Anúncio</td><td><code>#secao-0</code> / AnnouncementBar</td><td>Urgência no topo em vermelho com a data automática de hoje (<code>DD/MM/AAAA</code>).</td></tr>
      <tr><td><strong>02</strong></td><td>Hero Principal</td><td><code>#secao-1</code> / HeroSection</td><td>Selo seguro + H1 forte + subheadline + mockup 1000×1000 + parágrafo + 3 checks + CTA + entrega.</td></tr>
      <tr><td><strong>03</strong></td><td>Carrossel Duplo</td><td><code>#demo-carousel</code> / CarouselSection</td><td><strong>10 cards 3:4</strong> (2 fileiras infinitas em direções opostas) sem corte de texto + zoom ao clicar.</td></tr>
      <tr><td><strong>04</strong></td><td>Benefícios das Fichas</td><td><code>#secao-3</code> / FeaturesSection</td><td>5 cards brancos (grid 2 col) destacando facilidade de leitura, organização e testes rápidos.</td></tr>
      <tr><td><strong>05</strong></td><td>Dor + Timer 15 Min</td><td><code>#secao-4</code> / PainTimerSection</td><td>Faixa laranja com pergunta de dor + cronômetro real de 15:00 + CTA verde.</td></tr>
      <tr><td><strong>06</strong></td><td>Para Quem É</td><td><code>#secao-5</code> / IdealForYouSection</td><td>6 cards na cor da marca (grid 3×2) conectando benefícios ao bolso/segurança do comprador.</td></tr>
      <tr><td><strong>07</strong></td><td>Pacote Completo</td><td><code>#secao-6</code> / PackageSection</td><td>Card único escuro com selo Acesso Imediato, mockup 800×800 e lista de 10 entregáveis.</td></tr>
      <tr><td><strong>08</strong></td><td>6 Bônus Exclusivos</td><td><code>#secao-7</code> / BonusSection</td><td>Grid 3×2 com 6 mockups 700×700, tag <code>BÔNUS #1..#6</code> e valor ancorado <code>R$27 → GRÁTIS</code>.</td></tr>
      <tr><td><strong>09</strong></td><td>Planos + ROI</td><td><code>#secao-9 (#planos)</code> / PricingSection</td><td>Card Básico (4 itens, abre Upsell) vs Card Completo (8 itens, link Hotmart) + Quadro ROI.</td></tr>
      <tr><td><strong>10</strong></td><td>Garantia 15 Dias</td><td><code>#secao-10</code> / GuaranteeSection</td><td>Selo dourado SVG automático + título + 3 bullets + promessa de risco zero.</td></tr>
      <tr><td><strong>11</strong></td><td>FAQ</td><td><code>#secao-11</code> / FAQSection</td><td>6 perguntas frequentes em acordeão retrátil <code>&lt;details&gt;</code> (também gera JSON-LD do Google).</td></tr>
      <tr><td><strong>12</strong></td><td>Rodapé Legal</td><td><code>footer</code> / Footer</td><td>Copyright + disclaimer obrigatório de anúncios (Meta/Facebook) e horário de atendimento.</td></tr>
      <tr><td><strong>CRO 1</strong></td><td>Popup Upsell</td><td><code>UpsellModal</code></td><td>Dispara ao clicar no Plano Básico; oferece upgrade para o Completo com desconto intermediário.</td></tr>
      <tr><td><strong>CRO 2</strong></td><td>Popup Exit / Voltar</td><td><code>ExitOfferModal</code></td><td>Dispara 1x/sessão ao tentar sair (desktop) ou voltar (mobile), com timer de 05:00 e preço menor.</td></tr>
      <tr><td><strong>CRO 3</strong></td><td>Barra Fixa Inferior</td><td><code>ScrollOfferNudge</code></td><td>Atalho flutuante que aparece após o carrossel e se esconde quando <code>#planos</code> já está na tela.</td></tr>
    </tbody>
  </table>

  <!-- SEÇÃO 2: IDENTIDADE VISUAL -->
  <div class="page-break"></div>
  <div class="sec-title">
    <small>Seção 2 • Identidade Visual &amp; Tokens CSS</small>
    <h2>Tipografia, Layout &amp; Todos os 29 Tokens de Cor (<code>config/theme.json</code>)</h2>
  </div>

  <div class="two-col">
    <div class="info-box">
      <h4>Tipografia (Google Fonts Automático)</h4>
      <ul>
        <li><strong>Títulos (<code>fonts.heading</code>):</strong> <code>{esc(fonts['heading'])}</code> — peso 900, usada em H1, H2, H3 de destaque e preços.</li>
        <li><strong>Corpo / Botões (<code>fonts.body</code>):</strong> <code>{esc(fonts['body'])}</code> — pesos 400 a 900 para máxima leitura no celular.</li>
        <li><strong>URL carregada (<code>fonts.googleFontsUrl</code>):</strong> sincronizada nos dois <code>index.html</code> via <code>npm run sync</code>.</li>
      </ul>
    </div>
    <div class="info-box">
      <h4>Medidas Estruturais &amp; Regras de Contraste</h4>
      <ul>
        <li><strong>Largura Máxima (<code>layout.containerMaxPx</code>):</strong> <code>{esc(layout['containerMaxPx'])} px</code></li>
        <li><strong>Arredondamento (<code>layout.radiusPx</code>):</strong> <code>{esc(layout['radiusPx'])} px</code></li>
        <li><strong>Regra de Ouro para Designer/IA:</strong> Sempre manter <code>statusOk (#10B981)</code> e <code>statusDefect (#EF4444)</code> nas fichas e garantir alto contraste entre fundo e texto (ex.: texto escuro em fundo <code>accent</code> claro).</li>
      </ul>
    </div>
  </div>

  <table class="spec-table">
    <thead>
      <tr><th style="width:6%;">Cor</th><th style="width:20%;">Chave JSON</th><th style="width:17%;">Variável CSS</th><th style="width:11%;">Hex Atual</th><th style="width:46%;">Onde é Aplicada no Layout</th></tr>
    </thead>
    <tbody>
      {''.join(color_rows_html)}
    </tbody>
  </table>

  <!-- SEÇÃO 3: ESPECIFICAÇÃO DE IMAGENS E MOCKUPS -->
  <div class="page-break"></div>
  <div class="sec-title">
    <small>Seção 3 • Briefing Visual para Designer &amp; Prompts de Imagem</small>
    <h2>Quantidades, Dimensões Exatas, Zonas de Segurança e Peso das Imagens</h2>
  </div>

  <div class="callout warn">
    <strong>REGRA OBRIGATÓRIA DE PERFORMANCE:</strong> Toda imagem nova inserida na Página de Vendas, nos Bônus, no Carrossel ou no Web App deve estar em formato <strong><code>.webp</code> com tamanho estritamente menor que <code>120 KB</code></strong>. O script <code>scripts/optimize-images.py</code> faz essa conversão e redimensionamento automaticamente preservando a transparência (PNG → WebP RGBA).
  </div>

  <table class="spec-table">
    <thead>
      <tr><th>Ativo</th><th>Qtd.</th><th>Dimensão Exata</th><th>Proporção</th><th>Fundo</th><th>Destino no Repositório</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Mockup Principal Hero</strong></td><td>1</td><td><code>1000 × 1000 px</code></td><td>1:1</td><td>Transparente (RGBA)</td><td><code>pagina-vendas/public/images/hero-mockup.webp</code></td></tr>
      <tr><td><strong>Cards do Carrossel</strong></td><td><strong>10</strong></td><td><code>900 × 1200 px</code></td><td>3:4 (Vertical)</td><td>Sólido <code>#FFFFFF</code></td><td><code>carrossel_pagina/ficha-01..10.webp</code> + <code>pagina-vendas/public/images/carousel/</code></td></tr>
      <tr><td><strong>Mockup Pacote / Completo</strong></td><td>1</td><td><code>800 × 800 px</code></td><td>1:1</td><td>Transparente (RGBA)</td><td><code>pagina-vendas/public/images/package-mockup.webp</code></td></tr>
      <tr><td><strong>Mockups dos Bônus</strong></td><td><strong>6</strong></td><td><code>700 × 700 px</code></td><td>1:1</td><td>Transparente (RGBA)</td><td><code>pagina-vendas/public/images/bonus-1..6.webp</code></td></tr>
      <tr><td><strong>Ícones do Bloco 4 (Opcional)</strong></td><td>5</td><td><code>240 × 240 px</code></td><td>1:1</td><td>Transparente (RGBA)</td><td>Ícones Lucide nativos OU <code>/images/icon-1..5.webp</code> (exibidos 48×48px)</td></tr>
      <tr><td><strong>Fotos das Fichas (WebApp/PDF)</strong></td><td>2/ficha</td><td><code>800 × 520 px</code> (mín. 600px)</td><td>4:3 / 16:10</td><td>Foto ou Diagrama</td><td><code>webapp/public/assets/fichas/&#123;ID&#125;_ok.webp</code> e <code>_defeito.webp</code></td></tr>
    </tbody>
  </table>

  <div class="asset-grid">
    <div class="asset-card">
      <h3>1. Mockup Principal do Hero (<code>hero-mockup.webp</code>)</h3>
      <div class="asset-preview"><img src="{hero_uri}" alt="Hero Mockup" /></div>
      <div class="pill-row">
        <span class="mini-pill">1000 × 1000 px (1:1)</span>
        <span class="mini-pill">Fundo Transparente</span>
        <span class="mini-pill warn">&lt; 120 KB .webp</span>
      </div>
      <p><strong>Diretriz para Designer/IA:</strong> Render 3D limpo flutuando sobre fundo transparente: smartphone em primeiro plano exibindo a tela do Web App (comparativo Verde OK vs Vermelho Defeito) + capa inclinada do Guia PDF atrás + selo curto de entrega digital. Exibido sobre fundo escuro/colorido (<code>primary</code>).</p>
    </div>

    <div class="asset-card">
      <h3>2. Composição Pacote Completo (<code>package-mockup.webp</code>)</h3>
      <div class="asset-preview"><img src="{pkg_uri}" alt="Package Mockup" /></div>
      <div class="pill-row">
        <span class="mini-pill">800 × 800 px (1:1)</span>
        <span class="mini-pill">Fundo Transparente</span>
        <span class="mini-pill warn">&lt; 120 KB .webp</span>
      </div>
      <p><strong>Diretriz para Designer/IA:</strong> Aparece no Bloco 7 ("Tudo o que você vai receber") e no card do Plano Completo (Bloco 9). Mostrar caixa/guia principal ao centro cercado em leque pelos 6 bônus e faixa de destaque. Também flutua sobre fundo colorido <code>primary</code>.</p>
    </div>

    <div class="asset-card">
      <h3>3. Cada Card do Carrossel (<strong>10 unidades</strong> • <code>ficha-01..10.webp</code>)</h3>
      <div class="asset-preview solid"><img src="{ficha1_uri}" alt="Exemplo Ficha 01" /></div>
      <div class="pill-row">
        <span class="mini-pill">900 × 1200 px (3:4)</span>
        <span class="mini-pill">Exatamente 10 Cards</span>
        <span class="mini-pill warn">Sem corte de texto</span>
      </div>
      <p><strong>Estrutura interna:</strong> Cabeçalho <code>primary</code> (Módulo + #ID) → Título → Bloco Verde <code>#10B981</code> (<code>ORIGINAL/OK</code> + seta com texto) → Bloco Vermelho <code>#EF4444</code> (<code>ALERTA/DEFEITO</code> + seta com texto) → Rodapé escuro com Teste 30s. <em>Dica: você pode gerar os 10 automaticamente rodando <code>npm run generate:carousel</code>!</em></p>
    </div>

    <div class="asset-card">
      <h3>4. Mockups dos 6 Bônus (<code>bonus-1..6.webp</code>)</h3>
      <div class="asset-preview"><img src="{bonus1_uri}" alt="Bonus 1 Mockup" /></div>
      <div class="pill-row">
        <span class="mini-pill">700 × 700 px (1:1)</span>
        <span class="mini-pill">6 arquivos individuais</span>
        <span class="mini-pill warn">Canto Sup. Direito Livre!</span>
      </div>
      <p><strong>Zona de Segurança Crítica:</strong> A página posiciona automaticamente o selo amarelo <code>BÔNUS #1</code>..<code>#6</code> no <strong>canto superior direito</strong> da área da imagem. Centralize o livro/tablet/mockup deixando 15% livres no canto superior direito.</p>
    </div>
  </div>

  <!-- SEÇÃO 4: RAIO-X DOS 12 BLOCOS -->
  <div class="page-break"></div>
  <div class="sec-title">
    <small>Seção 4 • Raio-X 1:1 da Página de Vendas</small>
    <h2>Todos os 12 Blocos e Todos os Campos Editáveis (<code>config/sales-page.json</code>)</h2>
  </div>
  <p class="lead">
    Abaixo estão os 12 blocos exatos na ordem em que aparecem na página, com a prévia visual real de cada bloco no template e a lista completa de cada variável JSON para substituição linha por linha sem alucinar seções extras.
  </p>

  {''.join(blocks_html)}

  <!-- SEÇÃO 5: CRO, PREÇOS, CHECKOUT & SEO -->
  <div class="page-break"></div>
  <div class="sec-title">
    <small>Seção 5 • Camada de Conversão (CRO), Preços &amp; Hotmart</small>
    <h2>3 Componentes Flutuantes de CRO, Tabela de Oferta (<code>offer.json</code>) e SEO</h2>
  </div>

  <div class="block-spec">
    <div class="block-head">
      <span class="block-badge">CRO 1</span>
      <h3>Popup de Upsell ao Clicar no Plano Básico (UpsellModal)</h3>
      <code class="sel-pill">sales-page.json -> upsellModal</code>
    </div>
    <p class="layout-desc"><strong>Comportamento:</strong> Quando o visitante clica no botão do Plano Básico, em vez de ir direto ao checkout básico, abre este modal oferecendo o <strong>Plano Completo com desconto</strong> (<code>prices.upsellComplete</code>) e um botão discreto embaixo para prosseguir apenas com o Básico.</p>
    {upsell_snap_html}
    {field_table(upsell_rows)}
  </div>

  <div class="block-spec">
    <div class="block-head">
      <span class="block-badge">CRO 2</span>
      <h3>Popup de Saída / Voltar no Celular (ExitOfferModal)</h3>
      <code class="sel-pill">sales-page.json -> exitOfferModal</code>
    </div>
    <p class="layout-desc"><strong>Comportamento:</strong> Arma 1x por sessão (<code>sessionStorage</code>) no botão Voltar do celular (<code>popstate</code>) e ao levar o mouse para fechar a aba no desktop (<code>mouseleave clientY &lt;= 0</code>). Bloqueado se o UpsellModal estiver aberto. Exibe cronômetro de 05:00 e oferta final (<code>prices.exitComplete</code>).</p>
    {field_table(exit_rows)}
  </div>

  <div class="block-spec">
    <div class="block-head">
      <span class="block-badge">CRO 3</span>
      <h3>Barra Flutuante de Atalho Inferior (ScrollOfferNudge)</h3>
      <code class="sel-pill">sales-page.json -> scrollNudge</code>
    </div>
    <p class="layout-desc"><strong>Comportamento:</strong> Aparece após o visitante passar pelo Carrossel (<code>#demo-carousel</code>), oculta-se automaticamente enquanto a seção de Preços (<code>#planos</code>) está visível na tela (<code>IntersectionObserver</code>) e reaparece abaixo dos planos com texto alternativo. Pode ser fechada no botão X.</p>
    {field_table(nudge_rows)}
  </div>

  <div class="block-spec">
    <div class="block-head">
      <span class="block-badge">OFERTA &amp; SEO</span>
      <h3>Preços, Regras dos Planos, Links Hotmart e Metadados (<code>offer.json</code> + <code>seo</code>)</h3>
      <code class="sel-pill">config/offer.json</code>
    </div>
    {field_table(offer_rows)}
  </div>

  <!-- SEÇÃO 6: ESTRUTURA DOS ENTREGÁVEIS -->
  <div class="page-break"></div>
  <div class="sec-title">
    <small>Seção 6 • Entregáveis do Comprador (Web App + PDF + CSV)</small>
    <h2>Campos de <code>config/deliverable.json</code> e Formato do <code>relatorio_coleta.csv</code></h2>
  </div>
  <p class="lead">
    O mesmo repositório gera o <strong>Web App Mobile-First</strong> (<code>webapp/</code>, com abas <em>Fichas</em>, <em>Checklist</em>, <em>Calculadora</em> e <em>Bônus</em> salvos em <code>localStorage</code>), o <strong>PDF Digital</strong> (<code>entregavel_final.pdf</code> em 148×260mm) e as <strong>10 fichas 3:4 do Carrossel</strong>.
  </p>

  <table class="spec-table">
    <thead><tr><th style="width:28%;">Chave em deliverable.json</th><th style="width:72%;">Finalidade e Estrutura</th></tr></thead>
    <tbody>
      <tr><td><code>productTitle</code> / <code>productSubtitle</code></td><td>Título e subtítulo exibidos no cabeçalho fixo do Web App e na capa do PDF.</td></tr>
      <tr><td><code>storageKey</code> / <code>currencySymbol</code></td><td>Chave única no <code>localStorage</code> (ex.: <code>produto_checklist_v1</code>) e símbolo monetário (<code>R$</code>).</td></tr>
      <tr><td><code>coverTag</code> / <code>quickStartSteps[4]</code></td><td>Etiqueta da capa do PDF e lista de 4 passos da página Guia Rápido (Página 2 do PDF).</td></tr>
      <tr><td><code>modules[]</code></td><td>Lista de módulos (<code>id</code>, <code>name</code>, <code>shortName</code>, <code>description</code>) — gera as pílulas de navegação e divisões do checklist.</td></tr>
      <tr><td><code>cards[]</code></td><td>Lista completa das fichas: <code>id</code>, <code>moduleId</code>, <code>slug</code>, <code>title</code>, <code>imageOk</code>, <code>imageDefect</code>, <code>arrowTextOk</code>, <code>arrowTextDefect</code>, <code>quickTest30s</code>, <code>severity</code>, <code>estimatedDiscountMin</code>, <code>estimatedDiscountMax</code> e <code>featuredForCarousel: true/false</code> (marque 10 como <code>true</code>).</td></tr>
      <tr><td><code>calculator</code></td><td><code>title</code>, <code>subtitle</code>, <code>askingPriceDefault</code> (valor inicial do simulador) e <code>negotiationTip</code>.</td></tr>
      <tr><td><code>bonuses[0..5]</code></td><td>Os 6 bônus interativos dentro do Web App e das páginas finais do PDF. O Bônus #6 suporta <code>editableTemplate</code> (texto editável e copiável com um toque).</td></tr>
    </tbody>
  </table>

  <div class="callout">
    <strong>Colunas esperadas no <code>relatorio_coleta.csv</code> (separado por <code>|</code>, <code>;</code> ou <code>,</code>) para importação automática:</strong><br/>
    <code>ID_Ficha</code> | <code>Modulo</code> | <code>Tema</code> | <code>Arquivo_OK</code> | <code>Arquivo_DEFEITO</code> | <code>O_Que_Destacar_Na_Seta_OK</code> | <code>O_Que_Destacar_Na_Seta_DEFEITO</code> | <code>Fonte_URL</code>.<br/>
    Ao rodar <code>node scripts/import-csv.mjs seu_banco.zip</code>, o sistema lê também notas como <code>TRIAGEM_TROCA.md</code>, converte todas as imagens para <code>.webp &lt; 120KB</code> e preserva <strong>exatamente</strong> os textos das setas em <code>config/deliverable.json</code>.
  </div>

  <!-- SEÇÃO 7: TODOS OS SCRIPTS -->
  <div class="page-break"></div>
  <div class="sec-title">
    <small>Seção 7 • Inventário Completo de Scripts</small>
    <h2>Scripts em Execução na Página + Scripts de Automação do Repositório</h2>
  </div>

  <p class="lead"><strong>Parte A — Scripts e Comportamentos Ativos na Página de Vendas (Front-end / HTML):</strong></p>
  <table class="spec-table compact">
    <thead><tr><th style="width:25%;">Script / Módulo</th><th style="width:27%;">Arquivo / Origem</th><th style="width:48%;">O que executa em produção</th></tr></thead>
    <tbody>
      <tr><td><strong>1. UTM Tracking (rrbfyutm)</strong></td><td><code>pagina-vendas/index.html</code> (injetado por <code>sync-config.mjs</code>)</td><td>Carrega <code>https://rrbfyutm.vercel.app/api/utm-script.js</code> para repassar UTMs aos links de checkout Hotmart sem sujar os links fixos.</td></tr>
      <tr><td><strong>2. Pixel de Conversão</strong></td><td><code>pagina-vendas/index.html</code> (ativado quando ID é preenchido)</td><td>Carrega <code>https://rrbfyutm.vercel.app/api/pixel.js?id=...</code> assim que <code>SEU_PIXEL_ID_AQUI</code> é substituído em <code>offer.json</code>.</td></tr>
      <tr><td><strong>3. SEO JSON-LD Google</strong></td><td><code>pagina-vendas/index.html</code> (<code>application/ld+json</code>)</td><td>Injeta automaticamente dois schemas estruturados sincronizados: <code>Product</code> (com preços dos 2 planos em BRL) e <code>FAQPage</code> (com as 6 perguntas).</td></tr>
      <tr><td><strong>4. Data Dinâmica do Topo</strong></td><td><code>AnnouncementBar.tsx</code></td><td>Formata a data local do visitante em tempo real via <code>Intl.DateTimeFormat("pt-BR")</code> ao lado da frase de oferta.</td></tr>
      <tr><td><strong>5. Timer Regressivo 15:00</strong></td><td><code>PainTimerSection.tsx</code></td><td>Contagem regressiva de 15 minutos em tempo real salva em <code>sessionStorage</code> (<code>pv_pain_timer_deadline_v1</code>) para não resetar ao rolar.</td></tr>
      <tr><td><strong>6. Marquee Duplo + Zoom</strong></td><td><code>CarouselSection.tsx</code> + <code>index.css</code></td><td>Anima as 2 fileiras de 5 fichas em direções opostas via CSS puro (<code>@keyframes pv-marquee</code>, pausa no hover, respeita <code>prefers-reduced-motion</code>) e abre modal zoom no clique.</td></tr>
      <tr><td><strong>7. Nudge Inteligente de Scroll</strong></td><td><code>ScrollOfferNudge.tsx</code></td><td>Usa <code>IntersectionObserver</code> + eventos de scroll para aparecer só entre o carrossel e o rodapé, escondendo-se quando <code>#planos</code> está visível.</td></tr>
      <tr><td><strong>8. Gatilho Upsell Básico</strong></td><td><code>PricingSection.tsx</code> + <code>UpsellModal.tsx</code></td><td>Intercepta o clique no Plano Básico e abre o modal com oferta do Completo por preço intermediário antes da decisão final.</td></tr>
      <tr><td><strong>9. Back-Redirect &amp; Exit-Intent</strong></td><td><code>ExitOfferModal.tsx</code></td><td>Empilha estado no histórico (<code>history.pushState</code> / <code>popstate</code> no mobile) + detecta saída pelo topo (<code>mouseleave clientY &lt;= 0</code> no desktop), abre 1x por sessão com timer 05:00.</td></tr>
    </tbody>
  </table>

  <p class="lead"><strong>Parte B — Scripts CLI de Automação do Repositório (<code>scripts/</code> e <code>npm run</code>):</strong></p>
  <table class="spec-table compact">
    <thead><tr><th style="width:25%;">Comando npm</th><th style="width:27%;">Arquivo Executor</th><th style="width:48%;">Função e Arquivos Afetados</th></tr></thead>
    <tbody>
      <tr><td><code>npm run sync</code></td><td><code>scripts/sync-config.mjs</code></td><td>Copia <code>config/*.json</code> para <code>pagina-vendas/src/config/</code> e <code>webapp/src/config/</code>, e regera os dois <code>index.html</code> com SEO, JSON-LD, fontes, favicon SVG e tracking.</td></tr>
      <tr><td><code>npm run optimize:images</code></td><td><code>scripts/optimize-images.py</code></td><td>Converte JPG/PNG/BMP/WEBP para <code>.webp</code> estritamente <code>&lt; 120KB</code> preservando transparência (Pillow). Uso: <code>optimize-images.py &lt;entrada&gt; &lt;saida&gt;</code>.</td></tr>
      <tr><td><code>npm run import:csv</code></td><td><code>scripts/import-csv.mjs</code></td><td>Extrai <code>.zip</code> de ativos, lê <code>relatorio_coleta.csv</code> e notas de triagem, otimiza todas as fotos em <code>webapp/public/assets/fichas/</code> e popula <code>config/deliverable.json</code>.</td></tr>
      <tr><td><code>npm run generate:demo-assets</code></td><td><code>scripts/generate-demo-assets.py</code></td><td>Gera mockups <code>.webp</code> transparentes (Hero, Pacote, 6 Bônus) e 20 diagramas técnicos de exemplo via Chromium + Pillow.</td></tr>
      <tr><td><code>npm run generate:carousel</code></td><td><code>scripts/generate-carousel.py</code></td><td>Renderiza as 10 fichas <code>900×1200</code> (3:4, <code>&lt; 120KB</code>) com bordas verde/vermelha e textos exatos das setas em <code>carrossel_pagina/</code> e <code>pagina-vendas/public/images/carousel/</code>.</td></tr>
      <tr><td><code>npm run generate:pdf</code></td><td><code>scripts/generate-pdf.py</code></td><td>Renderiza <code>entregavel_final.pdf</code> (148×260mm mobile) via Playwright e valida <code>naturalWidth &gt; 0</code> em todas as imagens embutidas.</td></tr>
      <tr><td><code>npm run generate:spec</code></td><td><code>scripts/generate-template-spec-pdf.py</code></td><td>Captura prévia ao vivo da página construída e gera este documento PDF (<code>ESPECIFICACAO_1A1_TEMPLATE_LOWTICKET.pdf</code>).</td></tr>
      <tr><td><code>npm run build:all</code></td><td>Vite + TypeScript</td><td>Roda <code>sync</code> + <code>tsc --noEmit &amp;&amp; vite build</code> em <code>pagina-vendas/</code> e <code>webapp/</code> gerando as pastas <code>dist/</code> para a Vercel.</td></tr>
      <tr><td><code>npm test</code></td><td><code>pagina-vendas/tests/validate.test.mjs</code></td><td>Valida os 4 slots de checkout, ausência de <code>utm_</code>/links antigos, regra de bônus só no Completo, JSON-LD, existência das imagens e limite <code>&lt; 120KB</code> em todas as <code>.webp</code>.</td></tr>
    </tbody>
  </table>

  <!-- SEÇÃO 8: PROMPT-MESTRE PARA OUTRA IA -->
  <div class="page-break"></div>
  <div class="sec-title">
    <small>Seção 8 • Prompt Pronto para Replicar com Outra IA ou Designer</small>
    <h2>Prompt-Mestre para Substituir Toda a Página e Gerar os Prompts de Imagens</h2>
  </div>
  <p class="lead">
    Copie o bloco abaixo e envie para outra IA junto com a descrição do seu novo produto. Ele força a outra IA a devolver todos os campos exatamente no formato 1:1 aceito pelo seu repositório sem quebrar nenhuma regra de conversão.
  </p>

  <pre class="prompt-box">{esc(master_prompt)}</pre>

</body>
</html>"""


def main():
    theme = load_json("theme.json")
    offer = load_json("offer.json")
    sales = load_json("sales-page.json")
    deliverable = load_json("deliverable.json")

    with sync_playwright() as p:
        snaps = capture_live_snapshots(p)
        html_doc = build_spec_html(theme, offer, sales, deliverable, snaps)

        browser = launch_browser(p)
        try:
            page = browser.new_page()
            page.set_content(html_doc, wait_until="load")
            broken = page.evaluate(
                "Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).length"
            )
            if broken:
                raise RuntimeError(f"Imagens quebradas encontradas no PDF de especificação: {broken}")
            img_count = page.evaluate("document.images.length")

            header_tpl = '<div style="font-size:7pt;color:#64748b;width:100%;padding:0 13mm;display:flex;justify-content:space-between;font-family:Inter,sans-serif;"><span>MANUAL 1:1 — TEMPLATE LOW-TICKET (rrblowticket/template-lowticket)</span><span>PÁGINA MODELO + DESIGN + SCRIPTS</span></div>'
            footer_tpl = '<div style="font-size:7pt;color:#64748b;width:100%;padding:0 13mm;display:flex;justify-content:space-between;font-family:Inter,sans-serif;"><span>Regra padrão: imagens .webp &lt; 120KB • 10 cards 3:4 no carrossel • 12 blocos + 3 CRO</span><span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>'

            page.pdf(
                path=str(PDF_OUT),
                format="A4",
                print_background=True,
                display_header_footer=True,
                header_template=header_tpl,
                footer_template=footer_tpl,
                margin={"top": "16mm", "bottom": "16mm", "left": "13mm", "right": "13mm"},
            )
            size_kb = PDF_OUT.stat().st_size / 1024
            print(f"OK {PDF_OUT.name} gerado com {img_count} imagens válidas -> {size_kb:.1f} KB")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
