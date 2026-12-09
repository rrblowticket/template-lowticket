import { useEffect, useState } from "react";
import { ArrowRight, X } from "lucide-react";
import salesPage from "@/config/sales-page.json";
import { CHECKOUT_LINKS, OFFER_PRICES, isExternalCheckoutUrl } from "@/lib/offer";

type UpsellModalProps = {
  open: boolean;
  onClose: () => void;
};

const UpsellModal = ({ open, onClose }: UpsellModalProps) => {
  const { upsellModal } = salesPage;
  const [placeholderNotice, setPlaceholderNotice] = useState<string | null>(null);

  useEffect(() => {
    if (!open) {
      setPlaceholderNotice(null);
      return;
    }

    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") onClose();
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => {
      document.body.style.overflow = previousOverflow;
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [open, onClose]);

  if (!open) return null;

  const upsellUrl = CHECKOUT_LINKS.upsellComplete;
  const upsellIsExternal = isExternalCheckoutUrl(upsellUrl);
  const basicUrl = CHECKOUT_LINKS.basic;
  const basicIsExternal = isExternalCheckoutUrl(basicUrl);

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/75 p-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-labelledby="upsell-modal-title"
      data-testid="upsell-modal"
      onClick={onClose}
    >
      <div
        className="lp-modal-enter relative max-h-[92dvh] w-full max-w-[440px] overflow-y-auto rounded-2xl bg-white p-6 text-center text-[#0F172A] shadow-2xl sm:p-8"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          type="button"
          onClick={onClose}
          aria-label="Fechar oferta especial"
          data-testid="upsell-modal-close"
          className="absolute right-3.5 top-3.5 flex h-9 w-9 items-center justify-center rounded-full text-slate-500 transition-colors hover:bg-slate-100 hover:text-slate-900"
        >
          <X className="h-5 w-5" aria-hidden="true" />
        </button>

        <p className="px-9 text-xs font-black uppercase tracking-[0.1em] text-red-600">
          {upsellModal.eyebrow}
        </p>

        <h2
          id="upsell-modal-title"
          className="mt-2 text-2xl font-black leading-[1.12] tracking-[-0.02em] text-[#0F172A] sm:text-[28px]"
        >
          {upsellModal.titlePrefix} {OFFER_PRICES.upsellComplete}
        </h2>

        <p className="mt-3 text-sm leading-relaxed text-slate-600 sm:text-[15px]">
          {upsellModal.description}
        </p>

        <div className="mt-5 rounded-2xl border-2 border-[#39B574] bg-[#EFFBF2] p-5 text-center sm:p-6">
          <p className="text-[11px] font-black uppercase tracking-[0.08em] text-[#166534] sm:text-xs">
            {upsellModal.badge}
          </p>

          <div className="mt-1.5 text-4xl font-black leading-none text-[#0F172A] sm:text-[44px]">
            {OFFER_PRICES.upsellComplete}
          </div>

          <p className="mt-1.5 text-[13px] font-semibold text-[#166534] sm:text-sm">
            {upsellModal.sublabel}
          </p>

          <a
            href={upsellIsExternal ? upsellUrl : "#planos"}
            target={upsellIsExternal ? "_blank" : undefined}
            rel={upsellIsExternal ? "noopener noreferrer" : undefined}
            onClick={(event) => {
              if (!upsellIsExternal) {
                event.preventDefault();
                setPlaceholderNotice("LINK_CHECKOUT_UPSELL");
              }
            }}
            data-checkout-slot="upsellComplete"
            data-testid="upsell-accept-cta"
            className="pv-cta-btn mt-4 w-full text-[13px] sm:text-[15px]"
          >
            <span>
              {upsellModal.acceptCtaPrefix} {OFFER_PRICES.upsellComplete}
            </span>
            <ArrowRight className="h-4 w-4 shrink-0 sm:h-5 sm:w-5" aria-hidden="true" />
          </a>
        </div>

        <p className="mt-5 text-[13px] font-medium text-slate-600">{upsellModal.declineIntro}</p>

        <a
          href={basicIsExternal ? basicUrl : "#planos"}
          target={basicIsExternal ? "_blank" : undefined}
          rel={basicIsExternal ? "noopener noreferrer" : undefined}
          onClick={(event) => {
            if (!basicIsExternal) {
              event.preventDefault();
              setPlaceholderNotice("LINK_CHECKOUT_BASICO");
            }
          }}
          data-checkout-slot="basic"
          data-testid="upsell-decline-basic-cta"
          className="mt-2.5 flex min-h-[48px] w-full items-center justify-center rounded-xl border-2 border-slate-300 bg-white px-4 py-3 text-center text-xs font-black uppercase tracking-[0.03em] text-[#0F172A] transition-colors hover:border-slate-400 hover:bg-slate-50 sm:text-[13px]"
        >
          {upsellModal.declineCtaPrefix} {OFFER_PRICES.basicCurrent}
        </a>

        {placeholderNotice && (
          <p className="mt-3 rounded-lg bg-amber-50 px-3 py-2 text-xs font-semibold text-amber-900">
            Placeholder ativo: substitua <code>{placeholderNotice}</code> em{" "}
            <code>config/offer.json</code>.
          </p>
        )}
      </div>
    </div>
  );
};

export default UpsellModal;
