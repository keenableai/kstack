# TypeScript SDK

Node 18+, no runtime dependencies.

```bash
npm install keenable
```

## Search and fetch

```typescript
import { Keenable } from "keenable";

const client = new Keenable({ clientSource: "My App" }); // reads KEENABLE_API_KEY; keyless if unset

const results = await client.search("post-training quantization LLM", {
  site: "arxiv.org",
  publishedAfter: "2026-01-01",
  maxResults: 5,
  snippetMaxLength: 400,
});
console.log(results.toContext());

const page = await client.fetch("https://arxiv.org/abs/2611.00286");
console.log(page.title, page.content.slice(0, 500));
```

Options: `apiKey`, `baseUrl`, `timeoutMs` (default 30000), `clientSource`.

`fetch` in `keenable@0.1.4` takes only a URL. For `prompt`, `live`, `max_chars` and for Monitors, copy the
small helper [recipes/daily-digest/src/keenable-http.ts](../../../recipes/daily-digest/src/keenable-http.ts)
(`fetchPage`, `listMonitors`, `findOrCreateMonitor`, `monitorHits`).

## Tool calling

```typescript
import { Keenable, TOOLS, runToolCall } from "keenable";

// Pass TOOLS (or SEARCH_TOOL / FETCH_TOOL) as OpenAI-format function tools.
// For each tool call the model makes: runToolCall(client, name, args) -> Promise<string>
const output = await runToolCall(client, call.function.name, call.function.arguments);
```

### Vercel AI SDK

Use the first-party package instead of wiring tools by hand:

```bash
npm install @keenable/ai-sdk
```

See https://docs.keenable.ai/integrations/vercel.md. Mastra: `@keenable/mastra`. Convex: `@keenable/convex`.

## Errors

```typescript
import { KeenableRateLimitError, KeenableAPIError } from "keenable";

try {
  await client.search("query");
} catch (e) {
  if (e instanceof KeenableRateLimitError) { /* back off, retry */ }
  else if (e instanceof KeenableAPIError && e.statusCode === 402) { /* out of credits: stop */ }
  else throw e;
}
```
