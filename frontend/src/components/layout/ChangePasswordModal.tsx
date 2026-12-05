"use client";

// Lets any panel user change their own password (current password required).
import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { IconX } from "@tabler/icons-react";
import { apiClient } from "@/lib/api/client";
import { apiError } from "@/lib/api/helpers";

export function ChangePasswordModal({ onClose }: { onClose: () => void }) {
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [repeat, setRepeat] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [done, setDone] = useState(false);

  const save = useMutation({
    mutationFn: () => apiClient.post("/auth/change-password/", { current_password: current, new_password: next }),
    onSuccess: () => {
      setError(null);
      setDone(true);
    },
    onError: (err) => setError(apiError(err)),
  });

  const field = "w-full px-3 py-2 border border-stone-300 rounded focus:border-stone-900 outline-none text-sm";
  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4" onClick={onClose}>
      <div className="bg-white rounded shadow-2xl w-full max-w-sm p-5 space-y-4" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between">
          <h2 className="font-serif font-bold text-lg text-stone-900">Parolni o&apos;zgartirish</h2>
          <button onClick={onClose} title="Yopish" aria-label="Yopish" className="p-1 rounded text-stone-500 hover:text-stone-900 hover:bg-stone-100 transition">
            <IconX className="w-4 h-4" />
          </button>
        </div>

        {done ? (
          <div className="space-y-4">
            <p className="p-3 rounded bg-emerald-50 border border-emerald-200 text-emerald-900 text-sm">
              Parol o&apos;zgartirildi. Keyingi safar yangi parol bilan kirasiz.
            </p>
            <button onClick={onClose} className="w-full py-2 bg-stone-900 hover:bg-stone-700 text-white rounded font-semibold text-sm transition">
              Yopish
            </button>
          </div>
        ) : (
          <form
            className="space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              if (next !== repeat) return setError("Yangi parollar bir xil emas.");
              if (next.length < 8) return setError("Yangi parol kamida 8 ta belgidan iborat bo'lishi kerak.");
              save.mutate();
            }}
          >
            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">Hozirgi parol</span>
              <input type="password" required autoComplete="current-password" value={current}
                onChange={(e) => setCurrent(e.target.value)} className={field} />
            </label>
            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">Yangi parol</span>
              <input type="password" required autoComplete="new-password" value={next}
                onChange={(e) => setNext(e.target.value)} className={field} />
            </label>
            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">Yangi parol (yana bir bor)</span>
              <input type="password" required autoComplete="new-password" value={repeat}
                onChange={(e) => setRepeat(e.target.value)} className={field} />
            </label>
            {error && <div className="p-2 rounded bg-rose-50 border border-rose-200 text-rose-800 text-xs">{error}</div>}
            <div className="flex justify-end gap-2 pt-1">
              <button type="button" onClick={onClose} className="px-4 py-2 text-sm font-semibold text-stone-600 hover:bg-stone-100 rounded transition">
                Bekor
              </button>
              <button type="submit" disabled={save.isPending}
                className="px-4 py-2 text-sm font-semibold bg-stone-900 hover:bg-stone-700 text-white rounded disabled:opacity-50 transition">
                {save.isPending ? "Saqlanmoqda..." : "Saqlash"}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
