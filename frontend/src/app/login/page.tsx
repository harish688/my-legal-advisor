"use client";

import { useState, useRef, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import styles from "./login.module.css";

type Step = "phone" | "otp";

export default function LoginPage() {
  const router = useRouter();
  const { sendOtp, verifyOtp, isAuthenticated } = useAuth();
  const [step, setStep] = useState<Step>("phone");
  const [phone, setPhone] = useState("");
  const [otp, setOtp] = useState(["", "", "", "", "", ""]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [countdown, setCountdown] = useState(0);
  const otpRefs = useRef<(HTMLInputElement | null)[]>([]);

  useEffect(() => {
    if (isAuthenticated) router.replace("/dashboard");
  }, [isAuthenticated, router]);

  useEffect(() => {
    if (countdown > 0) {
      const t = setTimeout(() => setCountdown(countdown - 1), 1000);
      return () => clearTimeout(t);
    }
  }, [countdown]);

  const handleSendOtp = async () => {
    setError("");
    const formatted = phone.startsWith("+91") ? phone : `+91${phone.replace(/\D/g, "")}`;
    if (formatted.length !== 13) {
      setError("Enter a valid 10-digit phone number");
      return;
    }
    setLoading(true);
    try {
      await sendOtp(formatted);
      setPhone(formatted);
      setStep("otp");
      setCountdown(30);
      setTimeout(() => otpRefs.current[0]?.focus(), 100);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to send OTP");
    } finally {
      setLoading(false);
    }
  };

  const handleOtpChange = (index: number, value: string) => {
    if (!/^\d*$/.test(value)) return;
    const newOtp = [...otp];
    newOtp[index] = value.slice(-1);
    setOtp(newOtp);
    if (value && index < 5) otpRefs.current[index + 1]?.focus();
    if (newOtp.every((d) => d !== "")) handleVerify(newOtp.join(""));
  };

  const handleOtpKeyDown = (index: number, e: React.KeyboardEvent) => {
    if (e.key === "Backspace" && !otp[index] && index > 0) {
      otpRefs.current[index - 1]?.focus();
    }
  };

  const handleVerify = async (code?: string) => {
    setError("");
    const otpCode = code || otp.join("");
    if (otpCode.length !== 6) { setError("Enter all 6 digits"); return; }
    setLoading(true);
    try {
      await verifyOtp(phone, otpCode);
      router.replace("/dashboard");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Verification failed");
      setOtp(["", "", "", "", "", ""]);
      otpRefs.current[0]?.focus();
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.left}>
        <div className={styles.leftContent}>
          <h1>Protect Your Property Investment</h1>
          <p>Join 50,000+ smart buyers who verify before they buy.</p>
          <div className={styles.trust}>
            <div>🔒 Bank-grade security</div>
            <div>⚡ Results in 24 hours</div>
            <div>⚖️ 500+ verified lawyers</div>
          </div>
        </div>
      </div>

      <div className={styles.right}>
        <div className={styles.formCard}>
          <div className={styles.logo}>
            <svg width="40" height="40" viewBox="0 0 32 32" fill="none">
              <rect width="32" height="32" rx="8" fill="#2563eb"/>
              <path d="M16 6L8 12v14h16V12L16 6z" fill="white" fillOpacity="0.9"/>
              <path d="M13 18h6v8h-6z" fill="#2563eb"/>
            </svg>
          </div>

          {step === "phone" ? (
            <>
              <h2>Welcome Back</h2>
              <p className={styles.subtitle}>Enter your phone number to continue</p>
              <div className={styles.phoneInput}>
                <span className={styles.prefix}>+91</span>
                <input
                  type="tel"
                  className="input"
                  placeholder="Enter 10-digit number"
                  value={phone.replace("+91", "")}
                  onChange={(e) => setPhone(e.target.value.replace(/\D/g, "").slice(0, 10))}
                  onKeyDown={(e) => e.key === "Enter" && handleSendOtp()}
                  maxLength={10}
                  autoFocus
                />
              </div>
              {error && <p className={styles.error}>{error}</p>}
              <button className="btn btn-primary btn-lg" style={{ width: "100%" }} onClick={handleSendOtp} disabled={loading}>
                {loading ? "Sending..." : "Send OTP"}
              </button>
              <p className={styles.terms}>By continuing, you agree to our Terms of Service and Privacy Policy.</p>
            </>
          ) : (
            <>
              <h2>Verify OTP</h2>
              <p className={styles.subtitle}>
                Enter the 6-digit code sent to <strong>{phone}</strong>
              </p>
              <div className={styles.otpGrid}>
                {otp.map((digit, i) => (
                  <input
                    key={i}
                    ref={(el) => { otpRefs.current[i] = el; }}
                    type="text"
                    inputMode="numeric"
                    maxLength={1}
                    className={styles.otpInput}
                    value={digit}
                    onChange={(e) => handleOtpChange(i, e.target.value)}
                    onKeyDown={(e) => handleOtpKeyDown(i, e)}
                  />
                ))}
              </div>
              {error && <p className={styles.error}>{error}</p>}
              <button className="btn btn-primary btn-lg" style={{ width: "100%" }} onClick={() => handleVerify()} disabled={loading}>
                {loading ? "Verifying..." : "Verify & Login"}
              </button>
              <div className={styles.resend}>
                {countdown > 0 ? (
                  <span>Resend OTP in {countdown}s</span>
                ) : (
                  <button className="btn btn-ghost btn-sm" onClick={handleSendOtp}>Resend OTP</button>
                )}
                <button className="btn btn-ghost btn-sm" onClick={() => { setStep("phone"); setOtp(["","","","","",""]); setError(""); }}>
                  Change Number
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
