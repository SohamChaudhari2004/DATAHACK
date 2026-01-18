import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Providers } from "./providers";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: "Aadhaar Societal Trends Analysis | UIDAI Data Hackathon",
  description: "Unlocking societal trends in Aadhaar enrollment and verification data to support informed decision-making and digital inclusion policies.",
  keywords: ["Aadhaar", "UIDAI", "Digital Inclusion", "Data Analytics", "India"],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.variable} font-sans antialiased bg-gray-950 text-white min-h-screen`}>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
