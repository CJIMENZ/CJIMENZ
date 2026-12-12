import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import assert from "node:assert/strict";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { findWorkshops } from "../lib/workshops.ts";

test("stdio discovery and search from a project subdirectory", {timeout: 15000}, async () => {
  const client = new Client({name: "workshop-check", version: "1.0.0"});
  const transport = new StdioClientTransport({
    command: process.execPath,
    args: [fileURLToPath(new URL("./server.ts", import.meta.url))],
    cwd: fileURLToPath(new URL("../app/", import.meta.url))
  });
  try {
    await client.connect(transport);
    const { tools } = await client.listTools();
    assert.deepEqual(tools.map(tool => tool.name), ["find_workshops"]);
    assert.equal(tools[0].annotations?.readOnlyHint, true);
    assert.equal(tools[0].annotations?.openWorldHint, false);
    const call = (args: Record<string, unknown>) =>
      client.callTool({name: "find_workshops", arguments: args});
    for (const filters of [{}, {day: "Sunday", topic: "Clay", query: "  TILE  "}, {query: "violin"}] as const) {
      const result = await call(filters);
      assert.ok(!result.isError);
      const expected = {sessions: findWorkshops(filters)};
      assert.deepEqual(result.structuredContent, expected);
      assert.deepEqual(result.content, [{type: "text", text: JSON.stringify(expected)}]);
    }
    assert.equal((await call({day: "Friday"})).isError, true);
    assert.equal((await call({topic: "Music"})).isError, true);
    assert.equal((await call({query: "x".repeat(101)})).isError, true);
    assert.equal((await call({unexpected: true})).isError, true);
  } finally {
    await client.close();
  }
});
