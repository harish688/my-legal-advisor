"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { api } from "@/lib/api-client";
import styles from "./dashboard.module.css";

interface Property {
  id: string; name: string; property_type: string; city: string;
  state: string; health_score: number | null; status: string; created_at: string;
}

interface Verification {
  id: string; property_id: string; verification_type: string;
  status: string; created_at: string;
}

export default function DashboardPage() {
  const router = useRouter();
  const { user, isLoading, isAuthenticated, logout } = useAuth();
  const [properties, setProperties] = useState<Property[]>([]);
  const [verifications, setVerifications] = useState<Verification[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isLoading && !isAuthenticated) router.replace("/login");
  }, [isLoading, isAuthenticated, router]);

  useEffect(() => {
    if (!isAuthenticated) return;
    const load = async () => {
      const [propRes, verRes] = await Promise.all([
        api.get<Property[]>("/properties?page_size=5"),
        api.get<Verification[]>("/verifications?page_size=5"),
      ]);
      if (propRes.success) setProperties(propRes.data || []);
      if (verRes.success) setVerifications(verRes.data || []);
      setLoading(false);
    };
    load();
  }, [isAuthenticated]);

  if (isLoading || !user) return <div className={styles.loading}><div className="skeleton" style={{ width: 200, height: 24 }} /></div>;

  const getStatusBadge = (status: string) => {
    const map: Record<string, string> = {
      DRAFT: "badge-gray", SUBMITTED: "badge-blue", COMPLETED: "badge-green",
      CANCELLED: "badge-red", LAWYER_ASSIGNED: "badge-yellow", AI_PROCESSING: "badge-blue",
      PAYMENT_PENDING: "badge-yellow", ACTIVE: "badge-green",
    };
    return map[status] || "badge-gray";
  };

  return (
    <div className={styles.layout}>
      {/* Sidebar */}
      <aside className={styles.sidebar}>
        <div className={styles.sidebarLogo}>
          <svg width="28" height="28" viewBox="0 0 32 32" fill="none">
            <rect width="32" height="32" rx="8" fill="#2563eb"/>
            <path d="M16 6L8 12v14h16V12L16 6z" fill="white" fillOpacity="0.9"/>
            <path d="M13 18h6v8h-6z" fill="#2563eb"/>
          </svg>
          <span>MLA</span>
        </div>
        <nav className={styles.sidebarNav}>
          <a className={styles.navItem + " " + styles.active}>
            <span>📊</span> Dashboard
          </a>
          <a className={styles.navItem} onClick={() => router.push("/dashboard/properties")}>
            <span>🏠</span> Properties
          </a>
          <a className={styles.navItem}>
            <span>🔍</span> Verifications
          </a>
          <a className={styles.navItem}>
            <span>🏦</span> Loans
          </a>
          <a className={styles.navItem}>
            <span>⚖️</span> Lawyers
          </a>
          <a className={styles.navItem}>
            <span>💰</span> Payments
          </a>
          <a className={styles.navItem}>
            <span>🎫</span> Support
          </a>
        </nav>
        <div className={styles.sidebarUser}>
          <div className={styles.avatar}>{user.full_name?.[0] || user.phone[3]}</div>
          <div>
            <div className={styles.userName}>{user.full_name || "User"}</div>
            <div className={styles.userRole}>{user.role}</div>
          </div>
          <button className="btn btn-ghost btn-sm" onClick={logout}>↪</button>
        </div>
      </aside>

      {/* Main */}
      <main className={styles.main}>
        <div className={styles.header}>
          <div>
            <h1>Welcome back, {user.full_name?.split(" ")[0] || "there"} 👋</h1>
            <p>Here&apos;s your property verification overview.</p>
          </div>
          <button className="btn btn-primary" onClick={() => router.push("/dashboard/properties")}>
            + Add Property
          </button>
        </div>

        {/* Stats */}
        <div className={styles.statsGrid}>
          {[
            { label: "Total Properties", value: properties.length, icon: "🏠", color: "#2563eb" },
            { label: "Verifications", value: verifications.length, icon: "🔍", color: "#06b6d4" },
            { label: "Completed", value: verifications.filter(v => v.status === "COMPLETED").length, icon: "✅", color: "#22c55e" },
            { label: "In Progress", value: verifications.filter(v => !["COMPLETED", "CANCELLED", "DRAFT"].includes(v.status)).length, icon: "⏳", color: "#f59e0b" },
          ].map((s, i) => (
            <div key={i} className="card" style={{ borderLeft: `4px solid ${s.color}` }}>
              <div className={styles.statIcon}>{s.icon}</div>
              <div className={styles.statValue}>{loading ? "—" : s.value}</div>
              <div className={styles.statLabel}>{s.label}</div>
            </div>
          ))}
        </div>

        {/* Recent Properties */}
        <div className={styles.section}>
          <h2>Recent Properties</h2>
          {loading ? (
            <div className={styles.skeletonList}>{[1,2,3].map(i => <div key={i} className="skeleton" style={{ height: 60 }} />)}</div>
          ) : properties.length === 0 ? (
            <div className={styles.empty}>
              <p>No properties yet. Add your first property to get started.</p>
              <button className="btn btn-primary btn-sm">+ Add Property</button>
            </div>
          ) : (
            <table className="table">
              <thead><tr><th>Property</th><th>City</th><th>Type</th><th>Health</th><th>Status</th></tr></thead>
              <tbody>
                {properties.map(p => (
                  <tr key={p.id}>
                    <td><strong>{p.name}</strong></td>
                    <td>{p.city}</td>
                    <td>{p.property_type.replace(/_/g, " ")}</td>
                    <td>{p.health_score != null ? `${p.health_score}/100` : "—"}</td>
                    <td><span className={`badge ${getStatusBadge(p.status)}`}>{p.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Recent Verifications */}
        <div className={styles.section}>
          <h2>Recent Verifications</h2>
          {loading ? (
            <div className={styles.skeletonList}>{[1,2].map(i => <div key={i} className="skeleton" style={{ height: 60 }} />)}</div>
          ) : verifications.length === 0 ? (
            <div className={styles.empty}>
              <p>No verifications yet. Start by verifying a property.</p>
            </div>
          ) : (
            <table className="table">
              <thead><tr><th>Type</th><th>Status</th><th>Created</th></tr></thead>
              <tbody>
                {verifications.map(v => (
                  <tr key={v.id}>
                    <td>{v.verification_type.replace(/_/g, " ")}</td>
                    <td><span className={`badge ${getStatusBadge(v.status)}`}>{v.status}</span></td>
                    <td>{new Date(v.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </main>
    </div>
  );
}
