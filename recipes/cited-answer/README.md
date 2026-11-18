# cited-answer

A question in, a short answer out, with every line tied to a numbered source. **Keyless.**

| Uses | How |
| --- | --- |
| Search | Three phrasings of the question run in parallel, and the results are interleaved so each phrasing gets its best page in. At most one page per domain |
| Fetch with `prompt` | Keenable reads each page and returns only the answer to the question, or `NOT FOUND`. You don't need to run your own LLM |

## Run

```bash
pip install -r requirements.txt
python answer.py "What is the current LTS version of Node.js and when does it reach end of life?"
python answer.py "Which EU AI Act deadlines moved this year?" --recent 90d --sources 5
```

```text
Q: What is the current LTS version of Node.js and when does it reach end of life?

- The current LTS version of Node.js listed with active LTS status is 26.x, which reaches end of life on 2029-04-30. Additionally, versions 22.x and 24.x are listed as maintenance LTS, reaching end of life on 2027-04-30 and 2028-04-30 respectively. [2]
- The active LTS version of Node.js is 26.x (codenamed Lithium), which reaches end of life on 2029-04-30. Additionally, Node.js 22.x and 24.x are listed as maintenance LTS versions, reaching end of life on 2027-04-30 and 2028-04-30 respectively. [3]

Sources
[1] Node.js — Node.js Releases (https://nodejs.org/en/about/releases)  (did not answer)
[2] Release/README.md at main · nodejs/Release (https://github.com/nodejs/lts/blob/master/README.md)
[3] raw.githubusercontent.com/nodejs/Release/main/README.md (https://raw.githubusercontent.com/nodejs/Release/main/README.md)
```

Takes about 3 seconds. Set `KEENABLE_API_KEY` to lift the keyless hourly cap.

## Make it yours

- Want a single paragraph instead of one finding per source? Pipe the output to your LLM. Each `[n]` stays verifiable.
- Change `phrasings()` to send angles that suit your domain, for example `site:` filters for a trusted set of sources.
