"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ArrowLeft, Copy, KeyRound } from "lucide-react";

const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_URL || ""
).replace(/\/+$/, "");

const initialForm = {
  title: "",
  category: "",
  location: "",
  description: "",
};

export default function GuestReportPage() {
  const [form, setForm] = useState(initialForm);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [reportId, setReportId] = useState("");
  const [tracking, setTracking] = useState(null);
  const [copied, setCopied] = useState(false);
  const [categories, setCategories] = useState([]);
  const [categoriesLoading, setCategoriesLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    async function loadCategories() {
      try {
        const response = await fetch(`${API_BASE_URL}/api/categories`, { cache: "no-store" });
        const result = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(result.message || "Unable to load issue categories.");
        const list = Array.isArray(result?.data?.categories) ? result.data.categories : [];
        if (!cancelled) setCategories(list.filter((category) => category.isActive !== false));
      } catch (loadError) {
        if (!cancelled) setError(loadError.message || "Unable to load issue categories.");
      } finally {
        if (!cancelled) setCategoriesLoading(false);
      }
    }
    void loadCategories();
    return () => { cancelled = true; };
  }, []);

  function updateField(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSubmitting(true);
    setError("");
    setReportId("");
    setTracking(null);
    setCopied(false);

    try {
      if (!form.category) {
        throw new Error("Please choose an issue category.");
      }
      const response = await fetch(`${API_BASE_URL}/api/reports/guest`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: form.title.trim(),
          category: form.category,
          location: form.location.trim(),
          description: form.description.trim(),
        }),
      });
      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(result.message || "Unable to submit your report. Please try again.");
      }

      const submittedReport = result?.data?.report;
      const submittedRef =
        submittedReport?.referenceCode || submittedReport?.reference || submittedReport?.id;
      if (!submittedRef) {
        throw new Error("The report was submitted, but no reference number was returned.");
      }

      setReportId(submittedRef);
      const issued = result?.data?.tracking || null;
      setTracking(issued);
      // Remember the key for this browser tab so the tracking page can offer
      // one-click lookup. It is never written to the URL or to the server.
      if (issued?.trackingKey && typeof window !== "undefined") {
        window.sessionStorage.setItem(`mtaa_tracking_${submittedRef}`, issued.trackingKey);
      }
      setForm(initialForm);
    } catch (submitError) {
      setError(submitError.message || "Unable to submit your report. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#f2f7f3] px-5 py-10 text-[#173c32] sm:px-8">
      <div className="mx-auto max-w-2xl">
        <Link
          href="/"
          className="inline-flex items-center gap-2 font-semibold text-[#187a58] hover:text-[#126448]"
        >
          <ArrowLeft className="w-4 h-4" aria-hidden="true" /> Back to MtaaFix
        </Link>

        <section className="mt-8 rounded-3xl border border-[#e0e9e2] bg-white p-6 shadow-sm sm:p-9">
          <p className="text-xs font-bold uppercase tracking-[0.18em] text-[#187a58]">
            Anonymous community report
          </p>
          <h1 className="mt-3 text-3xl font-bold tracking-tight">
            Report an issue
          </h1>
          <p className="mt-3 text-sm leading-7 text-[#66776f]">
            Tell local authorities what happened and where. You do not need to
            create an account, and this form does not ask for your name or
            contact details.
          </p>

          {reportId && (
            <div
              className="mt-6 rounded-xl border border-[#b8d9c4] bg-[#edf7f0] p-4 text-sm leading-6 text-[#24583d]"
              role="status"
            >
              <p className="font-semibold">Your report was submitted.</p>
              <p className="mt-1">
                Reference number: <span className="font-mono">{reportId}</span>
              </p>
              {tracking?.trackingKey ? (
                <>
                  <p className="mt-3 text-xs font-semibold uppercase tracking-wide text-[#24583d]">
                    Tracking key (shown once)
                  </p>
                  <p className="mt-1 break-all rounded-lg bg-white/70 px-3 py-2 font-mono text-xs">
                    {tracking.trackingKey}
                  </p>
                  <p className="mt-2 text-xs">
                    Save this key. You need it, together with the reference
                    number, to follow the report and to accept or reject the
                    repair. It cannot be recovered if lost.
                  </p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={async () => {
                        try {
                          await navigator.clipboard.writeText(tracking.trackingKey);
                          setCopied(true);
                        } catch {
                          setCopied(false);
                        }
                      }}
                      className="inline-flex items-center gap-2 rounded-lg border border-[#187a58] px-3 py-2 text-xs font-semibold text-[#126448] hover:bg-white"
                    >
                      <Copy className="h-4 w-4" aria-hidden="true" />
                      {copied ? "Copied" : "Copy tracking key"}
                    </button>
                    <Link
                      href={`/track?code=${encodeURIComponent(reportId)}`}
                      className="inline-flex items-center gap-2 rounded-lg bg-[#187a58] px-3 py-2 text-xs font-semibold text-white hover:bg-[#126448]"
                    >
                      <KeyRound className="h-4 w-4" aria-hidden="true" />
                      Track this report
                    </Link>
                  </div>
                </>
              ) : (
                <p className="mt-1">
                  Keep this reference for your records. This deployment did not
                  return a tracking key, so keep any confirmation message you
                  received.
                </p>
              )}
            </div>
          )}

          {error && (
            <div
              className="mt-6 rounded-xl border border-[#e7c9bb] bg-[#fff4ee] p-4 text-sm leading-6 text-[#7d4435]"
              role="alert"
            >
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-7 space-y-5">
            <div>
              <label htmlFor="guest-title" className="mb-2 block text-sm font-semibold">
                Issue title *
              </label>
              <input
                id="guest-title"
                name="title"
                required
                minLength={3}
                maxLength={150}
                value={form.title}
                onChange={updateField}
                placeholder="e.g. Pothole near the market entrance"
                className="w-full rounded-xl border border-[#cbd6cf] px-4 py-3 text-sm outline-none focus:border-[#187a58] focus:ring-2 focus:ring-[#187a58]/15"
              />
            </div>

            <div>
              <label htmlFor="guest-category" className="mb-2 block text-sm font-semibold">
                Issue category *
              </label>
              <select
                id="guest-category"
                name="category"
                value={form.category}
                onChange={updateField}
                className="w-full rounded-xl border border-[#cbd6cf] bg-white px-4 py-3 text-sm outline-none focus:border-[#187a58] focus:ring-2 focus:ring-[#187a58]/15"
                required
                disabled={categoriesLoading}
              >
                <option value="">{categoriesLoading ? "Loading categories…" : "Select a category"}</option>
                {categories.map((category) => (
                  <option key={category.id || category.name} value={category.name}>{category.name}</option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="guest-location" className="mb-2 block text-sm font-semibold">
                Location *
              </label>
              <input
                id="guest-location"
                name="location"
                required
                minLength={3}
                maxLength={200}
                value={form.location}
                onChange={updateField}
                placeholder="Town, estate, road, or nearby landmark"
                className="w-full rounded-xl border border-[#cbd6cf] px-4 py-3 text-sm outline-none focus:border-[#187a58] focus:ring-2 focus:ring-[#187a58]/15"
              />
            </div>

            <div>
              <label htmlFor="guest-description" className="mb-2 block text-sm font-semibold">
                Description *
              </label>
              <textarea
                id="guest-description"
                name="description"
                required
                minLength={10}
                maxLength={5000}
                rows={6}
                value={form.description}
                onChange={updateField}
                placeholder="Describe the issue and how it affects the community."
                className="w-full resize-y rounded-xl border border-[#cbd6cf] px-4 py-3 text-sm leading-6 outline-none focus:border-[#187a58] focus:ring-2 focus:ring-[#187a58]/15"
              />
            </div>

            <p className="text-xs leading-5 text-[#66776f]">
              Submissions are anonymous and limited to help prevent abuse.
              Please do not include personal information in your description.
            </p>

            <button
              type="submit"
              disabled={submitting}
              className="inline-flex min-h-12 w-full items-center justify-center rounded-xl bg-[#187a58] px-6 py-3 text-sm font-semibold text-white transition hover:bg-[#126448] disabled:cursor-not-allowed disabled:opacity-60"
            >
              {submitting ? "Submitting report..." : "Submit Anonymous Report"}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-[#66776f]">
            Want to track reports and receive updates?{" "}
            <Link href="/create-account" className="inline-block py-1 font-semibold text-[#187a58] hover:underline">
              Create an account
            </Link>
          </p>
        </section>
      </div>
    </main>
  );
}
