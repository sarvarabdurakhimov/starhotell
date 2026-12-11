import { ImageResponse } from "next/og";

// The picture shown when the site's link is shared in Telegram, Facebook, etc. Generated at build time.
export const alt = "StarHotel — mehmonxona boshqaruv dasturi";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

const FEATURES = ["Bronlar", "Telegram bot", "Tozalash", "Hisobotlar"];

export default function OpengraphImage() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          padding: "72px 80px",
          background: "#1c1917",
          color: "#fafaf9",
          fontFamily: "sans-serif",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", fontSize: 44, fontWeight: 700 }}>
          Star<span style={{ color: "#fbbf24", marginLeft: -5 }}>Hotel</span>
        </div>
        <div style={{ display: "flex", flexDirection: "column" }}>
          <div style={{ fontSize: 76, fontWeight: 700, lineHeight: 1.1 }}>Mehmonxonani bittada boshqaring</div>
          <div style={{ fontSize: 34, color: "#d6d3d1", marginTop: 24 }}>
            Mehmonxona va mehmon uylari uchun onlayn dastur
          </div>
        </div>
        <div style={{ display: "flex", gap: 16 }}>
          {FEATURES.map((f) => (
            <div
              key={f}
              style={{
                display: "flex",
                padding: "10px 22px",
                borderRadius: 8,
                border: "2px solid #57534e",
                fontSize: 28,
                color: "#fbbf24",
              }}
            >
              {f}
            </div>
          ))}
        </div>
      </div>
    ),
    size,
  );
}
