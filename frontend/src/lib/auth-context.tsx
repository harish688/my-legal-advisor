/**
 * Auth context — global auth state management.
 */
"use client";

import { createContext, useContext, useEffect, useState, useCallback, type ReactNode } from "react";
import { api } from "@/lib/api-client";

interface User {
  id: string;
  phone: string;
  email?: string;
  full_name?: string;
  role: string;
  avatar_url?: string;
  is_phone_verified: boolean;
  is_kyc_verified: boolean;
  kyc_status: string;
}

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  sendOtp: (phone: string) => Promise<{ is_new_user: boolean }>;
  verifyOtp: (phone: string, otp: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    try {
      const token = localStorage.getItem("access_token");
      if (!token) { setUser(null); return; }
      const res = await api.get<User>("/auth/me");
      if (res.success) setUser(res.data);
      else setUser(null);
    } catch {
      setUser(null);
    }
  }, []);

  useEffect(() => {
    refreshUser().finally(() => setIsLoading(false));
  }, [refreshUser]);

  const sendOtp = async (phone: string) => {
    const res = await api.post<{ is_new_user: boolean }>("/auth/send-otp", { phone, purpose: "LOGIN" });
    if (!res.success) throw new Error(res.error?.message || "Failed to send OTP");
    return res.data;
  };

  const verifyOtp = async (phone: string, otp: string) => {
    const res = await api.post<{
      user: User;
      tokens: { access_token: string; refresh_token: string };
    }>("/auth/verify-otp", { phone, otp });
    if (!res.success) throw new Error(res.error?.message || "Verification failed");
    localStorage.setItem("access_token", res.data.tokens.access_token);
    localStorage.setItem("refresh_token", res.data.tokens.refresh_token);
    setUser(res.data.user);
  };

  const logout = async () => {
    const refreshToken = localStorage.getItem("refresh_token");
    if (refreshToken) {
      await api.post("/auth/logout", { refresh_token: refreshToken }).catch(() => {});
    }
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, isLoading, isAuthenticated: !!user, sendOtp, verifyOtp, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
