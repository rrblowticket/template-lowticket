import { useEffect, useRef, useState } from "react";
import { ArrowRight, Clock, X } from "lucide-react";
import salesPage from "@/config/sales-page.json";
import { CHECKOUT_LINKS, OFFER_PRICES, isExternalCheckoutUrl } from "@/lib/offer";

type ExitOfferModalProps = {
  open: boolean;
  blocked: boolean;
  onOpen: () => void;
  onClose: () => void;
};

const SESSION_KEY = "pv_exit_offer_shown_v1";

function hasShownInSession(): boolean {
  try {
    return window.sessionStorage.getItem(SESSION_KEY) === "1";
  } catch {
    return false;
  }
}

function markShownInSession(): void {
  try {
    window.sessionStorage.setItem(SESSION_KEY, "1");
  } catch {
    // Ignore storage errors
  }
}

const ExitOfferModal = ({ open, blocked, onOpen, onClose }: ExitOfferModalProps) => {
  const { exitOfferModal } = salesPage;
  const initialSeconds = exitOfferModal.initialSeconds || 300;
  const [secondsLeft, setSecondsLeft] = useState(initialSeconds);
  const [placeholderNotice, setPlaceholderNotice] = useState(false);

  const backGuardArmedRef = useRef(false);
  const openRef = useRef(open);
  const blockedRef = useRef(blocked);

  useEffect(() => {
    openRef.current = open;
  }, [open]);

  useEffect(() => {
    blockedRef.current = blocked;
  }, [blocked]);

  useEffect(() => {
    const armBackGuard = () => {
      if (backGuardArmedRef.current || hasShownInSession()) return;
      try {
        if (window.history.state?.pvBackGuard !== true) {
          window.history.pushState({ pvBackGuard: true }, "", window.location.href);
        }
        backGuardArmedRef.current = true;
      } catch {
        // Ignore history push errors
      }
    };

    armBackGuard();

    const handleFirstInteraction = () => armBackGuard();

    const handlePopState = () => {
      if (hasShownInSession() || blockedRef.current || openRef.current) return;
      markShownInSession();
      onOpen();
    };

    const handleMouseLeave = (event: MouseEvent) => {
      if (event.clientY > 0) return;
      if (hasShownInSession() || blockedRef.current || openRef.current) return;
      markShownInSession();
      onOpen();
    };

    window.addEventListener("touchstart", handleFirstInteraction, { passive: true, once: true });
    window.addEventListener("pointerdown", handleFirstInteraction, { passive: true, once: true });
    window.addEventListener("popstate", handlePopState);
    document.documentElement.addEventListener("mouseleave", handleMouseLeave);

    return () => {
      window.removeEventListener("touchstart", handleFirstInteraction);
      window.removeEventListener("pointerdown", handleFirstInteraction);
      window.removeEventListener("popstate", handlePopState);
      document.documentElement.removeEventListener("mouseleave", handleMouseLeave);
    };
  }, [onOpen]);

  useEffect(() => {
    if (!open) {
      setPlaceholderNotice(false);
      return;
    }

    setSecondsLeft(initialSeconds);
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    const timerId = window.setInterval(() => {
      setSecondsLeft((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") onClose();
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => {
      window.clearInterval(timerId);
      document.body.style.overflow = previousOverflow;
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [open, onClose, initialSeconds]);

  if (!open) return null;

  const mins = String(Math.floor(secondsLeft / 60)).padStart(2, "0");
  const secs = String(secondsLeft % 60).padStart(2, "0");

  const exitUrl = CHECKOUT_LINKS.exitComplete;
  const exitIsExternal = isExternalCheckoutUrl(exitUrl);

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/75 p-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-labelledby="exit-modal-title"
      data-testid="exit-offer-modal"
      onClick={onClose}
    >
      <div
        className="lp-modal-enter relative max-h-[92dvh] w-full max-w-[440px] overflow-y-auto rounded-2xl bg-white p-6 text-center text-[#0F172A] shadow-2xl sm:p-8"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          type="button"
          onClick={onClose}
          aria-label="Fechar oferta de saída"
          data-testid="exit-modal-close"
          className="absolute right-3.5 top-3.5 flex h-9 w-9 items-center justify-center rounded-full text-slate-500 transition-colors hover:bg-slate-100 hover:text-slate-900"
        >
          <X className="h-5 w-5" aria-hidden="true" />
        </button>

        <p className="px-9 text-xs font-black uppercase tracking-[0.1em] text-red-600">
          {exitOfferModal.eyebrow}
        </p>

        <h2
          id="exit-modal-title"
          className="mt-2 text-2xl font-black leading-[1.12] tracking-[-0.02em] text-[#0F172A] sm:text-[26px]"
        >
          {exitOfferModal.title}
        </h2>

        <p className="mt-3 text-sm leading-relaxed text-slate-600 sm:text-[15px]">
          {exitOfferModal.description}
        </p>

        <div className="mt-4 inline-flex items-center gap-2 rounded-full bg-red-50 px-4 py-1.5 text-xs font-extrabold text-red-700">
          <Clock className="h-4 w-4" aria-hidden="true" />
          <span>
            {exitOfferModal.timerLabel} {mins}:{secs}
          </span>
        </div>

        <div className="mt-5 rounded-2xl border-2 border-[#39B574] bg-[#EFFBF2] p-5 text-center sm:p-6">
          <div className="text-4xl font-black leading-none text-[#0F172A] sm:text-[44px]">
            {OFFER_PRICES.exitComplete}
          </div>

          <p className="mt-2 text-xs font-semibold text-[#166534] sm:text-[13px]">
            {exitOfferModal.sublabel}
          </p>

          <a
            href={exitIsExternal ? exitUrl : "#planos"}
            target={exitIsExternal ? "_blank" : undefined}
            rel={exitIsExternal ? "noopener noreferrer" : undefined}
            onClick={(event) => {
              if (!exitIsExternal) {
                event.preventDefault();
                setPlaceholderNotice(true);
              }
            }}
            data-checkout-slot="exitComplete"
            data-testid="exit-accept-cta"
            className="pv-cta-btn mt-4 w-full text-[13px] sm:text-[15px]"
          >
            <span>
              {exitOfferModal.ctaPrefix} {OFFER_PRICES.exitComplete}
            </span>
            <ArrowRight className="h-4 w-4 shrink-0 sm:h-5 sm:w-5" aria-hidden="true" />
          </a>
        </div>

        {placeholderNotice && !exitIsExternal && (
          <p className="mt-3 rounded-lg bg-amber-50 px-3 py-2 text-xs font-semibold text-amber-900">
            Placeholder ativo: substitua <code>LINK_CHECKOUT_EXIT</code> em{" "}
            <code>config/offer.json</code>.
          </p>
        )}

        <button
          type="button"
          onClick={onClose}
          className="mt-4 inline-block text-[13px] font-semibold text-slate-500 underline underline-offset-4 hover:text-slate-900"
        >
          {exitOfferModal.dismissText}
        </button>
      </div>
    </div>
  );
};

export default ExitOfferModal;
