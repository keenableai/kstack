// company-brief: a cited one-page brief on any company, from its domain. Keyless.
//
//   npm start -- vercel.com
//   npm start -- linear.app --days 180 > linear.md
//
// The company's own site answers "what do they sell, to whom, for how much" (Fetch with a
// prompt, live). Search answers "what's happened lately": news, funding, launches and people,
// from other sites, in parallel. Every line carries a numbered source.
import { Keenable, type SearchResult } from "keenable";
import { fetchPage, KeenableHttpError } from "./keenable-http.js";

const TITLE = "Keenable Cookbook: company-brief";
const args = process.argv.slice(2);
const domain = args.find((a) => !a.startsWith("--"))?.replace(/^https?:\/\//, "").replace(/\/.*$/, "");
const days = args.includes("--days") ? Number(args[args.indexOf("--days") + 1]) : 365;
if (!domain) {
  console.error("usage: npm start -- <domain> [--days 365]");
  process.exit(2);
}

const client = new Keenable({ clientSource: TITLE });
const since = new Date(Date.now() - days * 864e5).toISOString().slice(0, 10);
const sources: { title: string; url: string }[] = [];
const cite = (title: string, url: string) => {
  const i = sources.findIndex((s) => s.url === url);
  if (i >= 0) return i + 1;
  sources.push({ title, url });
  return sources.length;
};

async function own(path: string, prompt: string) {
  try {
    const page = await fetchPage(`https://${domain}${path}`, { prompt, live: true, title: TITLE });
    const text = page.content.trim();
    return text && !/^NOT FOUND/i.test(text) ? { text, title: page.title || domain!, url: page.url } : undefined;
  } catch (e) {
    if (e instanceof KeenableHttpError && e.status !== 429 && e.status !== 402) return undefined;
    throw e;
  }
}

// Searches exclude the company's own domain, so the news comes from other sites.
const search = (query: string, n = 5) =>
  client
    .search(`${query} -site:${domain}`, { publishedAfter: since, maxResults: n, snippetMaxLength: 280 })
    .then((r) => r.results);

const [overview, pricing, news, funding, people] = await Promise.all([
  own("/", `In 3-4 bullet points: what ${domain} sells, to whom, and what makes it different. Quote their own positioning. If this is not a company homepage, reply NOT FOUND.`),
  own("/pricing", "List the plans with their prices as short bullets: '- Plan: price (key limit)'. Write 'price not listed' when a plan shows no price. If the page has no pricing at all, reply NOT FOUND."),
  search(`news article about the company at ${domain}: product launches, partnerships, customers`, 6),
  search(`${domain} company funding round, valuation, revenue or acquisition`, 4),
  search(`${domain} company founders, CEO and leadership team; executive hires or departures`, 4),
]);

// One line per story: syndicated copies and reposts share most of their title.
const seenStories = new Set<string>();
const storyKey = (title: string) => title.toLowerCase().replace(/[^a-z0-9 ]/g, "").split(/\s+/).filter((w) => w.length > 3).slice(0, 4).join(" ");
const fresh = (results: SearchResult[]) =>
  results.filter((r) => {
    const key = storyKey(r.title);
    if (seenStories.has(key)) return false;
    seenStories.add(key);
    return true;
  });

const bullets = (all: SearchResult[]) => {
  const results = fresh(all);
  return results.length
    ? results
        .map((r) => {
          const date = r.publishedAt ? `${r.publishedAt.slice(0, 10)}: ` : "";
          const gist = r.snippet.replace(/\s+/g, " ").trim().slice(0, 220);
          return `- ${date}**${r.title}**. ${gist}… [${cite(r.title, r.url)}]`;
        })
        .join("\n")
    : "- Nothing found in this window.";
};

console.log(`# Company brief: ${domain}

_Generated ${new Date().toISOString().slice(0, 10)} with Keenable. News window: since ${since}._

## What they do
${overview ? `${overview.text}\n\n[${cite(overview.title, overview.url)}]` : "- Could not read the homepage."}

## Pricing
${pricing ? `${pricing.text}\n\n[${cite(pricing.title, pricing.url)}]` : "- No public pricing page found."}

## Recent news
${bullets(news)}

## Funding and financials
${bullets(funding)}

## People
${bullets(people)}

## Sources
${sources.map((s, i) => `[${i + 1}] ${s.title} (${s.url})`).join("\n")}
`);
