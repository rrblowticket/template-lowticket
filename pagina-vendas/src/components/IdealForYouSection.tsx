import { Check } from "lucide-react";
import salesPage from "@/config/sales-page.json";

const IdealForYouSection = () => {
  const { idealForYou } = salesPage;

  return (
    <section
      id="secao-5"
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
          {idealForYou.title}
        </h2>

        <div className="mx-auto mt-10 grid max-w-5xl gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {idealForYou.items.map((item) => (
            <div
              key={item.title}
              className="flex items-start gap-3 rounded-[14px] p-6 text-white shadow-[0_10px_24px_rgba(0,91,150,0.16)] transition-transform duration-300 hover:scale-[1.02]"
              style={{
                backgroundColor: "var(--pv-primary, #005B96)",
                border: "1px solid var(--pv-mint-border, #BFE7CF)",
              }}
            >
              <span
                className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full"
                style={{ backgroundColor: "var(--pv-cta-green, #39B574)" }}
              >
                <Check className="h-3.5 w-3.5 text-white" strokeWidth={3} aria-hidden="true" />
              </span>
              <div>
                <h3 className="mb-1.5 text-lg font-black uppercase leading-tight tracking-[-0.01em] sm:text-xl">
                  {item.title}
                </h3>
                <p className="text-sm leading-relaxed text-white/90 sm:text-base">
                  {item.description}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default IdealForYouSection;
