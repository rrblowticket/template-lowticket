import { useState } from "react";
import { Check } from "lucide-react";
import salesPage from "@/config/sales-page.json";
import {
  CHECKOUT_LINKS,
  OFFER_PRICES,
  bonusesIncludedByPlan,
  isExternalCheckoutUrl,
} from "@/lib/offer";

type PricingSectionProps = {
  onSelectBasic: () => void;
};

const PaymentBadges = () => (
  <div className="flex flex-wrap items-center justify-center gap-2 pt-3" aria-label="Formas de pagamento aceitas">
    <span className="rounded bg-white/95 px-2.5 py-1 text-[11px] font-black tracking-wide text-[#007D6E]">
      PIX
    </span>
    <span className="rounded bg-white/95 px-2.5 py-1 text-[11px] font-black tracking-wide text-[#1A1F71]">
      VISA
    </span>
    <span className="rounded bg-white/95 px-2.5 py-1 text-[11px] font-black tracking-wide text-[#EB001B]">
      MASTERCARD
    </span>
    <span className="rounded bg-white/95 px-2.5 py-1 text-[11px] font-black tracking-wide text-[#00A4E0]">
      ELO
    </span>
    <span className="rounded bg-white/95 px-2.5 py-1 text-[11px] font-black tracking-wide text-[#334155]">
      BOLETO
    </span>
  </div>
);

const PricingSection = ({ onSelectBasic }: PricingSectionProps) => {
  const { pricing } = salesPage;
  const [placeholderNotice, setPlaceholderNotice] = useState(false);

  const completeUrl = CHECKOUT_LINKS.complete;
  const completeIsExternal = isExternalCheckoutUrl(completeUrl);

  return (
    <section
      id="secao-9"
      className="w-full px-4 py-14 sm:py-20"
      style={{
        backgroundColor: "var(--pv-bg, #F4F4F4)",
        color: "var(--pv-text, #333333)",
        scrollMarginTop: "80px",
      }}
    >
      <div className="mx-auto" style={{ maxWidth: "var(--pv-container)" }}>
        <div id="planos" style={{ scrollMarginTop: "80px" }}>
          <div className="mb-10 space-y-4 text-center">
            <span
              className="inline-block rounded-full px-6 py-2.5 text-sm font-black uppercase tracking-wide text-[#111827] sm:text-base"
              style={{ backgroundColor: "var(--pv-accent, #FFAA00)" }}
            >
              {pricing.urgencyBadge}
            </span>

            <h2
              className="text-center text-[28px] leading-[1.1] tracking-[-0.02em] sm:text-[42px] lg:text-[50px]"
              style={{ fontFamily: "var(--pv-font-heading)", fontWeight: 900 }}
            >
              {pricing.title}
            </h2>

            <div className="mx-auto h-[3px] w-24 rounded-full bg-[#111827]" />
          </div>

          <div className="mx-auto grid max-w-5xl items-stretch gap-6 md:grid-cols-2">
            {/* PLANO BÁSICO */}
            <article
              data-plan="basic"
              data-bonuses-included={String(bonusesIncludedByPlan.basic)}
              className="flex flex-col gap-5 overflow-hidden bg-white p-6 text-[#111827] sm:p-8"
              style={{
                borderRadius: "var(--pv-radius, 18px)",
                border: "2px solid #111827",
              }}
            >
              <h3
                className="text-center text-3xl sm:text-4xl"
                style={{ fontFamily: "var(--pv-font-heading)", fontWeight: 900 }}
              >
                {pricing.basic.name}
              </h3>

              <p className="text-base font-bold">{pricing.basic.subtitle}</p>

              <ul className="divide-y divide-black/10">
                {pricing.basic.items.map((item) => (
                  <li key={item} className="flex items-start gap-3 py-3 text-base sm:text-lg">
                    <span
                      className="mt-1 flex h-5 w-5 shrink-0 items-center justify-center rounded-full"
                      style={{ backgroundColor: "var(--pv-cta-green, #39B574)" }}
                    >
                      <Check className="h-3.5 w-3.5 text-white" strokeWidth={3} aria-hidden="true" />
                    </span>
                    <span>{item}</span>
                  </li>
                ))}
              </ul>

              <div className="mt-auto pt-4 text-center">
                <p className="text-sm font-bold line-through opacity-75 sm:text-base" style={{ color: "#B45309" }}>
                  de {OFFER_PRICES.basicOriginal} por:
                </p>
                <p
                  className="mt-1 text-5xl sm:text-6xl"
                  style={{
                    fontFamily: "var(--pv-font-heading)",
                    fontWeight: 900,
                    color: "var(--pv-cta-green, #39B574)",
                  }}
                >
                  {OFFER_PRICES.basicCurrent}
                </p>
                <p className="mt-2 text-base opacity-80">{OFFER_PRICES.basicInstallments}</p>
                <p className="mt-1 text-sm font-semibold sm:text-base">
                  Você economiza <strong>{OFFER_PRICES.basicSavings}</strong>
                </p>
              </div>

              <button
                type="button"
                onClick={onSelectBasic}
                data-testid="plan-basic-cta"
                className="pv-cta-btn w-full"
              >
                {pricing.basic.ctaText}
              </button>
            </article>

            {/* PLANO COMPLETO */}
            <article
              data-plan="complete"
              data-bonuses-included={String(bonusesIncludedByPlan.complete)}
              className="flex flex-col gap-5 overflow-hidden p-6 text-white shadow-[0_22px_48px_rgba(0,91,150,0.3)] sm:p-8"
              style={{
                backgroundColor: "var(--pv-primary, #005B96)",
                borderRadius: "var(--pv-radius, 18px)",
                border: "2px solid #111827",
              }}
            >
              <div className="flex flex-wrap items-center justify-center gap-2">
                <span className="rounded-full bg-[#FFE08A] px-3.5 py-1 text-xs font-black uppercase text-[#111827]">
                  {pricing.complete.badgeTop}
                </span>
                <span
                  className="rounded-full px-3.5 py-1 text-xs font-black uppercase text-[#111827]"
                  style={{ backgroundColor: "var(--pv-accent, #FFAA00)" }}
                >
                  {pricing.complete.urgencyBadge}
                </span>
              </div>

              <h3
                className="text-center text-3xl text-white sm:text-4xl"
                style={{ fontFamily: "var(--pv-font-heading)", fontWeight: 900 }}
              >
                {pricing.complete.name}
              </h3>

              <img
                src={pricing.complete.mockupImage}
                alt={pricing.complete.mockupAlt}
                width={800}
                height={800}
                loading="lazy"
                className="mx-auto h-64 w-full object-contain sm:h-72"
              />

              <div
                className="rounded-full py-2.5 text-center text-sm font-black uppercase sm:text-base"
                style={{
                  backgroundColor: "rgba(57, 181, 116, 0.2)",
                  color: "#6EE7B7",
                }}
              >
                {pricing.complete.highlightPill}
              </div>

              <ul className="divide-y divide-white/15">
                {pricing.complete.items.map((item) => (
                  <li key={item} className="flex items-start gap-3 py-3 text-base sm:text-lg">
                    <span
                      className="mt-1 flex h-5 w-5 shrink-0 items-center justify-center rounded-full"
                      style={{ backgroundColor: "var(--pv-cta-green, #39B574)" }}
                    >
                      <Check className="h-3.5 w-3.5 text-white" strokeWidth={3} aria-hidden="true" />
                    </span>
                    <span className="text-white">{item}</span>
                  </li>
                ))}
              </ul>

              <div className="mt-auto pt-4 text-center">
                <p className="text-sm font-bold text-[#FFE08A] line-through sm:text-base">
                  de {OFFER_PRICES.completeOriginal} por:
                </p>
                <p
                  className="mt-1 text-5xl sm:text-6xl"
                  style={{
                    fontFamily: "var(--pv-font-heading)",
                    fontWeight: 900,
                    color: "#6EE7B7",
                  }}
                >
                  {OFFER_PRICES.completeCurrent}
                </p>
                <p className="mt-2 text-base text-white/85">{OFFER_PRICES.completeInstallments}</p>
                <p className="mt-1 text-sm font-semibold text-white sm:text-base">
                  Você economiza <strong>{OFFER_PRICES.completeSavings}</strong>
                </p>
              </div>

              <a
                href={completeIsExternal ? completeUrl : "#planos"}
                target={completeIsExternal ? "_blank" : undefined}
                rel={completeIsExternal ? "noopener noreferrer" : undefined}
                onClick={(event) => {
                  if (!completeIsExternal) {
                    event.preventDefault();
                    setPlaceholderNotice(true);
                  }
                }}
                data-checkout-slot="complete"
                data-testid="plan-complete-cta"
                className="pv-cta-btn w-full"
              >
                {pricing.complete.ctaText}
              </a>

              {placeholderNotice && !completeIsExternal && (
                <p className="rounded-lg bg-black/35 px-3 py-2 text-center text-xs font-semibold text-[#FFE08A]">
                  Placeholder ativo: configure <code>LINK_CHECKOUT_COMPLETO</code> em{" "}
                  <code>config/offer.json</code>.
                </p>
              )}

              <PaymentBadges />
            </article>
          </div>

          <div
            className="mx-auto mt-10 flex max-w-3xl items-start gap-4 rounded-[14px] p-6"
            style={{
              backgroundColor: "var(--pv-mint, #EFFBF2)",
              border: "1px solid var(--pv-mint-border, #BFE7CF)",
            }}
          >
            <span
              className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-lg font-black text-white"
              style={{ backgroundColor: "var(--pv-cta-green, #39B574)" }}
            >
              ✓
            </span>
            <div>
              <p className="text-base font-extrabold uppercase text-[#0F172A] sm:text-lg">
                {pricing.callout.title}
              </p>
              <p className="mt-1 text-base text-[#334155] sm:text-lg">
                {pricing.callout.description}
              </p>
            </div>
          </div>

          <p className="mt-6 text-center text-sm font-semibold text-[#334155] sm:text-base">
            🔒 {pricing.securityFooter}
          </p>
        </div>
      </div>
    </section>
  );
};

export default PricingSection;
