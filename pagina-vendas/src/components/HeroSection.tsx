import { Check } from "lucide-react";
import salesPage from "@/config/sales-page.json";

const HeroSection = () => {
  const { hero } = salesPage;

  const scrollToPlans = () => {
    document.getElementById("planos")?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <section
      id="secao-1"
      className="w-full px-4 pb-14 pt-10 sm:py-16 lg:py-20"
      style={{
        backgroundColor: "var(--pv-primary, #005B96)",
        color: "var(--pv-primary-text, #FFFFFF)",
        scrollMarginTop: "80px",
      }}
    >
      <div className="mx-auto max-w-3xl text-center">
        <span
          className="mb-5 inline-block rounded-full px-5 py-2 text-xs font-extrabold sm:text-sm"
          style={{
            backgroundColor: "var(--pv-hero-pill-bg, #FCE9D8)",
            color: "var(--pv-hero-pill-text, #3A1B09)",
          }}
        >
          {hero.badge}
        </span>

        <h1
          className="text-[28px] leading-[1.06] tracking-[-0.02em] text-white sm:text-[46px] lg:text-[56px]"
          style={{
            fontFamily: "var(--pv-font-heading)",
            fontWeight: 900,
          }}
        >
          {hero.headline}
        </h1>

        <p
          className="mx-auto mt-4 max-w-2xl text-[17px] font-medium leading-[1.42] sm:text-[21px] lg:text-[23px]"
          style={{ color: "rgba(255, 255, 255, 0.92)" }}
        >
          {hero.subheadline}
        </p>

        <div className="my-5 flex justify-center">
          <img
            src={hero.mockupImage}
            alt={hero.mockupAlt}
            width={1000}
            height={1000}
            loading="eager"
            fetchPriority="high"
            decoding="sync"
            className="mx-auto max-h-[380px] w-auto object-contain drop-shadow-[0_20px_35px_rgba(0,0,0,0.35)] sm:max-h-[480px]"
          />
        </div>

        <p
          className="mx-auto mt-2 max-w-2xl text-base leading-relaxed sm:text-lg"
          style={{ color: "rgba(255, 255, 255, 0.95)" }}
        >
          {hero.paragraph}
        </p>

        <div className="mt-7 flex justify-center">
          <ul className="inline-block space-y-2.5 text-left">
            {hero.checklist.map((item) => (
              <li
                key={item}
                className="flex items-start gap-3 text-base font-semibold sm:text-lg"
                style={{ color: "var(--pv-hero-list, #FFE08A)" }}
              >
                <span
                  className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full"
                  style={{ backgroundColor: "var(--pv-cta-green, #39B574)" }}
                >
                  <Check className="h-3.5 w-3.5 text-white" strokeWidth={3} aria-hidden="true" />
                </span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="mt-8">
          <button
            type="button"
            onClick={scrollToPlans}
            className="pv-cta-btn w-full max-w-md sm:w-auto"
          >
            {hero.ctaText}
          </button>
        </div>

        <p className="mt-4 text-sm font-medium text-white/85 sm:text-base">{hero.ctaSubtext}</p>
      </div>
    </section>
  );
};

export default HeroSection;
