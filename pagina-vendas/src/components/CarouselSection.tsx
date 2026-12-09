import { useState, useEffect } from "react";
import { X, ZoomIn } from "lucide-react";
import salesPage from "@/config/sales-page.json";

type CarouselItem = {
  image: string;
  alt: string;
};

const CarouselSection = () => {
  const { carousel } = salesPage;
  const items: CarouselItem[] = carousel.items;
  const rowA = items.slice(0, Math.ceil(items.length / 2));
  const rowB = items.slice(Math.ceil(items.length / 2));

  const [zoomed, setZoomed] = useState<CarouselItem | null>(null);

  useEffect(() => {
    if (!zoomed) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setZoomed(null);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [zoomed]);

  const renderTrack = (rowItems: CarouselItem[], trackClass: string, rowKey: string) => {
    const doubled = [...rowItems, ...rowItems];
    return (
      <div className="pv-marquee-wrap py-2">
        <div className={trackClass}>
          {doubled.map((item, idx) => (
            <div key={`${rowKey}-${idx}-${item.image}`} className="flex shrink-0 items-center px-2.5 sm:px-3">
              <button
                type="button"
                onClick={() => setZoomed(item)}
                className="group relative overflow-hidden rounded-xl border border-slate-200 bg-white shadow-[0_8px_24px_rgba(15,23,42,0.1)] transition-transform duration-300 hover:scale-[1.02] focus:outline-none focus:ring-2 focus:ring-sky-500"
                aria-label={`Ampliar ${item.alt}`}
              >
                <img
                  src={item.image}
                  alt={item.alt}
                  width={900}
                  height={1200}
                  loading="eager"
                  decoding="async"
                  draggable={false}
                  className="block h-[280px] w-auto object-contain sm:h-[400px]"
                />
                <span className="pointer-events-none absolute bottom-2 right-2 flex items-center gap-1 rounded-full bg-slate-900/80 px-2.5 py-1 text-[11px] font-bold text-white opacity-0 transition-opacity group-hover:opacity-100">
                  <ZoomIn className="h-3.5 w-3.5" aria-hidden="true" />
                  Ampliar
                </span>
              </button>
            </div>
          ))}
        </div>
      </div>
    );
  };

  return (
    <section
      id="demo-carousel"
      className="w-full overflow-hidden py-14 sm:py-20"
      style={{
        backgroundColor: "var(--pv-surface, #FFFFFF)",
        color: "var(--pv-text, #333333)",
        scrollMarginTop: "80px",
      }}
    >
      <div className="mx-auto mb-8 px-4 text-center" style={{ maxWidth: "var(--pv-container)" }}>
        <h2
          className="text-[28px] leading-[1.1] tracking-[-0.02em] sm:text-[42px] lg:text-[50px]"
          style={{ fontFamily: "var(--pv-font-heading)", fontWeight: 900 }}
        >
          {carousel.title}
        </h2>
        {carousel.subtitle && (
          <p className="mx-auto mt-3 max-w-2xl text-base leading-relaxed opacity-80 sm:text-lg">
            {carousel.subtitle}
          </p>
        )}
      </div>

      <div className="space-y-4">
        {renderTrack(rowA, "pv-marquee-track-right", "rowA")}
        {rowB.length > 0 && renderTrack(rowB, "pv-marquee-track-left", "rowB")}
      </div>

      {zoomed && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm"
          role="dialog"
          aria-modal="true"
          aria-label={zoomed.alt}
          onClick={() => setZoomed(null)}
        >
          <div
            className="lp-modal-enter relative max-h-[92dvh] max-w-lg overflow-hidden rounded-2xl bg-white p-2 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              type="button"
              onClick={() => setZoomed(null)}
              aria-label="Fechar prévia"
              className="absolute right-3 top-3 z-10 flex h-9 w-9 items-center justify-center rounded-full bg-slate-900/80 text-white hover:bg-slate-900"
            >
              <X className="h-5 w-5" aria-hidden="true" />
            </button>
            <img
              src={zoomed.image}
              alt={zoomed.alt}
              className="max-h-[85dvh] w-auto rounded-xl object-contain"
            />
          </div>
        </div>
      )}
    </section>
  );
};

export default CarouselSection;
