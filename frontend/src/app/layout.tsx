import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/lib/auth-context";

export const metadata: Metadata = {
  title: "MyLegalAdvisor — Property Legal Verification & Loan Marketplace",
  description: "India's #1 platform for automated property title verification, legal document analysis, and home loan comparison. Get instant legal clearance reports powered by AI.",
  keywords: "property verification, title clearance, home loan, legal advisor, encumbrance certificate, property documents",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
