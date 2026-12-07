"use client";

import { useEffect, useState } from "react";
import { useAuth } from "../../lib/auth-context";
import { apiFetch } from "../../lib/api";
import { AdminShell } from "../components/AdminShell";

/**
 * Platform settings.
 *
 * Values are read from and written to GET/PUT /api/settings, which persists them
 * in the `system_settings` table. There is no browser-storage fallback: if the
 * API cannot be reached the page reports the failure rather than pretending the
 * change was saved.
 */

const GROUPS = [
  {
    title: "Platform identity",
    description: "How the platform identifies itself to residents and in notifications.",
    keys: ["platform.name", "platform.supportEmail"],
  },
  {
    title: "Reporting",
    description: "Controls applied when a resident submits a report.",
    keys: ["reporting.autoRouteEnabled", "reporting.allowGuestReports"],
  },
  {
    title: "Community verification",
    description: "How many independent neighbour confirmations are required.",
    keys: ["community.verificationThreshold", "community.pointsEnabled"],
  },
  {
    title: "Service levels & notifications",
    description: "Fallback service target and transactional notifications.",
    keys: ["sla.defaultHours", "notifications.emailEnabled"],
  },
];

const LABELS = {
  "platform.name": "Platform name",
  "platform.supportEmail": "Support email",
  "reporting.autoRouteEnabled": "Automatic routing",
  "reporting.allowGuestReports": "Allow anonymous reports",
  "community.verificationThreshold": "Confirmations required",
  "community.pointsEnabled": "Award civic points",
  "sla.defaultHours": "Default service target (hours)",
  "notifications.emailEnabled": "Email notifications",
};

function Toggle({ id, checked, onChange, disabled }) {
  return (
    <button
      type="button"
      id={id}
      role="switch"
      aria-checked={checked}
      aria-label={LABELS[id] || id}
      disabled={disabled}
      onClick={() => onChange(!checked)}
      className={`h-6 w-12 shrink-0 rounded-full transition disabled:opacity-50 ${checked ? "bg-[#187a58]" : "bg-[#cbd6c8]"}`}
    >
      <span
        className={`block h-5 w-5 rounded-full bg-white transition-transform ${checked ? "translate-x-6" : "translate-x-1"}`}
      />
    </button>
  );
}

export default function SettingsPage() {
  const { user, loading } = useAuth();
  const [settings, setSettings] = useState(null);
  const [definitions, setDefinitions] = useState([]);
  const [draft, setDraft] = useState({});
  const [loadingSettings, setLoadingSettings] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [savedMessage, setSavedMessage] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoadingSettings(true);
      setError("");
      try {
        const payload = await apiFetch("/api/settings");
        if (cancelled) return;
        setSettings(payload?.data?.settings || null);
        setDefinitions(Array.isArray(payload?.data?.definitions) ? payload.data.definitions : []);
        setDraft(payload?.data?.settings || {});
      } catch (loadError) {
        if (!cancelled) setError(loadError.message);
      } finally {
        if (!cancelled) setLoadingSettings(false);
      }
    }
    if (user) void load();
    return () => {
      cancelled = true;
    };
  }, [user]);

  const changedKeys = Object.keys(draft).filter(
    (key) => settings && String(draft[key]) !== String(settings[key]),
  );

  async function handleSave(event) {
    event.preventDefault();
    if (!changedKeys.length) return;
    setSaving(true);
    setError("");
    setSavedMessage("");
    try {
      const patch = changedKeys.reduce((acc, key) => {
        acc[key] = draft[key];
        return acc;
      }, {});
      const payload = await apiFetch("/api/settings", { method: "PUT", body: patch });
      setSettings(payload?.data?.settings || draft);
      setDraft(payload?.data?.settings || draft);
      setSavedMessage(
        payload?.data?.changed?.length
          ? `Saved ${payload.data.changed.length} setting(s).`
          : "No settings changed.",
      );
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return (
      <AdminShell pageTitle="Settings">
        <div className="mx-auto max-w-5xl p-5 md:p-8">
          <div className="flex items-center gap-3 text-sm text-[#687468]">Loading settings…</div>
        </div>
      </AdminShell>
    );
  }

  if (!user) {
    return (
      <AdminShell pageTitle="Settings">
        <div className="mx-auto max-w-5xl p-5 md:p-8">
          <div className="rounded-xl border border-[#f1c9c2] bg-[#fff3f0] p-5 text-sm text-[#8b392f]">
            <p className="font-bold">No active session. Please sign in to access settings.</p>
          </div>
        </div>
      </AdminShell>
    );
  }

  return (
    <AdminShell pageTitle="Settings">
      <div className="mx-auto max-w-5xl p-5 md:p-8">
        <form onSubmit={handleSave} className="space-y-6">
          <section className="rounded-xl border border-[#dce2d8] bg-white p-6 shadow-sm">
            <h2 className="text-xl font-bold text-[#173c32]">Administrator Profile</h2>
            <p className="mt-1 text-sm text-[#687468]">
              Profile information for the signed-in platform administrator.
            </p>

            <div className="mt-6 grid gap-5 md:grid-cols-2">
              <div>
                <label htmlFor="settings-full-name" className="mb-2 block text-sm font-medium">
                  Full Name
                </label>
                <input
                  id="settings-full-name"
                  type="text"
                  defaultValue={user.name || "—"}
                  readOnly
                  className="w-full rounded-lg border border-[#cbd6c8] bg-[#f5f8f5] px-4 py-3 text-sm"
                />
              </div>

              <div>
                <label htmlFor="settings-email" className="mb-2 block text-sm font-medium">
                  Email Address
                </label>
                <input
                  id="settings-email"
                  type="email"
                  defaultValue={user.email || "—"}
                  readOnly
                  className="w-full rounded-lg border border-[#cbd6c8] bg-[#f5f8f5] px-4 py-3 text-sm"
                />
              </div>

              <div>
                <label htmlFor="settings-role" className="mb-2 block text-sm font-medium">
                  Role
                </label>
                <input
                  id="settings-role"
                  type="text"
                  defaultValue={user.role ? String(user.role).replace(/_/g, " ") : "—"}
                  readOnly
                  className="w-full rounded-lg border border-[#cbd6c8] bg-[#f5f8f5] px-4 py-3 text-sm"
                />
              </div>

              <div>
                <label htmlFor="settings-status" className="mb-2 block text-sm font-medium">
                  Account Status
                </label>
                <span
                  className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ${user.isActive === false ? "bg-[#f0ebd9] text-[#66572f]" : "bg-[#dce8d8] text-[#244637]"}`}
                >
                  {user.isActive === false ? "Inactive" : "Active"}
                </span>
              </div>
            </div>
          </section>

          {error && (
            <div className="rounded-xl border border-[#f1c9c2] bg-[#fff3f0] p-4 text-sm text-[#8b392f]" role="alert">
              {error}
            </div>
          )}

          {loadingSettings && (
            <div className="rounded-xl border border-[#dce2d8] bg-white p-6 text-sm text-[#687468]">
              Loading platform settings…
            </div>
          )}

          {!loadingSettings &&
            GROUPS.map((group) => {
              const keys = group.keys.filter((key) => draft[key] !== undefined);
              if (!keys.length) return null;
              return (
                <section key={group.title} className="rounded-xl border border-[#dce2d8] bg-white p-6 shadow-sm">
                  <h2 className="text-xl font-bold text-[#173c32]">{group.title}</h2>
                  <p className="mt-1 text-sm text-[#687468]">{group.description}</p>

                  <div className="mt-6 space-y-5">
                    {keys.map((key) => {
                      const definition = definitions.find((item) => item.key === key) || {};
                      const value = draft[key];
                      const isBoolean = definition.type === "boolean";
                      const inputId = `setting-${key}`;
                      return (
                        <div key={key} className="flex flex-wrap items-center justify-between gap-4">
                          <div className="max-w-xl">
                            <label htmlFor={inputId} className="font-medium">
                              {LABELS[key] || key}
                            </label>
                            <p className="text-sm text-[#687468]">
                              {definition.description || key}
                              {definition.default !== undefined ? ` Default: ${String(definition.default)}.` : ""}
                            </p>
                          </div>

                          {isBoolean ? (
                            <Toggle
                              id={key}
                              checked={Boolean(value)}
                              disabled={saving}
                              onChange={(next) => setDraft((current) => ({ ...current, [key]: next }))}
                            />
                          ) : (
                            <input
                              id={inputId}
                              type={definition.type === "integer" ? "number" : definition.type === "email" ? "email" : "text"}
                              value={value ?? ""}
                              min={definition.min}
                              max={definition.max}
                              disabled={saving}
                              onChange={(event) =>
                                setDraft((current) => ({
                                  ...current,
                                  [key]: definition.type === "integer" ? Number(event.target.value) : event.target.value,
                                }))
                              }
                              className="w-full max-w-xs rounded-lg border border-[#cbd6c8] px-4 py-2 text-sm"
                            />
                          )}
                        </div>
                      );
                    })}
                  </div>
                </section>
              );
            })}

          <div className="flex flex-wrap items-center justify-end gap-4">
            {savedMessage && <span className="text-sm font-semibold text-[#187a58]">{savedMessage}</span>}
            <button
              type="submit"
              disabled={saving || !changedKeys.length}
              className="rounded-lg bg-[#187a58] px-6 py-3 text-sm font-semibold text-white transition hover:bg-[#126448] disabled:cursor-not-allowed disabled:opacity-60"
            >
              {saving ? "Saving…" : changedKeys.length ? `Save ${changedKeys.length} change(s)` : "Save Settings"}
            </button>
          </div>
        </form>
      </div>
    </AdminShell>
  );
}
