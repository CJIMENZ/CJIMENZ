# Weekend workshops

Build a searchable Next.js catalog, then give a local AI client the same search through an optional read-only Model Context Protocol (MCP) tool. Both use the six fictional sessions in [lib/workshops.ts](lib/workshops.ts). The website runs on its own.

## Run the website

Install Node.js 24 LTS and use npm. Run these commands in the folder containing this README, even when the project is nested inside a larger checkout.

```sh
npm ci
npm run dev
```

Open [the local catalog](http://127.0.0.1:3000). Choose **Sunday** and **Clay**, then search for `tile`. Open **Patterned tiles** for the 3 PM session and preparation note. Try `violin` to see the empty state, then clear the filters.

Stop the development server with Ctrl+C. Run `npm run verify` to type-check, run the search tests and build for production. Run `npm start` to try the production build.

## Add the optional MCP tool

From the folder containing this README, install and verify the add-on.

```sh
npm --prefix mcp ci
npm --prefix mcp run verify
```

The protocol test launches the server over standard input and output from the `app/` subdirectory, lists its tool and checks that filtered results match the website's search function. The server runs without the website, a model, an API key or an HTTP listener. Installing packages requires registry access or a populated npm cache.

Print the server's absolute path from the folder containing this README.

```sh
node -p "require('node:path').resolve('mcp/server.ts')"
```

In an MCP client that supports local stdio, set the command to `node` and enter that absolute path as its sole argument. If the client cannot find Node.js, use the absolute path printed by `node -p "process.execPath"` as the command. The client can launch the server from a different working directory.

Ask the client to call `find_workshops` with these arguments.

```json
{ "day": "Sunday", "topic": "Clay", "query": "tile" }
```

Expect one session named **Patterned tiles**. All filters are optional. Search words match the title, topic or summary in any order. The maximum query length is 100 characters. The tool returns a `sessions` array in structured content and as JSON text.

## Try a change with an agent

Open this project's folder in your coding agent and copy this prompt.

```text
Add an optional filter for workshops lasting at most 90 minutes. Start with a
search test for the four matching sessions, including the 90-minute boundary.
Implement the rule once in lib/workshops.ts and add a labeled checkbox to the
Next.js catalog. Make it work alongside the existing filters and reset with
Clear filters. Give find_workshops the same optional filter and test parity
over stdio. Keep the default six sessions. Run both verification commands
from the README and report the results and a browser check I can repeat.
```

A 60-minute version of the exercise was tested in a separate copy. The optional filter returned **Patterned tiles**, including when paired with Sunday, Clay and `tile`. Pairing it with Saturday returned no sessions. Unfiltered search still returned all six. Try either duration and compare what the agent changes in the shared search, website and MCP tool.

See [AGENTS.md](AGENTS.md) for the project map and [the Software Factory start page](https://cjimenz.github.io/CJIMENZ/start/) for lessons and coaching.

## License

The project code and fictional sample content are available under the [MIT License](LICENSE). Installed dependencies use their own licenses.
