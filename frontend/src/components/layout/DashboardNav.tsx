"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { IconBrandTelegram, IconLock, IconLogout } from "@tabler/icons-react";
import { apiClient } from "@/lib/api/client";
import { BotSettingsModal } from "./BotSettingsModal";
import { ChangePasswordModal } from "./ChangePasswordModal";
import { clearSession, getSession, ROLE_BASE, ROLE_LABEL, Session, STAFF_ROLE_LABEL } from "@/lib/session";

export function DashboardNav({ user }: { user?: any }) {
  const router = useRouter();
  const [session, setSessionState] = useState<Session | null>(null);
  const [changingPassword, setChangingPassword] = useState(false);
  const [botSettings, setBotSettings] = useState(false);

  // Login bo'lmagan bo'lsa — /login. Rol tekshiruvi /boshliq va /meneger layout'ida (serverda).
  useEffect(() => {
    const s = getSession();
    if (!s) {
      router.replace("/login");
      return;
    }
    setSessionState(s);
  }, [router]);

  const handleLogout = async () => {
    try {
      await apiClient.post("/auth/logout/");
    } catch {
      // ignore
    } finally {
      clearSession();
      router.push("/login");
    }
  };

  const role = session?.role;
  const roleLabel = !session
    ? ""
    : session.role === "staff"
      ? STAFF_ROLE_LABEL[session.hotelRole || ""] || ROLE_LABEL.staff
      : ROLE_LABEL[session.role];

  return (
    <header className="h-16 border-b border-stone-200 bg-white px-6 flex items-center justify-between sticky top-0 z-40">
      <Link href={role === "staff" ? ROLE_BASE.staff : "/dashboard"} className="flex items-center gap-2.5 hover:opacity-80 transition">
        <img src="/logo.png" alt="StarHotel" className="w-8 h-8 object-contain rounded" />
        <span className="font-serif tracking-wide text-lg font-bold text-stone-900">
          StarHotel
        </span>
      </Link>

      {session && (
        <div className="flex items-center gap-3">
          {/* Owner and manager panels show no role badge; staff still see which role they are in */}
          {role === "staff" && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded border text-xs font-semibold bg-sky-100 text-sky-950 border-sky-300">
              {roleLabel}
            </span>
          )}

          <div className={`flex items-center gap-3 ${role === "staff" ? "pl-3 border-l border-stone-200" : ""}`}>
            <div className="text-right hidden md:block">
              <div className="text-xs font-bold text-stone-900">{session.name}</div>
            </div>

            <div className="w-8 h-8 rounded bg-stone-200 text-stone-800 flex items-center justify-center font-bold text-xs border border-stone-300">
              {session.name ? session.name[0] : "U"}
            </div>

            {role === "owner" && !!session.hotelId && (
              <button
                onClick={() => setBotSettings(true)}
                title="Telegram bot"
                aria-label="Telegram bot"
                className="text-stone-400 hover:text-sky-600 p-1.5 rounded hover:bg-stone-100 transition"
              >
                <IconBrandTelegram className="w-4 h-4" />
              </button>
            )}

            <button
              onClick={() => setChangingPassword(true)}
              title="Parolni o'zgartirish"
              aria-label="Parolni o'zgartirish"
              className="text-stone-400 hover:text-stone-900 p-1.5 rounded hover:bg-stone-100 transition"
            >
              <IconLock className="w-4 h-4" />
            </button>

            <button
              onClick={handleLogout}
              title="Chiqish"
              className="text-stone-400 hover:text-stone-900 p-1.5 rounded hover:bg-stone-100 transition"
            >
              <IconLogout className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
      {changingPassword && <ChangePasswordModal onClose={() => setChangingPassword(false)} />}
      {botSettings && session?.hotelId && <BotSettingsModal hotelId={session.hotelId} onClose={() => setBotSettings(false)} />}
    </header>
  );
}
