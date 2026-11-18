// daily-digest: a markdown digest of what's new on your topics, from Keenable Monitors.
//
//   KEENABLE_API_KEY=keen_... npm start                     # topics.json -> digest-YYYY-MM-DD.md
//   KEENABLE_API_KEY=keen_... npm start -- --topics my.json --out today.md
//
// Polling, no server needed: run it from cron or a scheduled CI job. For each topic it finds or
// creates a monitor, reads hits newest-first and stops at the last hit it already reported
// (kept in digest-state.json), so every page shows up in exactly one digest.
// Optional: DIGEST_WEBHOOK_URL posts the digest to Slack/Discord-style incoming webhooks.
import { existsSync } from "node:fs";
import { readFile, writeFile } from "node:fs/promises";
import { findOrCreateMonitor, monitorHits, type MonitorHit } from "./keenable-http.js";

interface Topic { query: string; min_importance?: number }
interface State { [query: string]: { monitorId: string; lastHitId?: string } }

const args = process.argv.slice(2);
const flag = (name: string, dflt: string) => (args.includes(name) ? args[args.indexOf(name) + 1] : dflt);
const today = new Date().toISOString().slice(0, 10);
const topicsFile = flag("--topics", "topics.json");
const outFile = flag("--out", `digest-${today}.md`);
const stateFile = flag("--state", "digest-state.json");

const { topics } = JSON.parse(await readFile(topicsFile, "utf8")) as { topics: Topic[] };
const state: State = existsSync(stateFile) ? JSON.parse(await readFile(stateFile, "utf8")) : {};

const sections: string[] = [];
let total = 0;
for (const topic of topics) {
  const { monitor, created } = await findOrCreateMonitor(topic.query, {
    metadata: { source: "keenable-cookbook/daily-digest" },
  });
  const prev = state[topic.query];
  const hits: MonitorHit[] = await monitorHits(monitor.id, {
    limit: 100,
    minImportance: topic.min_importance,
    stopAt: prev?.monitorId === monitor.id ? prev.lastHitId : undefined,
  });
  // Advance the bookmark to the newest hit, even if it's below min_importance next time.
  state[topic.query] = { monitorId: monitor.id, lastHitId: hits[0]?.id ?? prev?.lastHitId };

  let body: string;
  if (!hits.length) {
    body = created
      ? "_New monitor: the first pages arrive within minutes to hours. Monitors never backfill._"
      : "_Nothing new._";
  } else {
    total += hits.length;
    body = [...hits]
      .sort((a, b) => (b.importance ?? 0) - (a.importance ?? 0) || (b.matched_at ?? "").localeCompare(a.matched_at ?? ""))
      .map((h) => {
        const stars = "★".repeat(h.importance ?? 0);
        const more = h.same_story ? ` _(+${h.same_story} similar)_` : "";
        return `- ${stars} [${h.title ?? h.url}](${h.url})${more}${h.summary ? `\n  ${h.summary}` : ""}`;
      })
      .join("\n");
  }
  sections.push(`## ${topic.query}\n\n${body}`);
}

const digest = `# Digest for ${today}\n\n${total} new page(s) across ${topics.length} topic(s).\n\n${sections.join("\n\n")}\n`;
await writeFile(stateFile, JSON.stringify(state, null, 2) + "\n");
if (!total && existsSync(outFile)) {
  console.log(`nothing new; kept the existing ${outFile}`);
} else {
  await writeFile(outFile, digest);
  console.log(`wrote ${outFile} (${total} new pages)`);
}

const hook = process.env.DIGEST_WEBHOOK_URL;
if (hook && total) {
  const res = await fetch(hook, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: digest.slice(0, 3900), content: digest.slice(0, 1990) }), // Slack | Discord
  });
  console.log(`posted to DIGEST_WEBHOOK_URL: HTTP ${res.status}`);
}
