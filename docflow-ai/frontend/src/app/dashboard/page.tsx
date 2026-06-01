"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { dashboard } from "@/lib/api";
import { Navbar } from "@/components/navbar";
import { StatCard } from "@/components/stat-card";
import type { DashboardStats } from "@/types";

export default function DashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const router = useRouter();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (authLoading) return;
    if (!user) { router.replace("/login"); return; }
    dashboard.stats().then(setStats).catch((e) => setError(e.message));
  }, [user, authLoading, router]);

  if (authLoading || !user) return null;

  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="mx-auto max-w-7xl px-4 py-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          Overview of your document processing pipeline
        </p>

        {error && (
          <div className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-600">{error}</div>
        )}

        {stats && (
          <>
            <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <StatCard label="Total Documents" value={stats.total_documents} />
              <StatCard label="Workflows Run" value={stats.total_workflows} />
              <StatCard
                label="Avg AI Confidence"
                value={`${(stats.average_confidence * 100).toFixed(1)}%`}
              />
              <StatCard
                label="Processed"
                value={stats.by_status["processed"] || 0}
                sub={`of ${stats.total_documents} total`}
              />
            </div>

            <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
              <div className="rounded-xl border border-gray-200 bg-white p-6">
                <h2 className="text-lg font-semibold text-gray-900">By Status</h2>
                <div className="mt-4 space-y-3">
                  {Object.entries(stats.by_status).map(([status, count]) => (
                    <div key={status} className="flex items-center justify-between">
                      <span className="text-sm capitalize text-gray-600">{status}</span>
                      <div className="flex items-center gap-2">
                        <div className="h-2 rounded-full bg-brand-500" style={{
                          width: `${Math.max(8, (count / stats.total_documents) * 200)}px`,
                        }} />
                        <span className="text-sm font-medium text-gray-900">{count}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="rounded-xl border border-gray-200 bg-white p-6">
                <h2 className="text-lg font-semibold text-gray-900">By Category</h2>
                <div className="mt-4 space-y-3">
                  {Object.entries(stats.by_category).map(([cat, count]) => (
                    <div key={cat} className="flex items-center justify-between">
                      <span className="text-sm capitalize text-gray-600">{cat.replace("_", " ")}</span>
                      <span className="text-sm font-medium text-gray-900">{count}</span>
                    </div>
                  ))}
                  {Object.keys(stats.by_category).length === 0 && (
                    <p className="text-sm text-gray-400">No categorized documents yet</p>
                  )}
                </div>
              </div>
            </div>
          </>
        )}
      </main>
    </div>
  );
}
