import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import { days, topics, findWorkshops } from "../lib/workshops.ts";

const server = new McpServer({ name: "workshop-catalog", version: "1.0.0" });
server.registerTool("find_workshops", {
  description: "Find fictional workshop sessions by day, topic and words. Empty filters return the full weekend.",
  inputSchema: z.strictObject({
    day: z.enum(days).optional(),
    topic: z.enum(topics).optional(),
    query: z.string().max(100).optional()
  }),
  annotations: { readOnlyHint: true, openWorldHint: false, destructiveHint: false }
}, async (filters) => {
  const sessions = findWorkshops(filters);
  return {
    structuredContent: { sessions },
    content: [{ type: "text", text: JSON.stringify({ sessions }) }]
  };
});

await server.connect(new StdioServerTransport());
