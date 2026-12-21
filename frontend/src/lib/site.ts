// Public facts about the StarHotel website, shared by the landing page, its metadata and structured data,
// so what search engines read always matches what visitors see.

export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL || "https://starhotel.zyron.uz").replace(/\/$/, "");
export const SITE_NAME = "StarHotel";
export const SITE_TITLE = "StarHotel — mehmonxona boshqaruv dasturi";
export const SITE_DESCRIPTION =
  "Mehmonxona va mehmon uylari uchun onlayn dastur: bronlar, xonalar va tozalash nazorati, Telegram bot orqali bron, " +
  "to'lovlar, xarajatlar va kunlik hisobotlar. O'zbek tilida, telefonda ham ishlaydi.";

// Proves to Google Search Console that the site is ours. Public by design; removing it loses the verification.
export const GOOGLE_SITE_VERIFICATION =
  process.env.NEXT_PUBLIC_GOOGLE_SITE_VERIFICATION || "FbZqYpMeEVBducIqOu2awspvtNj93WCRRCzHJqC0JlI";

export const PRICING = [
  { key: "small", name: "Kichik", price: 490000, rooms: "20 tagacha xona" },
  { key: "standard", name: "Standart", price: 1200000, rooms: "80 tagacha xona" },
  { key: "network", name: "Tarmoq", price: 2800000, rooms: "Cheksiz xona va filiallar" },
] as const;

export const FAQ: { q: string; a: string }[] = [
  {
    q: "StarHotel nima?",
    a: "StarHotel — mehmonxona, hostel va mehmon uylari uchun onlayn boshqaruv dasturi. Bronlar, xonalar holati, " +
      "tozalash, to'lovlar va hisobotlar bitta joyda yuritiladi.",
  },
  {
    q: "Mehmonlar Telegram orqali bron qila oladimi?",
    a: "Ha. Har bir mehmonxonaga o'z Telegram boti ulanadi: mehmon bo'sh xonalarni ko'radi, sanani tanlaydi va bron " +
      "qiladi. So'rov darhol menejer paneliga keladi, mehmonga esa kelishdan bir kun oldin eslatma boradi.",
  },
  {
    q: "Dastur o'zbek tilidami?",
    a: "Ha, boshqaruv paneli to'liq o'zbek tilida. Telegram bot mehmonlar bilan o'zbek va rus tillarida gaplashadi.",
  },
  {
    q: "Telefonda ishlaydimi?",
    a: "Ha. Dastur brauzerda ochiladi, hech narsa o'rnatish shart emas: kompyuter, planshet va telefonda ishlaydi.",
  },
  {
    q: "Qanday hisobotlar bor?",
    a: "Tushum, xarajatlar va sof foyda, bandlik foizi va 30 kunlik grafigi, qaysi xona ko'proq bron qilingani. " +
      "Har kuni kechqurun rahbarga Telegram orqali kunlik hisobot yuboriladi.",
  },
  {
    q: "Narxi qancha va qanday to'lanadi?",
    a: "Tarif xonalar soniga qarab oyiga 490 000 so'mdan boshlanadi. To'lov Payme, Click, Paynet, Uzum Bank yoki bank " +
      "o'tkazmasi orqali qilinadi.",
  },
];
