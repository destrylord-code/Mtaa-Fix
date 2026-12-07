"use client";

import { useEffect, useState } from "react";
import { Award, Loader2, Sparkles, TrendingUp } from "lucide-react";

const API_BASE_URL = (process.env.NEXT_PUBLIC_API_URL || "").replace(/\/+$/, "");

/**
 * Civic impact panel.
 *
 * Shows the resident their own contribution ledger: points, level, badges and
 * the most recent entries. Everything shown comes from GET
 * /api/contributions/me — there are no client-side point calculations, so the
 * numbers cannot drift from what the county recorded.
 */
export default function CivicImpact({ token }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoading(true);
      setError("");
      try {
        const response = await fetch(`${API_BASE_URL}/api/contributions/me`, {
          headers: { Authorization: `Bearer ${token}` },
          cache: "no-store",
        });
        const payload = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(payload?.message || "Unable to load your civic impact.");
        if (!cancelled) setData(payload?.data || null);
      } catch (loadError) {
        if (!cancelled) setError(loadError.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    if (token) void load();
    return () => {
      cancelled = true;
    };
  }, [token]);

  if (loading) {
    return (
      <div className="flex items-center gap-3 rounded-xl border border-[#dce2d8] bg-[#fdfdf9] p-6 text-sm text-[#687468]">
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" /> Loading your civic impact…
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-xl border border-[#f1c9c2] bg-[#fff3f0] p-6 text-sm text-[#8b392f]" role="alert">
        {error}
      </div>
    );
  }

  const reputation = data?.reputation;
  if (!reputation) return null;
  const level = reputation.level || {};
  const progress =
    level.nextLevel && level.pointsToNextLevel >= 0
      ? Math.min(
          100,
          Math.round(
            ((reputation.points - level.minPoints) /
              Math.max(1, level.nextLevel.minPoints - level.minPoints)) *
              100,
          ),
        )
      : 100;

  return (
    <div className="space-y-6">
      <section className="rounded-xl border border-[#dce2d8] bg-[#fdfdf9] p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-[#55745c]">Your civic standing</p>
            <h2 className="mt-1 text-2xl font-bold text-[#173c32]">{reputation.pseudonym}</h2>
            <p className="mt-1 text-sm text-[#687468]">
              Neighbours and county teams see this pseudonym, never your name or phone number.
            </p>
          </div>
          <div className="rounded-xl border border-[#dce2d8] bg-white px-6 py-4 text-center">
            <p className="flex items-center justify-center gap-1 text-xs font-semibold uppercase tracking-wide text-[#55745c]">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" /> Points
            </p>
            <p className="mt-1 text-3xl font-bold text-[#173c32]">{reputation.points}</p>
          </div>
        </div>

        <div className="mt-6">
          <div className="flex items-center justify-between text-sm">
            <span className="font-semibold text-[#244637]">{level.label}</span>
            {level.nextLevel ? (
              <span className="text-xs text-[#687468]">
                {level.pointsToNextLevel} point(s) to {level.nextLevel.label}
              </span>
            ) : (
              <span className="text-xs text-[#187a58]">Highest level reached</span>
            )}
          </div>
          <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-[#e8eee9]">
            <div className="h-full rounded-full bg-[#187a58]" style={{ width: `${progress}%` }} />
          </div>
        </div>

        <dl className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
          {[
            ["Reports", reputation.counts?.reportsSubmitted ?? 0],
            ["Verified", reputation.counts?.reportsVerified ?? 0],
            ["Confirmations", reputation.counts?.corroborationsUpheld ?? 0],
            ["Resolutions", reputation.counts?.resolutionsConfirmed ?? 0],
          ].map(([label, value]) => (
            <div key={label} className="rounded-lg border border-[#eef1e9] bg-white p-3">
              <dt className="text-xs text-[#687468]">{label}</dt>
              <dd className="mt-1 text-xl font-semibold text-[#173c32]">{value}</dd>
            </div>
          ))}
        </dl>
      </section>

      <section className="rounded-xl border border-[#dce2d8] bg-[#fdfdf9] p-6">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-[#173c32]">
          <Award className="h-5 w-5" aria-hidden="true" /> Badges
        </h3>
        <p className="mt-1 text-sm text-[#687468]">
          Earned automatically from verified contributions. Nothing here can be bought or claimed.
        </p>
        <ul className="mt-4 grid gap-3 sm:grid-cols-2">
          {(reputation.badges || []).map((badge) => (
            <li
              key={badge.key}
              className={`rounded-lg border p-4 ${
                badge.earned ? "border-[#b8d9c4] bg-[#edf7f0]" : "border-[#eef1e9] bg-white"
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <p className={`text-sm font-semibold ${badge.earned ? "text-[#187a58]" : "text-[#59675b]"}`}>
                  {badge.label}
                </p>
                <span className="text-xs text-[#687468]">
                  {badge.progress}/{badge.target}
                </span>
              </div>
              <p className="mt-1 text-xs text-[#687468]">{badge.description}</p>
            </li>
          ))}
        </ul>
      </section>

      <section className="rounded-xl border border-[#dce2d8] bg-[#fdfdf9] p-6">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-[#173c32]">
          <TrendingUp className="h-5 w-5" aria-hidden="true" /> Recent activity
        </h3>
        {(reputation.recentEvents || []).length === 0 ? (
          <p className="mt-3 text-sm text-[#687468]">
            No contributions yet. Report an issue or confirm a neighbour&apos;s report to start earning points.
          </p>
        ) : (
          <ul className="mt-4 divide-y divide-[#eef1e9]">
            {reputation.recentEvents.map((event) => (
              <li key={event.id} className="flex items-center justify-between gap-3 py-3">
                <div>
                  <p className="text-sm font-medium text-[#243329]">{event.note || event.type}</p>
                  <p className="text-xs text-[#687468]">
                    {new Date(event.createdAt).toLocaleDateString("en-KE", {
                      day: "numeric",
                      month: "short",
                      year: "numeric",
                    })}
                  </p>
                </div>
                <span className="text-sm font-semibold text-[#187a58]">+{event.points}</span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
