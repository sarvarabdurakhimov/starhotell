import type { Metadata } from "next";
import Link from "next/link";

// Login / sign-up: useful pages, but not search results
export const metadata: Metadata = { robots: { index: false, follow: true } };

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen flex flex-col justify-center py-12 sm:px-6 lg:px-8 bg-stone-100">
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center">
        <Link href="/" className="inline-flex items-center gap-2 hover:opacity-80 transition">
          <img src="/logo.png" alt="StarHotel" className="w-24 h-24 object-contain" />
        </Link>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-white py-8 px-6 shadow-sm border border-stone-200 rounded-lg sm:px-10">
          {children}
        </div>
      </div>
    </div>
  );
}
