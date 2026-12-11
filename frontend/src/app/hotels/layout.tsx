import type { Metadata } from "next";

// Old panel links and hotel creation: never in search results
export const metadata: Metadata = { robots: { index: false, follow: false } };

export default function HotelsLayout({ children }: { children: React.ReactNode }) {
  return children;
}
