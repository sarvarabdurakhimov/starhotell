"use client";

// Owner only: connect the hotel's Telegram bot and the managers' chat (booking alerts + the 21:00 daily report).
// The backend's PUT replaces every field, so the payment settings it already has are sent back unchanged.
import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { IconBrandTelegram, IconX } from "@tabler/icons-react";
import { apiClient } from "@/lib/api/client";
import { apiError } from "@/lib/api/helpers";

type BotInfo = {
  configured: boolean;
  bot_username?: string;
  is_active?: boolean;
  token_hint?: string;
  payment_provider_name?: string;
  payment_hours?: number;
  notify_chat_id?: string;
  warning?: string | null;
};

export function BotSettingsModal({ hotelId, onClose }: { hotelId: number; onClose: () => void }) {
  const qc = useQueryClient();
  const url = `/telegram/hotels/${hotelId}/bot/`;
  const { data: bot, isLoading } = useQuery({
    queryKey: ["bot-config", hotelId],
    queryFn: async () => (await apiClient.get<BotInfo>(url)).data,
  });

  const [token, setToken] = useState("");
  const [chatId, setChatId] = useState("");
  const [active, setActive] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState<string | null>(null);

  useEffect(() => {
    if (!bot) return;
    setChatId(bot.notify_chat_id || "");
    setActive(bot.is_active ?? true);
  }, [bot]);

  const save = useMutation({
    mutationFn: async () =>
      (
        await apiClient.put<BotInfo>(url, {
          token: token.trim(),
          notify_chat_id: chatId.trim(),
          is_active: active,
          payment_provider_name: bot?.payment_provider_name || "",
          payment_hours: bot?.payment_hours || 2,
        })
      ).data,
    onSuccess: (res) => {
      setError(null);
      setToken("");
      setSaved(res.warning || "Saqlandi.");
      qc.setQueryData(["bot-config", hotelId], res);
    },
    onError: (e) => {
      setSaved(null);
      setError(apiError(e));
    },
  });

  const field = "w-full px-3 py-2 border border-stone-300 rounded focus:border-stone-900 outline-none text-sm";
  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4" onClick={onClose}>
      <div className="bg-white rounded shadow-2xl w-full max-w-md max-h-[90vh] overflow-y-auto p-5 space-y-4" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between">
          <h2 className="font-serif font-bold text-lg text-stone-900 flex items-center gap-2">
            <IconBrandTelegram className="w-5 h-5 text-sky-600" /> Telegram bot
          </h2>
          <button onClick={onClose} title="Yopish" aria-label="Yopish" className="p-1 rounded text-stone-500 hover:text-stone-900 hover:bg-stone-100 transition">
            <IconX className="w-4 h-4" />
          </button>
        </div>

        {isLoading ? (
          <p className="text-sm text-stone-500">Yuklanmoqda...</p>
        ) : (
          <form
            className="space-y-4"
            onSubmit={(e) => {
              e.preventDefault();
              save.mutate();
            }}
          >
            {bot?.configured ? (
              <div className="p-3 rounded bg-emerald-50 border border-emerald-200 text-emerald-900 text-sm">
                Ulangan bot: <b>@{bot.bot_username}</b> <span className="text-emerald-700">(token {bot.token_hint})</span>
              </div>
            ) : (
              <div className="p-3 rounded bg-amber-50 border border-amber-200 text-amber-900 text-sm">Bot hali ulanmagan.</div>
            )}

            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">{bot?.configured ? "Yangi token (o'zgartirish uchun)" : "Bot tokeni"}</span>
              <input
                type="password"
                autoComplete="off"
                required={!bot?.configured}
                placeholder="123456789:AA..."
                value={token}
                onChange={(e) => setToken(e.target.value)}
                className={field}
              />
              <span className="block text-[11px] text-stone-500">
                Tokenni @BotFather beradi. Bo&apos;sh qoldirilsa, hozirgi token o&apos;zgarmaydi.
              </span>
            </label>

            <label className="block space-y-1">
              <span className="text-xs font-bold text-stone-700">Menejerlar chati</span>
              <input placeholder="-1001234567890" value={chatId} onChange={(e) => setChatId(e.target.value)} className={field} />
              <span className="block text-[11px] text-stone-500 leading-relaxed">
                Yangi bronlar, buyurtmalar va kechki 21:00 dagi kunlik hisobot shu chatga boradi. ID&apos;ni bilish uchun:
                botni menejerlar guruhiga qo&apos;shing va guruhda <code className="px-1 bg-stone-100 rounded">/chatid</code> deb
                yozing. Bot raqamni javob qilib yuboradi.
              </span>
            </label>

            <label className="flex items-center gap-2 text-sm text-stone-800">
              <input type="checkbox" checked={active} onChange={(e) => setActive(e.target.checked)} />
              Bot yoqilgan (mehmonlar bron qila oladi)
            </label>

            {error && <div className="p-2 rounded bg-rose-50 border border-rose-200 text-rose-800 text-xs">{error}</div>}
            {saved && <div className="p-2 rounded bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs">{saved}</div>}

            <div className="flex justify-end gap-2 pt-1">
              <button type="button" onClick={onClose} className="px-4 py-2 text-sm font-semibold text-stone-600 hover:bg-stone-100 rounded transition">
                Yopish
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
