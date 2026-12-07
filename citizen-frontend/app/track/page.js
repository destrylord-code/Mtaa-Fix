"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { AlertTriangle, ArrowLeft, CheckCircle, Clock, KeyRound, MapPin } from "lucide-react";

const API_BASE_URL = (process.env.NEXT_PUBLIC_API_URL || "").replace(/\/+$/, "");

const STATUS_LABELS = {
  SUBMITTED: "Submitted",
  UNDER_REVIEW: "Under review",
  NEEDS_MORE_INFO: "More information needed",
  VERIFIED: "Verified",
  ASSIGNED: "Assigned to a team",
  ACKNOWLEDGED: "Acknowledged",
  INSPECTION_IN_PROGRESS: "Inspection in progress",
  IN_PROGRESS: "Work in progress",
  AWAITING_EXTERNAL_AGENCY: "Awaiting another agency",
  RESOLUTION_SUBMITTED: "Resolution submitted",
  AWAITING_CITIZEN_VERIFICATION: "Awaiting your confirmation",
  RESOLVED: "Resolved — awaiting your confirmation",
  CLOSED: "Closed",
  REOPENED: "Reopened",
  REJECTED: "Rejected",
  DUPLICATE: "Duplicate",
  CANCELLED: "Cancelled",
  ESCALATED: "Escalated",
};

function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function TrackReport() {
  const searchParams = useSearchParams();
  const prefilledCode = (searchParams.get("code") || "").toUpperCase();

  const [referenceCode, setReferenceCode] = useState(prefilledCode);
  const [trackingKey, setTrackingKey] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [decisionBusy, setDecisionBusy] = useState("");
  const [decisionMessage, setDecisionMessage] = useState("");
  const [reason, setReason] = useState("");

  useEffect(() => {
    if (!prefilledCode || typeof window === "undefined") return;
    const saved = window.sessionStorage.getItem(`mtaa_tracking_${prefilledCode}`);
    if (saved) setTrackingKey(saved);
  }, [prefilledCode]);

  async function lookup(event) {
    if (event) event.preventDefault();
    setLoading(true);
    setError("");
    setDecisionMessage("");
    setResult(null);
    try {
      const response = await fetch(`${API_BASE_URL}/api/reports/track`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          referenceCode: referenceCode.trim().toUpperCase(),
          trackingKey: trackingKey.trim(),
        }),
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(payload?.message || "Unable to look up that report.");
      setResult(payload?.data || null);
    } catch (lookupError) {
      setError(lookupError.message);
    } finally {
      setLoading(false);
    }
  }

  async function decide(decision) {
    setDecisionBusy(decision);
    setDecisionMessage("");
    try {
      const response = await fetch(`${API_BASE_URL}/api/reports/track/resolution`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          referenceCode: referenceCode.trim().toUpperCase(),
          trackingKey: trackingKey.trim(),
          decision,
          ...(decision === "REJECT" ? { reason: reason.trim() } : {}),
        }),
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(payload?.message || "Unable to record your decision.");
      setResult((current) => ({ ...(current || {}), report: payload?.data?.report || current?.report }));
      setDecisionMessage(payload?.message || "Recorded.");
      setReason("");
    } catch (decisionError) {
      setDecisionMessage(decisionError.message);
    } finally {
      setDecisionBusy("");
    }
  }

  const report = result?.report || null;
  const awaitingDecision = report?.status === "RESOLVED";

  return (
    <main className="min-h-screen bg-[#f2f7f3] px-5 py-10 text-[#173c32] sm:px-8">
      <div className="mx-auto max-w-2xl">
        <Link href="/" className="inline-flex items-center gap-2 font-semibold text-[#187a58] hover:text-[#126448]">
          <ArrowLeft className="h-4 w-4" aria-hidden="true" /> Back to MtaaFix
        </Link>

        <section className="mt-8 rounded-3xl border border-[#e0e9e2] bg-white p-6 shadow-sm sm:p-9">
          <p className="text-xs font-bold uppercase tracking-[0.18em] text-[#187a58]">Anonymous reports</p>
          <h1 className="mt-3 text-3xl font-bold tracking-tight">Track a report</h1>
          <p className="mt-3 text-sm leading-7 text-[#66776f]">
            Enter the reference number you received and the tracking key that was shown once when you
            submitted the report. No account is needed.
          </p>

          <form onSubmit={lookup} className="mt-6 space-y-4">
            <div>
              <label htmlFor="reference-code" className="mb-2 block text-sm font-semibold">
                Reference number
              </label>
              <input
                id="reference-code"
                value={referenceCode}
                onChange={(event) => setReferenceCode(event.target.value.toUpperCase())}
                placeholder="MTAB123"
                required
                maxLength={8}
                className="w-full rounded-xl border border-[#cbd6cf] px-4 py-3 font-mono text-sm uppercase outline-none focus:border-[#187a58] focus:ring-2 focus:ring-[#187a58]/15"
              />
            </div>
            <div>
              <label htmlFor="tracking-key" className="mb-2 block text-sm font-semibold">
                Tracking key
              </label>
              <input
                id="tracking-key"
                value={trackingKey}
                onChange={(event) => setTrackingKey(event.target.value)}
                placeholder="Paste the long key you saved"
                required
                minLength={20}
                className="w-full break-all rounded-xl border border-[#cbd6cf] px-4 py-3 font-mono text-xs outline-none focus:border-[#187a58] focus:ring-2 focus:ring-[#187a58]/15"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-xl bg-[#187a58] px-6 py-3 text-sm font-semibold text-white hover:bg-[#126448] disabled:opacity-60"
            >
              <KeyRound className="h-4 w-4" aria-hidden="true" />
              {loading ? "Looking up…" : "Track report"}
            </button>
          </form>

          {error && (
            <div className="mt-5 rounded-xl border border-[#e7c9bb] bg-[#fff4ee] p-4 text-sm text-[#7d4435]" role="alert">
              {error}
            </div>
          )}

          {report && (
            <div className="mt-8">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <h2 className="text-lg font-semibold">{report.title}</h2>
                  <p className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-[#66776f]">
                    <span className="font-mono">{report.referenceCode}</span>
                    {report.ward && (
                      <span className="inline-flex items-center gap-1">
                        <MapPin className="h-3.5 w-3.5" aria-hidden="true" /> {report.ward}
                      </span>
                    )}
                    <span className="inline-flex items-center gap-1">
                      <Clock className="h-3.5 w-3.5" aria-hidden="true" /> {formatDate(report.createdAt)}
                    </span>
                  </p>
                </div>
                <span className="rounded-full border border-[#cddbd1] bg-[#e6ece3] px-3 py-1 text-xs font-semibold text-[#31543a]">
                  {STATUS_LABELS[report.status] || report.status}
                </span>
              </div>

              {report.resolutionNotes && (
                <div className="mt-5 rounded-xl border border-[#b8d9c4] bg-[#edf7f0] p-4 text-sm text-[#24583d]">
                  <p className="font-semibold">Resolution notes</p>
                  <p className="mt-1 leading-6">{report.resolutionNotes}</p>
                </div>
              )}
              {report.rejectionReason && (
                <div className="mt-5 rounded-xl border border-[#e7c9bb] bg-[#fff4ee] p-4 text-sm text-[#7d4435]">
                  <p className="font-semibold">Reason recorded</p>
                  <p className="mt-1 leading-6">{report.rejectionReason}</p>
                </div>
              )}

              {awaitingDecision && (
                <div className="mt-5 rounded-xl border border-[#b8d9c4] bg-[#edf7f0] p-5">
                  <p className="flex items-center gap-2 text-sm font-semibold text-[#24583d]">
                    <CheckCircle className="h-4 w-4" aria-hidden="true" /> Was the issue fixed?
                  </p>
                  <p className="mt-1 text-xs text-[#31584b]">
                    Confirm to close the report, or explain what is still wrong so the team can return.
                  </p>
                  <textarea
                    value={reason}
                    onChange={(event) => setReason(event.target.value)}
                    rows={3}
                    maxLength={2000}
                    placeholder="If it is not fixed, tell us what still needs doing."
                    className="mt-3 w-full rounded-lg border border-[#cbd6cf] bg-white p-3 text-sm outline-none focus:border-[#187a58]"
                  />
                  <div className="mt-3 flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => decide("ACCEPT")}
                      disabled={Boolean(decisionBusy)}
                      className="rounded-lg bg-[#187a58] px-4 py-2 text-xs font-semibold text-white hover:bg-[#126448] disabled:opacity-60"
                    >
                      {decisionBusy === "ACCEPT" ? "Saving…" : "Yes, it is fixed"}
                    </button>
                    <button
                      type="button"
                      onClick={() => decide("REJECT")}
                      disabled={Boolean(decisionBusy) || reason.trim().length < 5}
                      className="rounded-lg border border-[#9c654d] px-4 py-2 text-xs font-semibold text-[#7d4435] hover:bg-[#f5e9df] disabled:opacity-60"
                    >
                      {decisionBusy === "REJECT" ? "Saving…" : "No, still a problem"}
                    </button>
                  </div>
                  {decisionMessage && (
                    <p className="mt-3 text-xs font-medium text-[#31543a]" role="status">
                      {decisionMessage}
                    </p>
                  )}
                </div>
              )}

              <div className="mt-6">
                <h3 className="text-sm font-semibold">Progress</h3>
                {report.timeline?.length ? (
                  <ol className="mt-3 space-y-3">
                    {report.timeline.map((entry, index) => (
                      <li key={`${entry.status}-${index}`} className="flex gap-3">
                        <span className="mt-1 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-[#e6ece3] text-xs font-semibold text-[#31543a]">
                          {index + 1}
                        </span>
                        <div>
                          <p className="text-sm font-semibold">{STATUS_LABELS[entry.status] || entry.status}</p>
                          <p className="text-xs text-[#66776f]">
                            {formatDate(entry.at)}
                            {entry.note ? ` · ${entry.note}` : ""}
                          </p>
                        </div>
                      </li>
                    ))}
                  </ol>
                ) : (
                  <p className="mt-2 text-sm text-[#66776f]">No progress entries yet.</p>
                )}
              </div>

              <p className="mt-6 flex items-start gap-2 rounded-lg bg-[#f5f7f2] p-3 text-xs leading-5 text-[#66776f]">
                <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-[#8b392f]" aria-hidden="true" />
                Keep your tracking key private. Anyone who has both the reference number and the key
                can view this report.
              </p>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}

export default function TrackReportPage() {
  return (
    <Suspense fallback={<main className="min-h-screen bg-[#f2f7f3]" />}>
      <TrackReport />
    </Suspense>
  );
}
