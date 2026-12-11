import type { Metadata } from "next";
import { PanelShell } from "@/components/layout/PanelShell";

// Private panel: never in search results
export const metadata: Metadata = { robots: { index: false, follow: false } };

export default function Layout({ children }: { children: React.ReactNode }) {
  return <PanelShell role="manager">{children}</PanelShell>;
}
