"use client";

// Which rooms / room types are booked most over a chosen period.
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { IconBed } from "@tabler/icons-react";
import { apiClient } from "@/lib/api/client";
import { CURRENCY_LABEL, somNumber } from "@/lib/api/helpers";
import { usePanel } from "@/lib/panel-context";

type Row = {
  name: string;
  room_type: string;
  rooms: number;
  bookings: number;
  nights: number;
  occupancy_percent: number;
  revenue: string;
};
type Stats = { days: number; rooms: Row[]; room_types: Row[] };

const PERIODS = [
  { days: 30, label: "30 kun" },
  { days: 90, label: "3 oy" },
  { days: 365, label: "1 yil" },
];

export function RoomStatsSection() {
  const { hotelId } = usePanel();
  const [days, setDays] = useState(30);
  const [view, setView] = useState<"rooms" | "room_types">("rooms");
  const { data, isLoading } = useQuery({
    queryKey: ["room-stats", hotelId, days],
    queryFn: async () => (await apiClient.get<Stats>(`/reports/hotels/${hotelId}/reports/rooms/`, { params: { days } })).data,
  });

  const rows = data?.[view] ?? [];
  const best = rows.length > 1 && rows[0].bookings > 0 ? rows[0].name : null;
  const worst = rows.length > 1 ? rows[rows.length - 1].name : null;
  const tab = (active: boolean) =>
    `px-2.5 py-1 rounded text-xs font-semibold transition ${active ? "bg-stone-900 text-white" : "text-stone-600 hover:bg-stone-100"}`;

  return (
    <div className="bg-white rounded border border-stone-200 p-6 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <h3 className="font-serif font-bold text-stone-900 flex items-center gap-2">
          <IconBed className="w-4 h-4 text-amber-700" />
          Xonalar statistikasi
        </h3>
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex gap-1 p-0.5 rounded border border-stone-200">
            <button className={tab(view === "rooms")} onClick={() => setView("rooms")}>Xonalar</button>
            <button className={tab(view === "room_types")} onClick={() => setView("room_types")}>Xona turlari</button>
          </div>
          <div className="flex gap-1 p-0.5 rounded border border-stone-200">
            {PERIODS.map((p) => (
              <button key={p.days} className={tab(days === p.days)} onClick={() => setDays(p.days)}>
                {p.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {isLoading ? (
        <p className="text-sm text-stone-500 py-6 text-center">Yuklanmoqda...</p>
      ) : rows.length === 0 ? (
        <p className="text-sm text-stone-500 py-6 text-center">Hali xonalar qo&apos;shilmagan.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-stone-500 border-b border-stone-200">
                <th className="py-2 pr-3 font-semibold">{view === "rooms" ? "Xona" : "Xona turi"}</th>
                <th className="py-2 pr-3 font-semibold text-right">Bronlar</th>
                <th className="py-2 pr-3 font-semibold text-right">Band kechalar</th>
                <th className="py-2 pr-3 font-semibold w-40">Bandlik</th>
                <th className="py-2 font-semibold text-right">Tushum</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.name} className="border-b border-stone-100 last:border-0">
                  <td className="py-2 pr-3">
                    <div className="font-semibold text-stone-900 flex items-center gap-2">
                      {view === "rooms" ? `${r.name}-xona` : r.name}
                      {r.name === best && (
                        <span className="px-1.5 py-0.5 rounded bg-emerald-50 border border-emerald-200 text-emerald-800 text-[10px] font-bold">
                          eng ko&apos;p
                        </span>
                      )}
                      {r.name === worst && r.name !== best && (
                        <span className="px-1.5 py-0.5 rounded bg-stone-100 border border-stone-200 text-stone-600 text-[10px] font-bold">
                          eng kam
                        </span>
                      )}
                    </div>
                    <div className="text-[11px] text-stone-500">
                      {view === "rooms" ? r.room_type : `${r.rooms} ta xona`}
                    </div>
                  </td>
                  <td className="py-2 pr-3 text-right font-semibold text-stone-900">{r.bookings}</td>
                  <td className="py-2 pr-3 text-right text-stone-700">{r.nights}</td>
                  <td className="py-2 pr-3">
                    <div className="flex items-center gap-2">
                      <div className="flex-1 h-2 rounded-full bg-stone-100 overflow-hidden">
                        <div className="h-2 rounded-full bg-amber-600" style={{ width: `${Math.min(r.occupancy_percent, 100)}%` }} />
                      </div>
                      <span className="text-xs text-stone-700 w-11 text-right">{r.occupancy_percent}%</span>
                    </div>
                  </td>
                  <td className="py-2 text-right text-stone-900 whitespace-nowrap">
                    {somNumber(r.revenue)} <span className="text-[11px] text-stone-500">{CURRENCY_LABEL}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="text-[11px] text-stone-500 mt-3">
            Bronlar: shu davrda boshlangan bronlar. Tushum: shu davrdagi band kechalar qiymati (bekor qilinganlar hisobga olinmaydi).
          </p>
        </div>
      )}
    </div>
  );
}
