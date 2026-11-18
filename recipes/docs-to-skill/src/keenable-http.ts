// Small HTTP helpers for what the TypeScript SDK (keenable 0.1.4) doesn't cover yet:
// fetch with `prompt` / `live` / `max_chars`, and Monitors. Docs: https://docs.keenable.ai/llms.txt
const BASE = (process.env.KEENABLE_API_URL ?? "https://api.keenable.ai").replace(/\/$/, "");
const KEY = process.env.KEENABLE_API_KEY ?? "";

export class KeenableHttpError extends Error {
  constructor(public status: number, public code: string | undefined, message: string) {
    super(`HTTP ${status}${code ? ` ${code}` : ""}: ${message}`);
  }
}

async function call<T>(method: string, path: string, init: { body?: unknown; headers?: Record<string, string>; title?: string } = {}): Promise<T> {
  const headers: Record<string, string> = { ...init.headers };
  if (KEY) headers["X-API-Key"] = KEY;
  else headers["X-Keenable-Title"] = init.title ?? "Keenable Cookbook";
  if (init.body !== undefined) headers["Content-Type"] = "application/json";
  for (let attempt = 0; ; attempt++) {
    const res = await fetch(BASE + path, { method, headers, body: init.body === undefined ? undefined : JSON.stringify(init.body) });
    if (res.ok) return (await res.json()) as T;
    const err = (await res.json().catch(() => ({}))) as { code?: string; message?: string; error?: string };
    // Retry rate limits and transient upstream errors; never 400/401/402/403/404/422.
    if ((res.status === 429 || res.status >= 500) && attempt < 3) {
      const wait = Number(res.headers.get("retry-after")) || 2 ** attempt;
      await new Promise((r) => setTimeout(r, wait * 1000));
      continue;
    }
    throw new KeenableHttpError(res.status, err.code, err.message ?? err.error ?? res.statusText);
  }
}

export interface FetchedPage { url: string; title?: string; content: string; published_at?: number }

/** Fetch a page as markdown. With `prompt`, `content` is only the answer to it. Keyless works. */
export function fetchPage(url: string, opts: { prompt?: string; live?: boolean; maxChars?: number; title?: string } = {}): Promise<FetchedPage> {
  const q = new URLSearchParams({ url });
  if (opts.prompt) q.set("prompt", opts.prompt);
  if (opts.live) q.set("live", "true");
  if (opts.maxChars) q.set("max_chars", String(opts.maxChars));
  return call("GET", `/v1/fetch${KEY ? "" : "/public"}?${q}`, { title: opts.title });
}

// ---- Monitors (API key required) ------------------------------------------------------------

export interface Monitor {
  id: string;
  name: string | null;
  status: "active" | "paused" | "disabled" | "completed";
  search: { query: string };
  schedule: unknown;
  webhook: { url: string; events: string[]; secret?: string } | null;
}
export interface MonitorHit {
  id: string; url: string; title: string | null; summary: string | null; importance: number | null;
  published_at: string | null; matched_at: string | null; same_story: number;
}
interface List<T> { data: T[]; has_more: boolean; next_cursor: string | null }

function requireKey(): void {
  if (!KEY) throw new Error("Set KEENABLE_API_KEY. Monitors needs an API key: https://docs.keenable.ai/api-keys");
}

export async function listMonitors(): Promise<Monitor[]> {
  requireKey();
  const out: Monitor[] = [];
  let cursor: string | null = null;
  do {
    const page: List<Monitor> = await call("GET", `/v1/monitors?limit=100${cursor ? `&cursor=${cursor}` : ""}`);
    out.push(...page.data);
    cursor = page.has_more ? page.next_cursor : null;
  } while (cursor);
  return out;
}

/** Reuse an active monitor with the same topic, otherwise create one (idempotently). */
export async function findOrCreateMonitor(query: string, extra: Record<string, unknown> = {}): Promise<{ monitor: Monitor; created: boolean }> {
  const q = query.trim().toLowerCase();
  const existing = (await listMonitors()).find((m) => m.status === "active" && m.search.query.trim().toLowerCase() === q);
  if (existing) return { monitor: existing, created: false };
  const body = { name: query, search: { query }, ...extra };
  const { createHash } = await import("node:crypto");
  const key = "cookbook-" + createHash("sha256").update(JSON.stringify(body)).digest("hex").slice(0, 32);
  const monitor = await call<Monitor>("POST", "/v1/monitors", { body, headers: { "Idempotency-Key": key } });
  return { monitor, created: true };
}

/** Accepted pages, newest first, stopping at `stopAt` (the last hit id you already processed). */
export async function monitorHits(id: string, opts: { limit?: number; minImportance?: number; stopAt?: string } = {}): Promise<MonitorHit[]> {
  requireKey();
  const limit = opts.limit ?? 100;
  const out: MonitorHit[] = [];
  let cursor: string | null = null;
  do {
    const q = new URLSearchParams({ limit: String(Math.min(100, limit - out.length)) });
    if (opts.minImportance) q.set("min_importance", String(opts.minImportance));
    if (cursor) q.set("cursor", cursor);
    const page: List<MonitorHit> = await call("GET", `/v1/monitors/${id}/hits?${q}`);
    for (const hit of page.data) {
      if (hit.id === opts.stopAt) return out;
      out.push(hit);
    }
    cursor = page.has_more ? page.next_cursor : null;
  } while (cursor && out.length < limit);
  return out;
}
