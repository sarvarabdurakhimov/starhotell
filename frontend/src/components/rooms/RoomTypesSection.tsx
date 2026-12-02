"use client";

// Room types with their photos and description: what guests see in the Telegram bot.
import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { IconPencil, IconPhotoPlus, IconTrash, IconUsers, IconX } from "@tabler/icons-react";
import { apiClient } from "@/lib/api/client";
import { apiError, money } from "@/lib/api/helpers";
import { usePanel } from "@/lib/panel-context";
import type { RoomType, SeasonalRate } from "@/types";

const MAX_PHOTOS = 8;

const EMPTY_RATE = { name: "", start_date: "", end_date: "", price: "" };

/** Seasonal prices of one room type: a different nightly price between two dates (both included). */
function SeasonalRates({ rt, canManage }: { rt: RoomType; canManage: boolean }) {
  const { hotelId } = usePanel();
  const queryClient = useQueryClient();
  const [adding, setAdding] = useState(false);
  const [form, setForm] = useState(EMPTY_RATE);
  const [error, setError] = useState<string | null>(null);
  const key = ["seasonal-rates", hotelId, rt.id];
  const base = `/rooms/hotels/${hotelId}/room-types/${rt.id}/rates/`;

  const { data: rates = [] } = useQuery({
    queryKey: key,
    queryFn: async () => (await apiClient.get<SeasonalRate[]>(base)).data,
    enabled: !!hotelId,
  });
  const refresh = () => queryClient.invalidateQueries({ queryKey: key });

  const add = useMutation({
    mutationFn: () => apiClient.post(base, form),
    onSuccess: () => {
      setForm(EMPTY_RATE);
      setAdding(false);
      setError(null);
      refresh();
    },
    onError: (err) => setError(apiError(err)),
  });
  const remove = useMutation({
    mutationFn: (id: number) => apiClient.delete(`${base}${id}/`),
    onSuccess: refresh,
    onError: (err) => setError(apiError(err)),
  });

  const field = "w-full px-2 py-1.5 border border-stone-300 rounded focus:border-stone-900 outline-none";
  if (!canManage && rates.length === 0) return null;
  return (
    <div className="pt-3 border-t border-stone-100 space-y-2 text-xs">
      <div className="flex items-center justify-between">
        <span className="font-bold text-stone-800">Mavsumiy narxlar</span>
        {canManage && !adding && (
          <button
            onClick={() => setAdding(true)}
            className="px-2 py-1 font-semibold text-stone-700 hover:text-stone-950 hover:bg-stone-100 rounded border border-stone-300 transition"
          >
            Qo&apos;shish
          </button>
        )}
      </div>

      {rates.length === 0 && !adding && (
        <p className="text-[11px] text-stone-400">Yo&apos;q. Hamma kunlar asosiy narxda.</p>
      )}
      {rates.map((r) => (
        <div key={r.id} className="flex items-center justify-between gap-2 p-2 rounded bg-stone-50 border border-stone-200 hover:border-stone-400 transition">
          <div>
            <div className="font-semibold text-stone-900">{r.name || "Mavsum"}</div>
            <div className="text-[11px] text-stone-500 font-mono">{r.start_date} — {r.end_date}</div>
          </div>
          <div className="flex items-center gap-2">
            <span className="font-mono font-bold text-stone-900">{money(r.price)}</span>
            {canManage && (
              <button
                onClick={() => confirm("Bu mavsumiy narxni o'chirasizmi?") && remove.mutate(r.id)}
                title="O'chirish"
                aria-label="O'chirish"
                className="p-1 rounded text-rose-700 hover:bg-rose-50 transition"
              >
                <IconTrash className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
        </div>
      ))}

      {adding && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            add.mutate();
          }}
          className="space-y-2 p-2 rounded border border-stone-300 bg-white"
        >
          <input
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            placeholder="Nomi, masalan: Yoz, Navro'z"
            maxLength={100}
            className={field}
          />
          <div className="grid grid-cols-2 gap-2">
            <label className="space-y-0.5">
              <span className="text-[10px] font-bold uppercase text-stone-500">Boshlanishi</span>
              <input type="date" required value={form.start_date}
                onChange={(e) => setForm({ ...form, start_date: e.target.value })} className={field} />
            </label>
            <label className="space-y-0.5">
              <span className="text-[10px] font-bold uppercase text-stone-500">Tugashi</span>
              <input type="date" required value={form.end_date} min={form.start_date || undefined}
                onChange={(e) => setForm({ ...form, end_date: e.target.value })} className={field} />
            </label>
          </div>
          <label className="block space-y-0.5">
            <span className="text-[10px] font-bold uppercase text-stone-500">Bir kecha narxi (so&apos;m)</span>
            <input type="number" required min={1} value={form.price}
              onChange={(e) => setForm({ ...form, price: e.target.value })} className={field} />
          </label>
          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={() => {
                setAdding(false);
                setForm(EMPTY_RATE);
                setError(null);
              }}
              className="px-3 py-1 text-stone-600 hover:bg-stone-100 rounded font-semibold transition"
            >
              Bekor
            </button>
            <button
              type="submit"
              disabled={add.isPending}
              className="px-3 py-1 bg-stone-900 hover:bg-stone-700 text-white rounded font-semibold disabled:opacity-50 transition"
            >
              Saqlash
            </button>
          </div>
        </form>
      )}
      {error && <div className="p-2 rounded bg-rose-50 border border-rose-200 text-rose-800 text-[11px]">{error}</div>}
    </div>
  );
}

function RoomTypeCard({ rt, canManage }: { rt: RoomType; canManage: boolean }) {
  const { hotelId } = usePanel();
  const queryClient = useQueryClient();
  const fileInput = useRef<HTMLInputElement>(null);
  const [error, setError] = useState<string | null>(null);
  const [editing, setEditing] = useState(false);
  const [description, setDescription] = useState(rt.description || "");
  const [preview, setPreview] = useState<string | null>(null);
  const photos = rt.photos || [];

  const refresh = () => queryClient.invalidateQueries({ queryKey: ["room-types", hotelId] });

  const upload = useMutation({
    mutationFn: async (files: File[]) => {
      const fd = new FormData();
      files.forEach((f) => fd.append("image", f));
      return apiClient.post(`/rooms/hotels/${hotelId}/room-types/${rt.id}/photos/`, fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });
    },
    onSuccess: () => {
      setError(null);
      refresh();
    },
    onError: (err) => setError(apiError(err)),
  });

  const remove = useMutation({
    mutationFn: (photoId: number) => apiClient.delete(`/rooms/hotels/${hotelId}/room-types/${rt.id}/photos/${photoId}/`),
    onSuccess: refresh,
    onError: (err) => setError(apiError(err)),
  });

  const save = useMutation({
    mutationFn: () => apiClient.patch(`/rooms/hotels/${hotelId}/room-types/${rt.id}/`, { description }),
    onSuccess: () => {
      setEditing(false);
      setError(null);
      refresh();
    },
    onError: (err) => setError(apiError(err)),
  });

  return (
    <div className="bg-white border border-stone-200 rounded p-4 shadow-sm space-y-3">
      <div className="flex items-start justify-between gap-2">
        <div>
          <h3 className="font-serif font-bold text-stone-900">{rt.name}</h3>
          <div className="text-[11px] text-stone-500 flex items-center gap-2">
            <span className="font-mono font-bold text-stone-800">{money(rt.base_price)}</span> / tun
            <span className="inline-flex items-center gap-0.5">
              <IconUsers className="w-3 h-3" /> {rt.max_occupancy}
            </span>
          </div>
        </div>
        {canManage && !editing && (
          <button
            onClick={() => {
              setDescription(rt.description || "");
              setEditing(true);
            }}
            title="Tavsifni tahrirlash"
            aria-label="Tavsifni tahrirlash"
            className="p-1.5 rounded hover:bg-stone-100 text-stone-600"
          >
            <IconPencil className="w-4 h-4" />
          </button>
        )}
      </div>

      {editing ? (
        <div className="space-y-2">
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={3}
            maxLength={600}
            placeholder="Masalan: 32 m², katta karavot, shaharga qaragan balkon"
            className="w-full px-3 py-2 border border-stone-300 rounded focus:border-stone-900 outline-none text-xs"
          />
          <div className="flex justify-end gap-2 text-xs">
            <button onClick={() => setEditing(false)} className="px-3 py-1 text-stone-600 hover:bg-stone-100 rounded font-semibold">
              Bekor
            </button>
            <button
              onClick={() => save.mutate()}
              disabled={save.isPending}
              className="px-3 py-1 bg-stone-900 hover:bg-stone-800 text-white rounded font-semibold disabled:opacity-50"
            >
              Saqlash
            </button>
          </div>
        </div>
      ) : (
        <p className={`text-xs ${rt.description ? "text-stone-700" : "text-stone-400 italic"}`}>
          {rt.description || "Tavsif yo'q. Mijozlar botda shu matnni ko'radi."}
        </p>
      )}

      {error && <div className="p-2 rounded bg-rose-50 border border-rose-200 text-rose-800 text-[11px]">{error}</div>}

      <div className="grid grid-cols-4 gap-2">
        {photos.map((p) => (
          <div key={p.id} className="relative group aspect-square">
            <button onClick={() => setPreview(p.url)} className="w-full h-full" title="Kattalashtirish">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={p.url} alt={rt.name} className="w-full h-full object-cover rounded border border-stone-200" />
            </button>
            {canManage && (
              <button
                onClick={() => {
                  if (confirm("Rasmni o'chirasizmi?")) remove.mutate(p.id);
                }}
                title="Rasmni o'chirish"
                aria-label="Rasmni o'chirish"
                className="absolute top-1 right-1 p-1 rounded bg-white/90 text-rose-700 opacity-0 group-hover:opacity-100 focus:opacity-100 transition shadow"
              >
                <IconTrash className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
        ))}
        {canManage && photos.length < MAX_PHOTOS && (
          <button
            onClick={() => fileInput.current?.click()}
            disabled={upload.isPending}
            title="Rasm qo'shish"
            className="aspect-square flex flex-col items-center justify-center gap-1 rounded border-2 border-dashed border-stone-300 hover:border-stone-500 hover:bg-stone-50 text-stone-500 text-[10px] font-semibold disabled:opacity-50"
          >
            <IconPhotoPlus className="w-5 h-5" />
            {upload.isPending ? "Yuklanmoqda..." : "Rasm"}
          </button>
        )}
      </div>
      {photos.length === 0 && !canManage && <p className="text-[11px] text-stone-400">Rasm yo&apos;q</p>}

      <SeasonalRates rt={rt} canManage={canManage} />

      <input
        ref={fileInput}
        type="file"
        accept="image/*"
        multiple
        className="hidden"
        onChange={(e) => {
          // Copy first: clearing the input empties the live FileList
          const files = Array.from(e.target.files || []);
          e.target.value = "";
          if (files.length) upload.mutate(files);
        }}
      />

      {preview && (
        <div className="fixed inset-0 bg-black/80 z-50 flex items-center justify-center p-4" onClick={() => setPreview(null)}>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={preview} alt={rt.name} className="max-w-full max-h-full rounded shadow-2xl" />
          <button className="absolute top-4 right-4 text-white hover:text-stone-300 transition" title="Yopish" aria-label="Yopish">
            <IconX className="w-6 h-6" />
          </button>
        </div>
      )}
    </div>
  );
}

export function RoomTypesSection({ roomTypes, canManage }: { roomTypes: RoomType[]; canManage: boolean }) {
  if (roomTypes.length === 0) return null;
  return (
    <section className="space-y-3">
      <div>
        <h2 className="text-lg font-serif font-bold text-stone-900">Xona turlari</h2>
        <p className="text-xs text-stone-500">
          Rasm va tavsiflar Telegram botda mijozlarga ko&apos;rsatiladi. Har bir turga {MAX_PHOTOS} tagacha rasm.
        </p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {roomTypes.map((rt) => (
          <RoomTypeCard key={rt.id} rt={rt} canManage={canManage} />
        ))}
      </div>
    </section>
  );
}
