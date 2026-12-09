import { useEffect, useState } from "react";
import salesPage from "@/config/sales-page.json";

const TIMER_KEY = "pv_pain_timer_deadline_v1";

const PainTimerSection = () => {
  const { painTimer } = salesPage;
  const totalSeconds = (painTimer.initialMinutes || 15) * 60;
  const [secondsLeft, setSecondsLeft] = useState(totalSeconds);

  useEffect(() => {
    const now = Date.now();
    let deadline = now + totalSeconds * 1000;
    try {
      const saved = window.sessionStorage.getItem(TIMER_KEY);
      if (saved) {
        const parsed = Number(saved);
        if (!Number.isNaN(parsed) && parsed > now) {
          deadline = parsed;
        } else {
          window.sessionStorage.setItem(TIMER_KEY, String(deadline));
        }
      } else {
        window.sessionStorage.setItem(TIMER_KEY, String(deadline));
      }
    } catch {
      // Ignore storage errors
    }

    const tick = () => {
      const diff = Math.max(0, Math.floor((deadline - Date.now()) / 1000));
      setSecondsLeft(diff);
    };
    tick();
    const id = window.setInterval(tick, 1000);
    return () => window.clearInterval(id);
  }, [totalSeconds]);

  const mins = String(Math.floor(secondsLeft / 60)).padStart(2, "0");
  const secs = String(secondsLeft % 60).padStart(2, "0");

  const scrollToPlans = () => {
    document.getElementById("planos")?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <section
      id="secao-4"
      className="w-full px-4 py-14 sm:py-20"
      style={{
        backgroundColor: "var(--pv-accent, #FFAA00)",
        color: "#111827",
        scrollMarginTop: "80px",
      }}
    >
      <div className="mx-auto max-w-3xl space-y-5 text-center">
        <h2
          className="text-[28px] leading-[1.1] tracking-[-0.02em] text-[#111827] sm:text-[42px] lg:text-[48px]"
          style={{ fontFamily: "var(--pv-font-heading)", fontWeight: 900 }}
        >
          {painTimer.title}
        </h2>

        <p className="text-lg font-bold text-[#1F2937] sm:text-xl lg:text-2xl">
          {painTimer.subtitle}
        </p>

        <div className="mx-auto inline-flex items-center justify-center gap-5 rounded-2xl bg-[#111827] px-8 py-4 text-white shadow-lg">
          <div className="text-center">
            <div className="text-4xl font-black tabular-nums text-[#FFE08A] sm:text-5xl">{mins}</div>
            <div className="text-[11px] font-bold uppercase tracking-wider text-white/75">Minutos</div>
          </div>
          <div className="text-4xl font-black tabular-nums text-white/60 sm:text-5xl">:</div>
          <div className="text-center">
            <div className="text-4xl font-black tabular-nums text-[#FFE08A] sm:text-5xl">{secs}</div>
            <div className="text-[11px] font-bold uppercase tracking-wider text-white/75">Segundos</div>
          </div>
        </div>

        <div className="pt-3">
          <button type="button" onClick={scrollToPlans} className="pv-cta-btn w-full max-w-md sm:w-auto">
            {painTimer.ctaText}
          </button>
        </div>
      </div>
    </section>
  );
};

export default PainTimerSection;
