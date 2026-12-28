import { Suspense, lazy, useEffect, useRef, useState, type ReactNode } from "react";

/** The chart library is big, so it is loaded when the reader comes near the first chart. The first screen does not wait for it. */
export const Parts = lazy(() => import("./charts").then((m) => ({ default: m.Parts })));
export const Pair = lazy(() => import("./charts").then((m) => ({ default: m.Pair })));
export const Track = lazy(() => import("./charts").then((m) => ({ default: m.Track })));

/** Keeps the place of a chart, so that nothing on the page jumps */
export function Near({ height, children }: { height: number; children: ReactNode }) {
  const box = useRef<HTMLDivElement>(null);
  const [near, setNear] = useState(false);
  useEffect(() => {
    const watch = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setNear(true); watch.disconnect(); } }, { rootMargin: "60px" });
    watch.observe(box.current!);
    return () => watch.disconnect();
  }, []);
  return <div ref={box} style={{ minHeight: height }}>{near && <Suspense>{children}</Suspense>}</div>;
}
