import type { Metadata } from "next";
import { Landing } from "@/components/landing/Landing";
import { FAQ, PRICING, SITE_DESCRIPTION, SITE_NAME, SITE_URL } from "@/lib/site";

// Only the home page declares itself canonical (login etc. must not point here)
export const metadata: Metadata = { alternates: { canonical: "/" } };

// Structured data (schema.org) so search engines understand the product, its prices and the FAQ.
const jsonLd = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": `${SITE_URL}/#organization`,
      name: SITE_NAME,
      url: SITE_URL,
      logo: `${SITE_URL}/icon.png`,
    },
    {
      "@type": "WebSite",
      "@id": `${SITE_URL}/#website`,
      url: SITE_URL,
      name: SITE_NAME,
      inLanguage: "uz",
      publisher: { "@id": `${SITE_URL}/#organization` },
    },
    {
      "@type": "SoftwareApplication",
      name: SITE_NAME,
      url: SITE_URL,
      description: SITE_DESCRIPTION,
      applicationCategory: "BusinessApplication",
      applicationSubCategory: "Hotel management (PMS)",
      operatingSystem: "Web",
      inLanguage: "uz",
      publisher: { "@id": `${SITE_URL}/#organization` },
      offers: PRICING.map((p) => ({
        "@type": "Offer",
        name: `${p.name} — ${p.rooms}`,
        price: p.price,
        priceCurrency: "UZS",
        url: `${SITE_URL}/#tariflar`,
      })),
    },
    {
      "@type": "FAQPage",
      mainEntity: FAQ.map((f) => ({
        "@type": "Question",
        name: f.q,
        acceptedAnswer: { "@type": "Answer", text: f.a },
      })),
    },
  ],
};

export default function HomePage() {
  return (
    <>
      <script
        type="application/ld+json"
        // "<" escaped so the JSON can never close the script tag early
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, "\\u003c") }}
      />
      <Landing />
    </>
  );
}
