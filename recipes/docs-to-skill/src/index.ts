// docs-to-skill: turn a library's official docs into a SKILL.md for coding agents. Keyless.
//
//   npm start -- "pydantic"            -> skills/pydantic/SKILL.md
//   npm start -- "drizzle orm" --site orm.drizzle.team
//
// 1. Search finds the official docs domain (or use --site).
// 2. Fetch tries <domain>/llms.txt, the index many docs sites publish for agents.
// 3. Fetch with a `prompt` reads the key pages and returns only what a skill needs:
//    install, core usage, gotchas. Nothing is summarized by a model you have to run.
import { mkdir, writeFile } from "node:fs/promises";
import { Keenable } from "keenable";
import { fetchPage, KeenableHttpError } from "./keenable-http.js";

const TITLE = "Keenable Cookbook: docs-to-skill";
const args = process.argv.slice(2);
const lib = args.find((a) => !a.startsWith("--"));
const siteFlag = args.includes("--site") ? args[args.indexOf("--site") + 1] : undefined;
if (!lib) {
  console.error('usage: npm start -- "<library>" [--site docs.example.com]');
  process.exit(2);
}
const slug = lib.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const client = new Keenable({ clientSource: TITLE });

async function officialDocs(): Promise<{ host: string; pages: { title: string; url: string }[] }> {
  const res = await client.search(`official documentation site for the ${lib} library: getting started and API reference`, {
    maxResults: 10,
    snippetMaxLength: 200,
    ...(siteFlag ? { site: siteFlag } : {}),
  });
  if (!res.results.length) throw new Error(`no documentation found for ${lib}`);
  // The most common host among the top results is usually the docs site.
  const hosts = res.results.map((r) => new URL(r.url).host);
  const host = siteFlag ?? hosts.sort((a, b) => hosts.filter((h) => h === b).length - hosts.filter((h) => h === a).length)[0];
  return { host, pages: res.results.filter((r) => new URL(r.url).host === host).map((r) => ({ title: r.title, url: r.url })) };
}

async function tryFetch(url: string, prompt?: string, maxChars?: number) {
  try {
    return await fetchPage(url, { prompt, maxChars, title: TITLE });
  } catch (e) {
    if (e instanceof KeenableHttpError && e.status !== 429 && e.status !== 402) return undefined; // missing or blocked: skip
    throw e;
  }
}

const { host, pages } = await officialDocs();
console.error(`docs site: ${host}`);

const llms = await tryFetch(`https://${host}/llms.txt`, undefined, 12000);
const index = llms && llms.content.includes("](") ? llms : undefined;
console.error(index ? `using https://${host}/llms.txt` : "no llms.txt, using search results");

// Choose up to 3 pages to read: getting started, core API, and one more.
let toRead = pages.slice(0, 3).map((p) => p.url);
if (index) {
  const picked = await tryFetch(
    `https://${host}/llms.txt`,
    `From this index, return the 3 absolute URLs most useful for a developer starting with ${lib}: installation or quickstart, the core API or concepts, and common pitfalls or migration notes. One URL per line, nothing else.`,
  );
  const urls = picked?.content.match(/https?:\/\/[^\s)>\]]+/g) ?? [];
  if (urls.length) toRead = urls.slice(0, 3);
}

const EXTRACT = `You are writing part of a SKILL.md that teaches an AI coding agent to use ${lib} correctly.
From this page only, return concise markdown with these sections when the page covers them:
### Install (exact commands), ### Core usage (the 3-6 most important APIs, each with a minimal code block),
### Gotchas (version-specific behavior, deprecated APIs to avoid, common mistakes). Keep exact names and versions.
Omit sections the page does not cover. No introduction.`;

const notes = (await Promise.all(toRead.map((u) => tryFetch(u, EXTRACT)))).flatMap((p, i) =>
  p && p.content.trim() ? [{ url: toRead[i], title: p.title ?? toRead[i], body: p.content.trim() }] : [],
);
if (!notes.length) throw new Error("could not read any documentation page");

const skill = `---
name: ${slug}
description: How to use ${lib} correctly, from its official documentation at ${host}. Use when writing, reviewing or debugging code that uses ${lib}.
---

# ${lib}

Generated from the official docs with Keenable on ${new Date().toISOString().slice(0, 10)}. When something here is unclear or looks outdated, read the source page.
${index ? `\nDocs index for agents: https://${host}/llms.txt\n` : ""}
${notes.map((n, i) => `## From: ${n.title} [${i + 1}]\n\n${n.body}`).join("\n\n")}

## Sources

${notes.map((n, i) => `[${i + 1}] ${n.title} (${n.url})`).join("\n")}
`;

const out = `skills/${slug}/SKILL.md`;
await mkdir(`skills/${slug}`, { recursive: true });
await writeFile(out, skill);
console.log(`wrote ${out} (${skill.length} chars from ${notes.length} pages)`);
