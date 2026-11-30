"use client";

import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

export function PageTransitionProvider({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [displayChildren, setDisplayChildren] = useState(children);
  const [transitionStage, setTransitionStage] = useState<"fadeIn" | "fadeOut">("fadeIn");

  useEffect(() => {
    // Sahifa URL o'zgarganda sekin o'tish animatsiyasi
    setTransitionStage("fadeOut");
    const timeout = setTimeout(() => {
      setDisplayChildren(children);
      setTransitionStage("fadeIn");
    }, 280); // 280ms sekinlashtirish

    return () => clearTimeout(timeout);
  }, [pathname, children]);

  // Once the page has faded in, the wrapper carries no transform: a transformed ancestor would
  // make every "fixed" modal position itself inside the page (at its bottom) instead of the screen.
  return (
    <div
      className={`transition-all duration-500 ease-in-out ${
        transitionStage === "fadeIn" ? "opacity-100" : "opacity-0 translate-y-2"
      }`}
    >
      {displayChildren}
    </div>
  );
}
