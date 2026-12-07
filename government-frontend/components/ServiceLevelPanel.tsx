"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "../lib/api";

/**
 * Service-level performance.
 *
 * Reads GET /api/dashboard/sla, which the API scopes to the signed-in officer's
 * jurisdiction. Figures are computed from the same report set the dashboard
 * lists, so the two cannot disagree.
 */

type SlaMetrics = {
  totalReports: number;
  openReports: number;
  resolvedReports: number;
  withinTarget: number;
  resolvedLate: number;
  breachedOpen: number;
  atRisk: number;
  complianceRate: number | null;
  averageResolutionHours: number | null;
  fallbackTargetHours: number;
  generatedAt: string;
  breaches: Array<{
    reportId: string;
    referenceCode: string | null;
    title: string;
    category: string;
    ward: string | null;
    hoursOverdue: number;
    dueAt: string;
  }>;
  byDepartment: Array<{
    key: string;
    label: string;
    total: number;
    open: number;
    withinTarget: number;
    late: number;
    breachedOpen: number;
  }>;
};

const pct = (value: number | null) =>
  value === null || Number.isNaN(value) ? "—" : `${value}%`;

export default function ServiceLevelPanel() {
  const [metrics, setMetrics] = useState<SlaMetrics | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const payload = await apiFetch("/api/dashboard/sla");
        if (!cancelled) setMetrics(payload?.data || null);
      } catch (loadError) {
        if (!cancelled) setError(loadError instanceof Error ? loadError.message : "Unable to load service levels.");
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  if (error) {
    return (
      <section className="rounded-xl border border-[#f1c9c2] bg-[#fff3f0] p-5 text-sm text-[#8b392f]">
        Service-level data could not be loaded: {error}
      </section>
    );
  }

  if (!metrics) {
    return (
      <section className="rounded-xl border border-[#dce2d8] bg-[#fdfdf9] p-5 text-sm text-[#687468]">
        Loading service-level performance…
      </section>
    );
  }

  const headline = [
    { label: "SLA compliance", value: pct(metrics.complianceRate), tone: "text-[#187a58]" },
    { label: "Breached (open)", value: String(metrics.breachedOpen), tone: "text-[#8b392f]" },
    { label: "At risk (24h)", value: String(metrics.atRisk), tone: "text-[#66572f]" },
    {
      label: "Avg resolution",
      value:
        metrics.averageResolutionHours === null
          ? "—"
          : `${metrics.averageResolutionHours} h`,
      tone: "text-[#173c32]",
    },
  ];

  return (
    <section className="rounded-xl border border-[#dce2d8] bg-[#fdfdf9] p-6">
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[#dce2d8] pb-4">
        <div>
          <h3 className="text-lg font-semibold text-[#173c32]">Service-level performance</h3>
          <p className="mt-1 text-sm text-[#687468]">
            Targets come from category service policies, with a {metrics.fallbackTargetHours}-hour fallback.
            Figures cover the reports in your jurisdiction.
          </p>
        </div>
        <span className="text-xs text-[#687468]">
          {new Date(metrics.generatedAt).toLocaleString("en-KE", {
            day: "2-digit",
            month: "short",
            hour: "2-digit",
            minute: "2-digit",
          })}
        </span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 lg:grid-cols-4">
        {headline.map((item) => (
          <div key={item.label} className="rounded-lg border border-[#dce2d8] bg-white p-4">
            <p className="text-xs uppercase tracking-wide text-[#687468]">{item.label}</p>
            <p className={`mt-1 text-2xl font-bold ${item.tone}`}>{item.value}</p>
          </div>
        ))}
      </div>

      <div className="mt-5 grid gap-4 lg:grid-cols-2">
        <div className="rounded-lg border border-[#dce2d8] bg-white p-4">
          <h4 className="text-sm font-semibold text-[#173c32]">Open breaches</h4>
          {metrics.breaches.length === 0 ? (
            <p className="mt-2 text-sm text-[#687468]">No report is past its service target.</p>
          ) : (
            <ul className="mt-2 space-y-2">
              {metrics.breaches.map((breach) => (
                <li key={breach.reportId} className="text-sm">
                  <p className="font-medium text-[#243329]">
                    {breach.referenceCode ? `${breach.referenceCode} · ` : ""}
                    {breach.category}
                  </p>
                  <p className="text-xs text-[#687468]">
                    {breach.ward || "Ward not set"} · {breach.hoursOverdue} h overdue
                  </p>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="rounded-lg border border-[#dce2d8] bg-white p-4">
          <h4 className="text-sm font-semibold text-[#173c32]">By department</h4>
          {metrics.byDepartment.length === 0 ? (
            <p className="mt-2 text-sm text-[#687468]">No reports in scope yet.</p>
          ) : (
            <ul className="mt-2 space-y-2">
              {metrics.byDepartment.slice(0, 5).map((row) => (
                <li key={row.key} className="flex items-center justify-between gap-3 text-sm">
                  <span className="truncate text-[#243329]">{row.label}</span>
                  <span className="shrink-0 text-xs text-[#687468]">
                    {row.total} report(s) · {row.withinTarget} on time · {row.breachedOpen} breached
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  );
}
