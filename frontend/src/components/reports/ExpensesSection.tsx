"use client";

// Hotel expenses (salaries, utilities, repairs...): they go into the owner's profit figures.
// Owner's entries count at once; a manager's wait for the owner's approval. Records are never deleted, only reversed.
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { IconPlus } from "@tabler/icons-react";
import { apiClient } from "@/lib/api/client";
import { apiError, asList, money } from "@/lib/api/helpers";
import { usePanel } from "@/lib/panel-context";
import type { PaginatedResponse } from "@/types";

interface Expense {
  id: number;
  category: string;
  category_display: string;
  title: string;
  description: string;
  amount: string;
  expense_date: string;
  status: "pending_approval" | "approved" | "rejected" | "reversed";
  status_display: string;
  recorded_by_name?: string;
  reversal_reason?: string;
}

const CATEGORIES: { value: string; label: string }[] = [
  { value: "salaries", label: "Xodimlar maoshi" },
  { value: "utilities", label: "Kommunal xizmatlar (elektr, suv, gaz)" },
  { value: "maintenance", label: "Ta'mirlash va xizmat ko'rsatish" },
  { value: "supplies", label: "Mehmonxona va mehmonlar uchun buyumlar" },
  { value: "food_beverage", label: "Oziq-ovqat va ichimlik xaridi" },
  { value: "marketing", label: "Marketing va reklama" },
  { value: "taxes_licenses", label: "Soliqlar, ruxsatnomalar va litsenziyalar" },
  { value: "software", label: "Dasturlar va texnik xizmatlar" },
  { value: "other", label: "Boshqa xarajatlar" },
];

const STATUS_STYLE: Record<Expense["status"], string> = {
  approved: "bg-emerald-50 text-emerald-800 border-emerald-200",
  pending_approval: "bg-amber-50 text-amber-800 border-amber-200",
  rejected: "bg-stone-100 text-stone-600 border-stone-200",
  reversed: "bg-stone-100 text-stone-500 border-stone-200 line-through",
};

const today = () => new Date().toISOString().split("T")[0];
const emptyForm = () => ({ category: "utilities", title: "", amount: "", expense_date: today(), description: "" });

export function ExpensesSection() {
  const { hotelId, role } = usePanel();
  const isOwner = role === "owner";
  const qc = useQueryClient();
  const [adding, setAdding] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState<string | null>(null);
  const base = `/payments/hotels/${hotelId}/expenses/`;

  const { data: expenses = [], isLoading } = useQuery({
    queryKey: ["expenses", hotelId],
    queryFn: async () =>
      asList((await apiClient.get<PaginatedResponse<Expense>>(base, { params: { page_size: 100 } })).data),
  });
  const refresh = () => {
    setError(null);
    // the owner dashboard's profit figures change with expenses
    qc.invalidateQueries({ queryKey: ["expenses", hotelId] });
    qc.invalidateQueries({ queryKey: ["executive-report", hotelId] });
  };
  const onError = (e: unknown) => setError(apiError(e));

  const add = useMutation({
    mutationFn: () => apiClient.post(base, form),
    onSuccess: () => {
      setForm(emptyForm());
      setAdding(false);
      refresh();
    },
    onError,
  });
  const approve = useMutation({
    mutationFn: (id: number) => apiClient.post(`${base}${id}/approve/`),
    onSuccess: refresh,
    onError,
  });
  const reverse = useMutation({
    mutationFn: ({ id, reason }: { id: number; reason: string }) => apiClient.post(`${base}${id}/reverse/`, { reason }),
    onSuccess: refresh,
    onError,
  });

  const month = today().slice(0, 7);
  const monthTotal = expenses
    .filter((e) => e.status === "approved" && e.expense_date.startsWith(month))
    .reduce((s, e) => s + Number(e.amount), 0);
  const waiting = expenses.filter((e) => e.status === "pending_approval").length;
  const field = "w-full px-3 py-2 border border-stone-300 rounded focus:border-stone-900 outline-none text-sm bg-white";

  return (
    <section className="bg-white border border-stone-200 rounded p-5 shadow-sm space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-serif font-bold text-stone-900">Xarajatlar</h2>
          <p className="text-xs text-stone-500">
            Shu oy: <span className="font-mono font-bold text-stone-900">{money(monthTotal)}</span>
            {waiting > 0 && <span className="ml-2 text-amber-700 font-semibold">{waiting} ta tasdiq kutmoqda</span>}
          </p>
        </div>
        {!adding && (
          <button
            onClick={() => setAdding(true)}
            className="inline-flex items-center gap-1.5 px-3 py-2 bg-stone-900 hover:bg-stone-700 text-white rounded text-sm font-semibold transition"
          >
            <IconPlus className="w-4 h-4" /> Xarajat qo&apos;shish
          </button>
        )}
      </div>

      {adding && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            add.mutate();
          }}
          className="grid grid-cols-1 md:grid-cols-2 gap-3 p-4 rounded border border-stone-300 bg-stone-50"
        >
          <label className="space-y-1">
            <span className="text-xs font-bold text-stone-700">Nima uchun</span>
            <input
              required
              maxLength={255}
              value={form.title}
              placeholder="Masalan: Noyabr elektr to'lovi"
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              className={field}
            />
          </label>
          <label className="space-y-1">
            <span className="text-xs font-bold text-stone-700">Turi</span>
            <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className={field}>
              {CATEGORIES.map((c) => (
                <option key={c.value} value={c.value}>
                  {c.label}
                </option>
              ))}
            </select>
          </label>
          <label className="space-y-1">
            <span className="text-xs font-bold text-stone-700">Summa (so&apos;m)</span>
            <input
              type="number"
              required
              min={1}
              value={form.amount}
              onChange={(e) => setForm({ ...form, amount: e.target.value })}
              className={field}
            />
          </label>
          <label className="space-y-1">
            <span className="text-xs font-bold text-stone-700">Sana</span>
            <input
              type="date"
              required
              value={form.expense_date}
              max={today()}
              onChange={(e) => setForm({ ...form, expense_date: e.target.value })}
              className={field}
            />
          </label>
          <label className="space-y-1 md:col-span-2">
            <span className="text-xs font-bold text-stone-700">Izoh (ixtiyoriy)</span>
            <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className={field} />
          </label>
          {!isOwner && (
            <p className="md:col-span-2 text-[11px] text-stone-500">
              Menejer kiritgan xarajat boshliq tasdiqlagandan keyin hisobga kiradi.
            </p>
          )}
          <div className="md:col-span-2 flex justify-end gap-2">
            <button
              type="button"
              onClick={() => {
                setAdding(false);
                setError(null);
              }}
              className="px-4 py-2 text-sm font-semibold text-stone-600 hover:bg-stone-200 rounded transition"
            >
              Bekor
            </button>
            <button
              type="submit"
              disabled={add.isPending}
              className="px-4 py-2 text-sm font-semibold bg-stone-900 hover:bg-stone-700 text-white rounded disabled:opacity-50 transition"
            >
              Saqlash
            </button>
          </div>
        </form>
      )}

      {error && <div className="p-2 rounded bg-rose-50 border border-rose-200 text-rose-800 text-xs">{error}</div>}

      {isLoading ? (
        <p className="text-sm text-stone-500">Yuklanmoqda...</p>
      ) : expenses.length === 0 ? (
        <p className="text-sm text-stone-400">Hali xarajat kiritilmagan.</p>
      ) : (
        <div className="divide-y divide-stone-100 border border-stone-200 rounded">
          {expenses.map((e) => (
            <div
              key={e.id}
              className="flex flex-col md:flex-row md:items-center justify-between gap-2 p-3 hover:bg-stone-50 transition"
            >
              <div className="min-w-0">
                <div className="font-semibold text-sm text-stone-900 truncate">{e.title}</div>
                <div className="text-[11px] text-stone-500">
                  <span className="font-mono">{e.expense_date}</span> · {e.category_display}
                  {e.recorded_by_name ? ` · ${e.recorded_by_name}` : ""}
                  {e.status === "reversed" && e.reversal_reason ? ` · Sabab: ${e.reversal_reason}` : ""}
                </div>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <span className="font-mono font-bold text-sm text-stone-900">{money(e.amount)}</span>
                <span className={`px-2 py-0.5 rounded border text-[11px] font-semibold ${STATUS_STYLE[e.status]}`}>
                  {e.status_display}
                </span>
                {isOwner && e.status === "pending_approval" && (
                  <button
                    onClick={() => approve.mutate(e.id)}
                    disabled={approve.isPending}
                    className="px-2 py-1 text-xs font-semibold rounded bg-emerald-700 hover:bg-emerald-800 text-white transition disabled:opacity-50"
                  >
                    Tasdiqlash
                  </button>
                )}
                {isOwner && (e.status === "pending_approval" || e.status === "approved") && (
                  <button
                    onClick={() => {
                      const reason = prompt("Nega bekor qilinyapti?");
                      if (reason?.trim()) reverse.mutate({ id: e.id, reason: reason.trim() });
                    }}
                    className="px-2 py-1 text-xs font-semibold rounded border border-stone-300 text-stone-700 hover:bg-stone-100 hover:text-rose-700 transition"
                  >
                    Bekor qilish
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
