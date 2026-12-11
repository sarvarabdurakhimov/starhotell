import type { MetadataRoute } from "next";
import { SITE_URL } from "@/lib/site";

// Only the public landing page is for search engines; panels, the Mini App and the API are not.
export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/",
      disallow: ["/api/", "/boshliq", "/meneger", "/xodim", "/dashboard", "/hotels/", "/tg/"],
    },
    sitemap: `${SITE_URL}/sitemap.xml`,
    host: SITE_URL,
  };
}
