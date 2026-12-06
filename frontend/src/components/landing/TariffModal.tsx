"use client";

// Landing page: "Tanlash" on a plan opens this. The client picks how they want to pay and leaves contacts;
// the StarHotel team calls back and sends the payment link (no merchant contract yet, so no money moves here).
import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { IconArrowLeft, IconBuildingBank, IconCircleCheck, IconX } from "@tabler/icons-react";
import { apiClient } from "@/lib/api/client";
import { apiError } from "@/lib/api/helpers";

export type PlanKey = "small" | "standard" | "network";

export const PLANS: Record<PlanKey, { name: string; price: string; rooms: string }> = {
  small: { name: "Kichik", price: "490 000", rooms: "20 tagacha xona" },
  standard: { name: "Standart", price: "1 200 000", rooms: "80 tagacha xona" },
  network: { name: "Tarmoq", price: "2 800 000", rooms: "Cheksiz xona va filiallar" },
};

// Brand names written out in their colours (no third-party logo files)
const METHODS: { key: string; name: string; hint: string; className: string }[] = [
  { key: "payme", name: "Payme", hint: "Payme ilovasi yoki karta", className: "text-[#00a8a8]" },
  { key: "click", name: "Click", hint: "Click ilovasi yoki karta", className: "text-[#0073e6]" },
  { key: "paynet", name: "Paynet", hint: "Paynet ilovasi yoki shoxobcha", className: "text-[#1a9f3c]" },
  { key: "uzum", name: "Uzum Bank", hint: "Uzum Bank ilovasi", className: "text-[#7000ff]" },
  { key: "transfer", name: "Bank o'tkazmasi", hint: "Hisob raqamga, korxonalar uchun", className: "text-stone-800" },
];

export function TariffModal({ plan, onClose }: { plan: PlanKey; onClose: () => void }) {
  const [method, setMethod] = useState<string | null>(null);
  const [form, setForm] = useState({ name: "", phone: "+998 ", hotel_name: "", city: "", note: "" });
  const [error, setError] = useState<string | null>(null);
  const p = PLANS[plan];
  const chosen = METHODS.find((m) => m.key === method);

  const send = useMutation({
    mutationFn: () => apiClient.post("/sales/requests/", { plan, payment_method: method, ...form }),
    onSuccess: () => setError(null),
    onError: (e) => setError(apiError(e, "Yuborib bo'lmadi. Birozdan keyin qayta urinib ko'ring.")),
  });

  const field = "w-full px-3 py-2 border border-stone-300 rounded focus:border-stone-900 outline-none text-sm";
  return (
    <div className="fixed inset-0 z-[60] bg-black/60 flex items-center justify-center p-4" onClick={onClose}>
      <div className="bg-white rounded shadow-2xl w-full max-w-md max-h-[90vh] overflow-y-auto" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-start justify-between gap-3 p-5 border-b border-stone-200">
          <div>
            <div className="text-xs text-stone-500">Tanlangan tarif</div>
            <h2 className="font-serif font-bold text-lg text-stone-900">
              {p.name} <span className="font-sans text-sm font-semibold text-stone-600">· {p.price} so&apos;m / oy</span>
            </h2>
            <div className="text-xs text-stone-500">{p.rooms}</div>
          </div>
          <button onClick={onClose} title="Yopish" aria-label="Yopish" className="p-1 rounded text-stone-500 hover:text-stone-900 hover:bg-stone-100 transition">
            <IconX className="w-5 h-5" />
          </button>
        </div>

        {send.isSuccess ? (
          <div className="p-6 text-center space-y-3">
            <IconCircleCheck className="w-12 h-12 text-emerald-600 mx-auto" />
            <h3 className="font-serif font-bold text-lg text-stone-900">Arizangiz qabul qilindi</h3>
            <p className="text-sm text-stone-600">
              Tez orada <b>{form.phone}</b> raqamiga qo&apos;ng&apos;iroq qilamiz va <b>{chosen?.name}</b> orqali to&apos;lov
              havolasini yuboramiz. To&apos;lovdan keyin mehmonxonangizni tizimga ulab beramiz.
            </p>
            <button onClick={onClose} className="mt-2 px-5 py-2 bg-stone-900 hover:bg-stone-700 text-white rounded text-sm font-semibold transition">
              Yopish
            </button>
          </div>
        ) : !method ? (
          <div className="p-5 space-y-3">
            <p className="text-sm font-semibold text-stone-800">To&apos;lov usulini tanlang</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              {METHODS.map((m) => (
                <button
                  key={m.key}
                  onClick={() => setMethod(m.key)}
                  className="text-left p-3 rounded border border-stone-300 hover:border-stone-900 hover:shadow-md hover:-translate-y-0.5 transition bg-white"
                >
                  <div className={`font-bold text-base flex items-center gap-1.5 ${m.className}`}>
                    {m.key === "transfer" && <IconBuildingBank className="w-4 h-4" />}
                    {m.name}
                  </div>
                  <div className="text-[11px] text-stone-500">{m.hint}</div>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <form
            className="p-5 space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              send.mutate();
            }}
          >
            <button
              type="button"
              onClick={() => setMethod(null)}
              className="inline-flex items-center gap-1 text-xs font-semibold text-stone-600 hover:text-stone-900 transition"
            >
              <IconArrowLeft className="w-3.5 h-3.5" /> To&apos;lov usuli: <span className={chosen?.className}>{chosen?.name}</span>
            </button>
            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">Ismingiz</span>
              <input required maxLength={120} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className={field} />
            </label>
            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">Telefon</span>
              <input required type="tel" maxLength={32} value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} className={field} />
            </label>
            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">Mehmonxona nomi</span>
              <input required maxLength={200} value={form.hotel_name} onChange={(e) => setForm({ ...form, hotel_name: e.target.value })} className={field} />
            </label>
            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">Shahar</span>
              <input maxLength={100} value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} className={field} />
            </label>
            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">Izoh (ixtiyoriy)</span>
              <textarea rows={2} maxLength={1000} value={form.note} onChange={(e) => setForm({ ...form, note: e.target.value })} className={field} />
            </label>
            {error && <div className="p-2 rounded bg-rose-50 border border-rose-200 text-rose-800 text-xs">{error}</div>}
            <button
              type="submit"
              disabled={send.isPending}
              className="w-full py-2.5 bg-stone-900 hover:bg-stone-700 text-white rounded text-sm font-bold disabled:opacity-50 transition"
            >
              {send.isPending ? "Yuborilmoqda..." : "Ariza yuborish"}
            </button>
            <p className="text-[11px] text-stone-500 text-center">Hozir pul yechilmaydi. To&apos;lov havolasini qo&apos;ng&apos;iroqdan keyin yuboramiz.</p>
          </form>
        )}
      </div>
    </div>
  );
}
