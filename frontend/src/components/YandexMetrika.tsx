"use client";

// Yandex Metrika (visit statistics) for the PUBLIC pages only. The panels show guests' names, phones and bills,
// so the counter is never started there and is stopped ("destruct") when someone logs in and moves to a panel.
// Session recording (Webvisor), click map and link tracking stay off for the same reason.
import { useEffect, useRef } from "react";
import { usePathname } from "next/navigation";

// The number is public (it is visible in the browser anyway). No statistics from local development.
const COUNTER_ID = process.env.NODE_ENV === "production" ? 115251272 : 0;
const PUBLIC_PAGES = ["/", "/login", "/register"];
const TAG_URL = "https://mc.yandex.ru/metrika/tag.js";

type Ym = { (...args: unknown[]): void; a?: unknown[][]; l?: number };
type YmWindow = Window & { ym?: Ym };

function loadYm(): Ym {
  const w = window as YmWindow;
  if (!w.ym) {
    // Yandex's own stub: calls wait in the queue until tag.js arrives
    const stub: Ym = (...args) => {
      (stub.a = stub.a || []).push(args);
    };
    stub.l = Date.now();
    w.ym = stub;
    const script = document.createElement("script");
    script.async = true;
    script.src = TAG_URL;
    document.head.appendChild(script);
  }
  return w.ym;
}

export function YandexMetrika() {
  const pathname = usePathname();
  const running = useRef(false);
  const isPublic = PUBLIC_PAGES.includes(pathname);

  useEffect(() => {
    if (!COUNTER_ID) return;
    if (!isPublic) {
      if (running.current) (window as YmWindow).ym?.(COUNTER_ID, "destruct");
      running.current = false;
    } else if (running.current) {
      loadYm()(COUNTER_ID, "hit", window.location.href); // pages change without a reload in this app
    } else {
      running.current = true; // "init" counts the current page itself
      loadYm()(COUNTER_ID, "init", { clickmap: false, trackLinks: false, accurateTrackBounce: true, webvisor: false });
    }
  }, [pathname, isPublic]);

  if (!COUNTER_ID || !isPublic) return null;
  return (
    <noscript>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={`https://mc.yandex.ru/watch/${COUNTER_ID}`} style={{ position: "absolute", left: "-9999px" }} alt="" />
    </noscript>
  );
}
