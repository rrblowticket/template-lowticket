import salesPage from "@/config/sales-page.json";

const BonusSection = () => {
  const { bonusSection } = salesPage;

  return (
    <section
      id="secao-7"
      className="w-full px-4 py-14 sm:py-20"
      style={{
        backgroundColor: "var(--pv-surface, #FFFFFF)",
        color: "var(--pv-text, #333333)",
        scrollMarginTop: "80px",
      }}
    >
      <div className="mx-auto" style={{ maxWidth: "var(--pv-container)" }}>
        <h2
          className="text-center text-[28px] leading-[1.1] tracking-[-0.02em] sm:text-[42px] lg:text-[50px]"
          style={{ fontFamily: "var(--pv-font-heading)", fontWeight: 900 }}
        >
          {bonusSection.title}
        </h2>

        <p className="mt-4 text-center text-xl font-bold italic opacity-90 sm:text-2xl">
          {bonusSection.subtitle}
        </p>

        <div className="mb-10 mt-5 text-center">
          <span
            className="inline-block rounded-full px-7 py-2.5 text-sm font-black uppercase tracking-wide text-[#111827] sm:text-base"
            style={{ backgroundColor: "var(--pv-accent, #FFAA00)" }}
          >
            {bonusSection.badge}
          </span>
        </div>

        <div className="mx-auto grid max-w-6xl gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {bonusSection.items.map((bonus) => (
            <article
              key={bonus.number}
              className="flex flex-col overflow-hidden rounded-[14px] border border-sky-200/80 shadow-[0_8px_22px_rgba(0,91,150,0.08)] transition-transform duration-300 hover:scale-[1.02]"
              style={{ backgroundColor: "var(--pv-bonus-card-bg, #E6F5FD)" }}
            >
              <div className="relative flex items-center justify-center bg-white/55 p-3">
                <img
                  src={bonus.image}
                  alt={`Bônus #${bonus.number}: ${bonus.title}`}
                  width={700}
                  height={700}
                  loading="lazy"
                  decoding="async"
                  className="h-56 w-full object-contain sm:h-64"
                />
                <span
                  className="absolute right-3 top-3 rounded-md px-3 py-1 text-xs font-extrabold sm:text-sm"
                  style={{
                    backgroundColor: "var(--pv-bonus-tag-bg, #FFE08A)",
                    color: "var(--pv-bonus-tag-text, #2D1107)",
                  }}
                >
                  BÔNUS #{bonus.number}
                </span>
              </div>

              <div className="flex flex-1 flex-col gap-3 p-5">
                <h3 className="text-lg font-black leading-tight text-[#0F172A] sm:text-xl">
                  {bonus.title}
                </h3>

                <p className="text-sm leading-relaxed text-[#334155] sm:text-base">
                  {bonus.description}
                </p>

                <div className="mt-auto flex justify-center pt-3">
                  <div
                    className="inline-flex items-center gap-1.5 rounded-full px-5 py-2 text-sm font-bold text-white"
                    style={{ backgroundColor: "var(--pv-bonus-value-bg, #1F1410)" }}
                  >
                    <span className="opacity-80">Valor:</span>
                    <s className="opacity-65">{bonus.value}</s>
                    <span className="font-extrabold text-[#FFE08A]">GRÁTIS</span>
                  </div>
                </div>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
};

export default BonusSection;
