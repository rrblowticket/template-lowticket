import test from "node:test";
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const salesRoot = path.resolve(__dirname, "..");
const repoRoot = path.resolve(salesRoot, "..");

const offer = JSON.parse(readFileSync(path.join(repoRoot, "config", "offer.json"), "utf8"));
const salesPage = JSON.parse(readFileSync(path.join(repoRoot, "config", "sales-page.json"), "utf8"));
const html = readFileSync(path.join(salesRoot, "index.html"), "utf8");
const pricingSource = readFileSync(path.join(salesRoot, "src", "components", "PricingSection.tsx"), "utf8");

test("Checkout links have all 4 slots, no UTMs, and no leftover external store links", () => {
  assert.deepEqual(Object.keys(offer.checkoutLinks).sort(), [
    "basic",
    "complete",
    "exitComplete",
    "upsellComplete",
  ]);
  for (const url of Object.values(offer.checkoutLinks)) {
    assert.ok(!String(url).toLowerCase().includes("utm_"), `URL não deve conter utm_: ${url}`);
    assert.ok(!String(url).includes("cakto.com.br"), `URL antiga encontrada: ${url}`);
  }
});

test("Bonuses only included in Plano Completo and PricingSection respects it", () => {
  assert.equal(offer.bonusesIncludedByPlan.basic, false);
  assert.equal(offer.bonusesIncludedByPlan.complete, true);
  assert.ok(pricingSource.includes("bonusesIncludedByPlan.basic"));
  assert.ok(pricingSource.includes("bonusesIncludedByPlan.complete"));
});

test("index.html JSON-LD prices match config/offer.json", () => {
  const matches = [...html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)];
  assert.ok(matches.length >= 2, "Product and FAQPage JSON-LD blocks must exist");
  const productSchema = JSON.parse(matches[0][1]);
  const basicOffer = productSchema.offers.find((o) => o.name === salesPage.pricing.basic.name);
  const completeOffer = productSchema.offers.find((o) => o.name === salesPage.pricing.complete.name);
  assert.equal(basicOffer?.price, offer.prices.basicNumeric);
  assert.equal(completeOffer?.price, offer.prices.completeNumeric);
  assert.ok(!html.match(/utmify|fec7629e-53c3-421c-8f57-0f8fff9694e7/i));
});

test("All referenced images in sales-page.json exist and every .webp is strictly under 120KB", () => {
  const referenced = [
    salesPage.hero.mockupImage,
    salesPage.packageSection.mockupImage,
    salesPage.pricing.complete.mockupImage,
    ...salesPage.carousel.items.map((i) => i.image),
    ...salesPage.bonusSection.items.map((b) => b.image),
  ];

  for (const rel of referenced) {
    const abs = path.join(salesRoot, "public", rel.replace(/^\/+/, ""));
    assert.ok(existsSync(abs), `Imagem referenciada ausente: ${abs}`);
  }

  const checkDirWebp = (dir) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) {
        checkDirWebp(full);
      } else if (entry.name.toLowerCase().endsWith(".webp")) {
        const size = statSync(full).size;
        assert.ok(size < 120 * 1024, `${full} excedeu 120KB (${(size / 1024).toFixed(1)}KB)`);
      }
    }
  };

  checkDirWebp(path.join(salesRoot, "public", "images"));
  checkDirWebp(path.join(repoRoot, "carrossel_pagina"));
});

test("All 10 carousel cards exist in carrossel_pagina/ and pagina-vendas/public/images/carousel/", () => {
  for (let i = 1; i <= 10; i++) {
    const name = `ficha-${String(i).padStart(2, "0")}.webp`;
    assert.ok(existsSync(path.join(repoRoot, "carrossel_pagina", name)), `Faltando ${name} em carrossel_pagina/`);
    assert.ok(
      existsSync(path.join(salesRoot, "public", "images", "carousel", name)),
      `Faltando ${name} em pagina-vendas/public/images/carousel/`
    );
  }
});
