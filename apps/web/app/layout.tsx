import type { Metadata } from "next";
import type { ReactNode } from "react";
import icon from "../../../brand/logos/app-icon.svg";
import "./globals.css";

export const metadata: Metadata = {
  title: "Lagos State diesel preview · LitravaEnergies Simulation",
  description: "Explore illustrative diesel coverage across Lagos State, Nigeria. Simulation only. No live orders.",
  manifest: "/manifest.webmanifest",
  appleWebApp: { capable: true, title: "LitravaEnergies" },
  robots: { index: false, follow: false },
  icons: { icon: icon.src, apple: "/app-192.png" },
};

export default function Layout({ children }: { children: ReactNode }) {
  return <html lang="en-NG"><body>{children}</body></html>;
}
