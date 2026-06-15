"use client";

import { useAuth } from "@/lib/auth-context";
import Link from "next/link";
import styles from "./page.module.css";

export default function Home() {
  const { isAuthenticated, user } = useAuth();

  return (
    <div className="page-enter">
      {/* Hero */}
      <header className={styles.hero}>
        <nav className={styles.nav}>
          <div className={styles.logo}>
            <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
              <rect width="32" height="32" rx="8" fill="#2563eb"/>
              <path d="M16 6L8 12v14h16V12L16 6z" fill="white" fillOpacity="0.9"/>
              <path d="M13 18h6v8h-6z" fill="#2563eb"/>
            </svg>
            <span>MyLegalAdvisor</span>
          </div>
          <div className={styles.navLinks}>
            <Link href="#features" className="btn btn-ghost">Features</Link>
            <Link href="#how-it-works" className="btn btn-ghost">How It Works</Link>
            {isAuthenticated ? (
              <Link href="/dashboard" className="btn btn-primary">Dashboard →</Link>
            ) : (
              <Link href="/login" className="btn btn-primary">Get Started</Link>
            )}
          </div>
        </nav>

        <div className={styles.heroContent}>
          <div className={styles.heroBadge}>🏛️ India&apos;s #1 Property Legal Platform</div>
          <h1>Verify Property Titles <br/><span className={styles.gradient}>In Minutes, Not Months</span></h1>
          <p className={styles.heroSub}>
            AI-powered legal verification, encumbrance analysis, and home loan comparison — all in one platform. 
            Trusted by 50,000+ property buyers across India.
          </p>
          <div className={styles.heroCta}>
            <Link href="/login" className="btn btn-primary btn-lg">Start Free Verification →</Link>
            <Link href="#how-it-works" className="btn btn-secondary btn-lg">Watch Demo</Link>
          </div>
          <div className={styles.heroStats}>
            <div><strong>50K+</strong><span>Properties Verified</span></div>
            <div><strong>500+</strong><span>Verified Lawyers</span></div>
            <div><strong>₹2000Cr+</strong><span>Loans Facilitated</span></div>
            <div><strong>4.8★</strong><span>User Rating</span></div>
          </div>
        </div>
      </header>

      {/* Features */}
      <section id="features" className={styles.features}>
        <h2>Everything You Need for a <span className={styles.gradient}>Safe Property Purchase</span></h2>
        <div className={styles.featureGrid}>
          {[
            { icon: "🔍", title: "AI Title Verification", desc: "Upload documents. Our AI scans for 50+ legal risks in minutes." },
            { icon: "⚖️", title: "Expert Lawyer Review", desc: "Every report verified by a licensed property lawyer." },
            { icon: "🏦", title: "Loan Marketplace", desc: "Compare home loans from 30+ banks. Get pre-approved instantly." },
            { icon: "📊", title: "Property Health Score", desc: "Clear GREEN / YELLOW / RED status on every property." },
            { icon: "🔐", title: "Bank-Grade Security", desc: "AES-256 encryption. DPDP Act 2023 compliant." },
            { icon: "📱", title: "Track Everything", desc: "Real-time status updates. Download reports anytime." },
          ].map((f, i) => (
            <div key={i} className="card">
              <div className={styles.featureIcon}>{f.icon}</div>
              <h3>{f.title}</h3>
              <p>{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className={styles.howItWorks}>
        <h2>How It Works</h2>
        <div className={styles.steps}>
          {[
            { step: "01", title: "Upload Documents", desc: "Sale deed, EC, tax receipts — we accept all formats." },
            { step: "02", title: "AI Analysis", desc: "Our AI scans documents and cross-references government databases." },
            { step: "03", title: "Lawyer Review", desc: "A verified lawyer reviews and signs off on the report." },
            { step: "04", title: "Get Report", desc: "Receive a detailed report with GREEN/YELLOW/RED status." },
          ].map((s, i) => (
            <div key={i} className={styles.step}>
              <div className={styles.stepNumber}>{s.step}</div>
              <h3>{s.title}</h3>
              <p>{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className={styles.footer}>
        <div className={styles.footerContent}>
          <div>
            <h4>MyLegalAdvisor</h4>
            <p>Making property verification accessible, affordable, and instant.</p>
          </div>
          <div>
            <h5>Product</h5>
            <Link href="/login">Title Verification</Link>
            <Link href="/login">Loan Marketplace</Link>
            <Link href="/login">Lawyer Connect</Link>
          </div>
          <div>
            <h5>Company</h5>
            <Link href="#">About Us</Link>
            <Link href="#">Careers</Link>
            <Link href="#">Contact</Link>
          </div>
          <div>
            <h5>Legal</h5>
            <Link href="#">Privacy Policy</Link>
            <Link href="#">Terms of Service</Link>
            <Link href="#">Refund Policy</Link>
          </div>
        </div>
        <div className={styles.footerBottom}>
          <p>© 2026 MyLegalAdvisor. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}
