"use client";

// Occupancy over the last 30 nights: one bar per night, height = share of rooms occupied.
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { IconChartBar } from "@tabler/icons-react";
import { apiClient } from "@/lib/api/client";
import { usePanel } from "@/lib/panel-context";

type Trend = {
  total_rooms: number;
  average_percent: number;
  days: { date: string; occupied: number; percent: number }[];
};

const MONTHS = ["yan", "fev", "mar", "apr", "may", "iyun", "iyul", "avg", "sen", "okt", "noy", "dek"];
const label = (iso: string) => {
  const [, m, d] = iso.split("-").map(Number);
  return `${d}-${MONTHS[m - 1]}`;
};

export function OccupancyChart() {
  const { hotelId } = usePanel();
  const [hover, setHover] = useState<number | null>(null);
  const { data, isLoading } = useQuery({
    queryKey: ["occupancy-trend", hotelId],
    queryFn: async () =>
      (await apiClient.get<Trend>(`/reports/hotels/${hotelId}/reports/occupancy/trend/`, { params: { days: 30 } })).data,
  });

  const days = data?.days ?? [];
  const shown = hover != null ? days[hover] : null;

  return (
    <div className="bg-white rounded border border-stone-200 p-6 shadow-sm">
      <div className="flex flex-wrap items-baseline justify-between gap-2 mb-4">
        <h3 className="font-serif font-bold text-stone-900 flex items-center gap-2">
          <IconChartBar className="w-4 h-4 text-amber-700" />
          Bandlik, oxirgi 30 kun
        </h3>
        <div className="text-xs text-stone-600 min-h-4">
          {shown ? (
            <>
              <b className="text-stone-900">{label(shown.date)}</b>: {shown.occupied} / {data?.total_rooms} xona ·{" "}
              <b className="text-stone-900">{shown.percent}%</b>
            </>
          ) : (
            data && (
              <>
                O&apos;rtacha: <b className="text-stone-900">{data.average_percent}%</b>
              </>
            )
          )}
        </div>
      </div>

      {isLoading ? (
        <div className="h-40 flex items-center justify-center text-sm text-stone-500">Yuklanmoqda...</div>
      ) : !data?.total_rooms ? (
        <div className="h-40 flex items-center justify-center text-sm text-stone-500">Hali xonalar qo&apos;shilmagan.</div>
      ) : (
        <div className="flex gap-2">
          {/* y axis: 0 / 50 / 100% */}
          <div className="flex flex-col justify-between h-40 text-[10px] text-stone-400 text-right w-8 shrink-0">
            <span>100%</span>
            <span>50%</span>
            <span>0%</span>
          </div>
          <div className="flex-1 min-w-0">
            <div className="relative h-40 border-b border-stone-300" onMouseLeave={() => setHover(null)}>
              <div className="absolute inset-x-0 top-0 border-t border-dashed border-stone-200" />
              <div className="absolute inset-x-0 top-1/2 border-t border-dashed border-stone-200" />
              <div className="absolute inset-0 flex items-end gap-[2px]">
                {days.map((d, i) => (
                  <div
                    key={d.date}
                    className="flex-1 h-full flex items-end cursor-default"
                    onMouseEnter={() => setHover(i)}
                    aria-label={`${label(d.date)}: ${d.percent}%`}
                  >
                    <div
                      className={`w-full rounded-t-[4px] transition-colors ${hover === i ? "bg-amber-800" : "bg-amber-600"}`}
                      style={{ height: `${Math.max(d.percent, d.occupied ? 2 : 0)}%` }}
                    />
                  </div>
                ))}
              </div>
            </div>
            <div className="flex justify-between text-[10px] text-stone-400 mt-1">
              <span>{days[0] && label(days[0].date)}</span>
              <span>{days[14] && label(days[14].date)}</span>
              <span>bugun</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
