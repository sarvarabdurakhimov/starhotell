"use client";

import Link from "next/link";
import { useEffect, useRef } from "react";
import { usePathname } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import {
  IconAddressBook,
  IconArrowLeft,
  IconBed,
  IconCalendarCheck,
  IconCalendarMonth,
  IconChartBar,
  IconLayoutDashboard,
  IconSparkles,
  IconStar,
  IconUsers,
  IconToolsKitchen2,
} from "@tabler/icons-react";
import { apiClient } from "@/lib/api/client";
import { usePanel } from "@/lib/panel-context";
import { ROLE_LABEL, STAFF_PAGES, STAFF_ROLE_LABEL } from "@/lib/session";

// A short two-tone chime, made in the browser (no sound file). Browsers allow it once the page was clicked.
function playChime() {
  try {
    const Ctx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
    const ctx = new Ctx();
    [880, 1175].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      const start = ctx.currentTime + i * 0.18;
      osc.frequency.value = freq;
      gain.gain.setValueAtTime(0.0001, start);
      gain.gain.exponentialRampToValueAtTime(0.25, start + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.35);
      osc.connect(gain).connect(ctx.destination);
      osc.start(start);
      osc.stop(start + 0.4);
    });
    setTimeout(() => ctx.close(), 1000);
  } catch {
    // no audio: the number on the menu is still there
  }
}

export function DashboardSidebar() {
  const pathname = usePathname();
  const { role, base, staffRole, hotelId } = usePanel();

  // New room-service orders and guest requests nobody has taken yet: shown as a number on "Buyurtmalar"
  const hasOrders = role === "manager" || (role === "staff" && (STAFF_PAGES[staffRole || ""] || []).includes("orders"));
  const { data: pending } = useQuery({
    queryKey: ["orders-pending", hotelId],
    enabled: hasOrders && !!hotelId,
    refetchInterval: 15000,
    refetchIntervalInBackground: true,
    queryFn: async () =>
      (await apiClient.get<{ total: number }>(`/room-service/hotels/${hotelId}/pending/`)).data,
  });
  // Telegram booking requests and cancellation asks waiting for the owner / manager
  const canApprove = role === "owner" || role === "manager";
  const { data: waiting } = useQuery({
    queryKey: ["bookings-waiting", hotelId],
    enabled: canApprove && !!hotelId,
    refetchInterval: 15000,
    refetchIntervalInBackground: true,
    queryFn: async () =>
      (await apiClient.get<{ total: number }>(`/bookings/hotels/${hotelId}/bookings/waiting/`)).data,
  });
  const badges: Record<string, number> = {
    [`${base}/orders`]: pending?.total || 0,
    [`${base}/bookings`]: waiting?.total || 0,
  };

  // Chime when something new arrives (not on the first load, and not when a number goes down)
  const ordersNow = pending?.total;
  const bookingsNow = waiting?.total;
  const last = useRef<{ orders?: number; bookings?: number }>({});
  useEffect(() => {
    const prev = last.current;
    const grew =
      (ordersNow !== undefined && prev.orders !== undefined && ordersNow > prev.orders) ||
      (bookingsNow !== undefined && prev.bookings !== undefined && bookingsNow > prev.bookings);
    if (grew) playChime();
    last.current = { orders: ordersNow ?? prev.orders, bookings: bookingsNow ?? prev.bookings };
  }, [ordersNow, bookingsNow]);

  // Staff panel: only the pages this hotel role works with
  const STAFF_LINKS: Record<string, { label: string; icon: typeof IconBed }> = {
    calendar: { label: "Kalendar", icon: IconCalendarMonth },
    bookings: { label: "Bronlar", icon: IconCalendarCheck },
    rooms: { label: "Xonalar", icon: IconBed },
    guests: { label: "Mehmonlar", icon: IconUsers },
    housekeeping: { label: "Tozalash", icon: IconSparkles },
    orders: { label: "Buyurtmalar", icon: IconToolsKitchen2 },
  };

  const links =
    role === "staff"
      ? (STAFF_PAGES[staffRole || ""] || []).map((p) => ({ label: STAFF_LINKS[p].label, href: `${base}/${p}`, icon: STAFF_LINKS[p].icon }))
      : role === "manager"
      ? [
          { label: "Boshqaruv", href: base, icon: IconLayoutDashboard },
          { label: "Kalendar", href: `${base}/calendar`, icon: IconCalendarMonth },
          { label: "Xonalar", href: `${base}/rooms`, icon: IconBed },
          { label: "Bronlar", href: `${base}/bookings`, icon: IconCalendarCheck },
          { label: "Tozalash", href: `${base}/housekeeping`, icon: IconSparkles },
          { label: "Buyurtmalar", href: `${base}/orders`, icon: IconToolsKitchen2 },
          { label: "Mehmonlar", href: `${base}/guests`, icon: IconUsers },
          { label: "Sharhlar", href: `${base}/reviews`, icon: IconStar },
          { label: "Hisobotlar", href: `${base}/reports`, icon: IconChartBar },
        ]
      : [
          { label: "Boshqaruv", href: base, icon: IconLayoutDashboard },
          { label: "Kalendar", href: `${base}/calendar`, icon: IconCalendarMonth },
          { label: "Xonalar", href: `${base}/rooms`, icon: IconBed },
          { label: "Bronlar", href: `${base}/bookings`, icon: IconCalendarCheck },
          { label: "Mehmonlar", href: `${base}/guests`, icon: IconAddressBook },
          { label: "Sharhlar", href: `${base}/reviews`, icon: IconStar },
          { label: "Hisobotlar", href: `${base}/reports`, icon: IconChartBar },
        ];

  return (
    // Sticky under the 4rem top nav, so the menu stays put while the page scrolls
    <aside className="w-64 shrink-0 border-r border-stone-200 bg-stone-50 sticky top-16 self-start h-[calc(100vh-4rem)] overflow-y-auto p-4 flex flex-col justify-between">
      <nav className="space-y-1">
        <div className="px-3 py-2 text-[11px] font-bold uppercase tracking-wider text-stone-500">
          {role === "staff" ? STAFF_ROLE_LABEL[staffRole || ""] || ROLE_LABEL.staff : ROLE_LABEL[role]}
        </div>

        {links.map((link) => {
          const Icon = link.icon;
          const isActive = pathname === link.href;
          return (
            <Link
              key={link.label}
              href={link.href}
              className={`flex items-center gap-3 px-3 py-2.5 rounded text-sm font-medium transition ${
                isActive
                  ? "bg-stone-900 text-white font-semibold shadow-sm"
                  : "text-stone-700 hover:bg-stone-200/70 hover:text-stone-950"
              }`}
            >
              <Icon className={`w-4 h-4 ${isActive ? "text-amber-400" : "text-stone-500"}`} />
              <span>{link.label}</span>
              {badges[link.href] > 0 && (
                <span
                  title={link.href.endsWith("/bookings") ? "Javob kutayotgan bronlar" : "Yangi buyurtmalar"}
                  className="ml-auto min-w-5 h-5 px-1.5 rounded-full bg-rose-600 text-white text-[11px] font-bold leading-5 text-center animate-pulse"
                >
                  {badges[link.href] > 99 ? "99+" : badges[link.href]}
                </span>
              )}
            </Link>
          );
        })}
      </nav>

      {role !== "staff" && (
      <div className="pt-4 border-t border-stone-200">
        <Link
          href="/dashboard"
          className="text-xs text-stone-700 hover:text-stone-950 font-semibold flex items-center justify-center p-2 rounded bg-stone-200/60 hover:bg-stone-200 transition border border-stone-300"
        >
          <IconArrowLeft className="w-3.5 h-3.5 mr-1.5" /> Mehmonxonalar
        </Link>
      </div>
      )}
    </aside>
  );
}
