import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ADG QMS | Quotation Studio",
  description: "Quotation management for AD Graphics & Company",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
