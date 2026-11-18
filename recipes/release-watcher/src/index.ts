// release-watcher: get told when a library ships a release, with the breaking changes already
// pulled out. Monitors + Fetch.
//
//   npm start -- --check            # print the latest release notes now (keyless, no monitor)
//   KEENABLE_API_KEY=keen_... npm start
//
// For each library in libraries.json a monitor watches "new release of <name>". When it has new
// hits, the recipe fetches the changelog live with a `prompt` and keeps only the breaking changes
// and upgrade steps, then writes releases-YYYY-MM-DD.md. State lives in release-state.json.
import { existsSync } from "node:fs";
import { readFile, writeFile } from "node:fs/promises";
import { fetchPage, findOrCreateMonitor, monitorHits, KeenableHttpError } from "./keenable-http.js";

interface Library { name: string; changelog: string }
const TITLE = "Keenable Cookbook: release-watcher";
const args = process.argv.slice(2);
const checkOnly = args.includes("--check");
const libsFile = args.includes("--libraries") ? args[args.indexOf("--libraries") + 1] : "libraries.json";
const stateFile = "release-state.json";
const today = new Date().toISOString().slice(0, 10);

const { libraries } = JSON.parse(await readFile(libsFile, "utf8")) as { libraries: Library[] };
const state: Record<string, { monitorId: string; lastHitId?: string }> = existsSync(stateFile)
  ? JSON.parse(await readFile(stateFile, "utf8"))
  : {};

const PROMPT = (name: string) =>
  `This is the release history of ${name}. For the most recent stable release only, reply in markdown:
first line "**<version>** (<release date>)", then "Breaking changes:" as bullets (or "- none"),
then "Upgrade steps:" as bullets (or "- none"), then "Highlights:" with at most 3 bullets (leave Highlights out if the page lists none).
Keep exact API names and flags. Skip pre-releases, canaries and release candidates.`;

async function releaseNotes(lib: Library): Promise<string> {
  try {
    return (await fetchPage(lib.changelog, { prompt: PROMPT(lib.name), live: true, title: TITLE })).content.trim();
  } catch (e) {
    if (e instanceof KeenableHttpError && e.status !== 429 && e.status !== 402) return `_Could not read ${lib.changelog} (${e.message})._`;
    throw e;
  }
}

const sections: string[] = [];
for (const lib of libraries) {
  if (checkOnly) {
    sections.push(`## ${lib.name}\n\n${await releaseNotes(lib)}\n\nSource: ${lib.changelog}`);
    continue;
  }
  const { monitor, created } = await findOrCreateMonitor(`new release or version announcement of ${lib.name}`, {
    metadata: { source: "keenable-cookbook/release-watcher", library: lib.name },
  });
  const prev = state[lib.name];
  const hits = await monitorHits(monitor.id, { limit: 20, stopAt: prev?.monitorId === monitor.id ? prev.lastHitId : undefined });
  state[lib.name] = { monitorId: monitor.id, lastHitId: hits[0]?.id ?? prev?.lastHitId };
  if (created) console.log(`${lib.name}: monitor ${monitor.id} created; it reports releases from now on.`);
  if (!hits.length) continue;

  const coverage = hits
    .slice(0, 5)
    .map((h) => `- [${h.title ?? h.url}](${h.url})${h.summary ? `: ${h.summary}` : ""}`)
    .join("\n");
  sections.push(`## ${lib.name}\n\n${await releaseNotes(lib)}\n\nSource: ${lib.changelog}\n\nCoverage:\n${coverage}`);
}

if (!checkOnly) await writeFile(stateFile, JSON.stringify(state, null, 2) + "\n");
if (!sections.length) {
  console.log("No new releases since the last run.");
} else {
  const out = checkOnly ? `releases-check-${today}.md` : `releases-${today}.md`;
  await writeFile(out, `# Releases, ${today}\n\n${sections.join("\n\n")}\n`);
  console.log(`wrote ${out} (${sections.length} libraries)`);
}
