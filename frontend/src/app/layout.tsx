import type { Metadata, Viewport } from "next";
import { Providers } from "@/components/providers";
import { PageTransitionProvider } from "@/components/PageTransitionProvider";
import { YandexMetrika } from "@/components/YandexMetrika";
import { GOOGLE_SITE_VERIFICATION, SITE_DESCRIPTION, SITE_NAME, SITE_TITLE, SITE_URL } from "@/lib/site";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: SITE_TITLE, template: `%s | ${SITE_NAME}` },
  description: SITE_DESCRIPTION,
  applicationName: SITE_NAME,
  keywords: [
    "mehmonxona boshqaruv dasturi",
    "mehmonxona dasturi",
    "hotel boshqaruv tizimi",
    "mehmon uyi dasturi",
    "hostel dasturi",
    "onlayn bron",
    "Telegram bot bron",
    "PMS O'zbekiston",
    "программа для гостиницы",
  ],
  openGraph: {
    type: "website",
    url: "/",
    siteName: SITE_NAME,
    title: SITE_TITLE,
    description: SITE_DESCRIPTION,
    locale: "uz_UZ",
  },
  twitter: { card: "summary_large_image", title: SITE_TITLE, description: SITE_DESCRIPTION },
  robots: { index: true, follow: true, googleBot: { index: true, follow: true, "max-image-preview": "large" } },
  formatDetection: { telephone: false },
  // Search Console / Yandex Webmaster ownership codes (public by design), set at build time
  verification: {
    google: GOOGLE_SITE_VERIFICATION,
    yandex: process.env.NEXT_PUBLIC_YANDEX_VERIFICATION || undefined,
  },
};

export const viewport: Viewport = { themeColor: "#1c1917" };

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="uz">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="min-h-screen bg-stone-100 antialiased selection:bg-amber-200 selection:text-stone-900 font-sans">
        <Providers>
          <PageTransitionProvider>
            {children}
          </PageTransitionProvider>
        </Providers>
        <YandexMetrika />
      </body>
    </html>
  );
}
