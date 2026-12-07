"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { ArrowLeft, Filter, Loader2, MapPin } from "lucide-react";

const MapCanvas = dynamic(() => import("./MapCanvas"), {
  ssr: false,
  loading: () => (
    <div className="flex h-[520px] items-center justify-center rounded-2xl border border-[#e0e9e2] bg-[#f5f7f2] text-sm text-[#66776f]">
      <Loader2 className="mr-2 h-4 w-4 animate-spin" aria-hidden="true" /> Loading map…
    </div>
  ),
});

const API_BASE_URL = (process.env.NEXT_PUBLIC_API_URL || "").replace(/\/+$/, "");

const STATUS_LABELS = {
  SUBMITTED: "Submitted",
  UNDER_REVIEW: "Under review",
  VERIFIED: "Verified",
  ASSIGNED: "Assigned",
  IN_PROGRESS: "In progress",
  RESOLVED: "Resolved",
  CLOSED: "Closed",
  ESCALATED: "Escalated",
};

export default function PublicMapPage() {
  const [reports, setReports] = useState([]);
  const [meta, setMeta] = useState(null);
  const [categories, setCategories] = useState([]);
  const [category, setCategory] = useState("");
  const [days, setDays] = useState("90");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function loadCategories() {
      try {
        const response = await fetch(`${API_BASE_URL}/api/categories`, { cache: "no-store" });
        const payload = await response.json().catch(() => ({}));
        const list = Array.isArray(payload?.data?.categories) ? payload.data.categories : [];
        if (!cancelled) setCategories(list.filter((item) => item.isActive !== false));
      } catch {
        // Category list is a convenience filter; the map still works without it.
      }
    }
    void loadCategories();
    return () => {
      cancelled = true;
    };
  }, []);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams();
      if (category) params.set("category", category);
      if (days) params.set("days", days);
      const response = await fetch(`${API_BASE_URL}/api/map/reports?${params.toString()}`, {
        cache: "no-store",
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(payload?.message || "Unable to load the community map.");
      setReports(Array.isArray(payload?.data?.reports) ? payload.data.reports : []);
      setMeta(payload?.data?.meta || null);
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setLoading(false);
    }
  }, [category, days]);

  useEffect(() => {
    void load();
  }, [load]);

  const legend = useMemo(
    () => [
      { label: "Open", color: "#9c654d" },
      { label: "In progress", color: "#b08a2e" },
      { label: "Resolved", color: "#187a58" },
    ],
    [],
  );

  return (
    <main className="min-h-screen bg-[#f2f7f3] px-5 py-10 text-[#173c32] sm:px-8">
      <div className="mx-auto max-w-6xl">
        <Link href="/" className="inline-flex items-center gap-2 font-semibold text-[#187a58] hover:text-[#126448]">
          <ArrowLeft className="h-4 w-4" aria-hidden="true" /> Back to MtaaFix
        </Link>

        <header className="mt-6 flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-[#187a58]">Public accountability</p>
            <h1 className="mt-2 text-3xl font-bold tracking-tight">Community map</h1>
            <p className="mt-2 max-w-2xl text-sm leading-7 text-[#66776f]">
              Every pin is a report filed by a resident. Locations are deliberately approximate, and no
              reporter details are shown. Select a pin to see its status.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <label className="sr-only" htmlFor="map-category">
              Filter by category
            </label>
            <div className="flex items-center gap-2 rounded-xl border border-[#cbd6cf] bg-white px-3 py-2">
              <Filter className="h-4 w-4 text-[#66776f]" aria-hidden="true" />
              <select
                id="map-category"
                value={category}
                onChange={(event) => setCategory(event.target.value)}
                className="bg-transparent text-sm outline-none"
              >
                <option value="">All categories</option>
                {categories.map((item) => (
                  <option key={item.id || item.name} value={item.name}>
                    {item.name}
                  </option>
                ))}
              </select>
            </div>
            <select
              aria-label="Time range"
              value={days}
              onChange={(event) => setDays(event.target.value)}
              className="rounded-xl border border-[#cbd6cf] bg-white px-3 py-2 text-sm outline-none"
            >
              <option value="30">Last 30 days</option>
              <option value="90">Last 90 days</option>
              <option value="365">Last year</option>
            </select>
          </div>
        </header>

        {error && (
          <div className="mt-5 rounded-xl border border-[#e7c9bb] bg-[#fff4ee] p-4 text-sm text-[#7d4435]" role="alert">
            {error}
          </div>
        )}

        <div className="mt-6 grid gap-4 sm:grid-cols-3">
          {[
            ["Reports shown", meta?.returned ?? reports.length],
            ["Open", meta?.open ?? 0],
            ["Resolved", meta?.resolved ?? 0],
          ].map(([label, value]) => (
            <div key={label} className="rounded-xl border border-[#e0e9e2] bg-white p-4">
              <p className="text-xs uppercase tracking-wide text-[#66776f]">{label}</p>
              <p className="mt-1 text-2xl font-bold">{value}</p>
            </div>
          ))}
        </div>

        <div className="relative mt-6">
          {loading && (
            <div className="absolute inset-0 z-10 flex items-center justify-center rounded-2xl bg-white/60">
              <Loader2 className="mr-2 h-5 w-5 animate-spin text-[#187a58]" aria-hidden="true" /> Loading reports…
            </div>
          )}
          <MapCanvas reports={reports} />
        </div>

        <div className="mt-4 flex flex-wrap items-center gap-4 text-xs text-[#66776f]">
          {legend.map((item) => (
            <span key={item.label} className="inline-flex items-center gap-1.5">
              <span className="h-3 w-3 rounded-full" style={{ backgroundColor: item.color }} />
              {item.label}
            </span>
          ))}
          <span className="inline-flex items-center gap-1">
            <MapPin className="h-3.5 w-3.5" aria-hidden="true" />
            Pins are accurate to about 110 m (≈1.1 km for anonymous reports).
          </span>
        </div>

        <section className="mt-8">
          <h2 className="text-lg font-semibold">Reports without a pin</h2>
          <p className="mt-1 text-sm text-[#66776f]">
            Some reports are filed by landmark or ward only. They still move through the same workflow.
          </p>
          {reports.length === 0 && !loading ? (
            <p className="mt-3 text-sm text-[#66776f]">No located reports match these filters.</p>
          ) : (
            <ul className="mt-3 grid gap-2 sm:grid-cols-2">
              {reports.slice(0, 8).map((report) => (
                <li key={report.id} className="rounded-lg border border-[#e0e9e2] bg-white px-4 py-3 text-sm">
                  <p className="font-medium">{report.subCategory || report.category}</p>
                  <p className="mt-0.5 text-xs text-[#66776f]">
                    {report.ward || "Ward not set"} · {STATUS_LABELS[report.status] || report.status}
                    {report.corroborationCount > 0 ? ` · ${report.corroborationCount} confirmed` : ""}
                  </p>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </main>
  );
}
