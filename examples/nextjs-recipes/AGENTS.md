# Working on Weekend workshops

- Keep fictional sample data and filtering rules together in `lib/workshops.ts`. The page and optional Model Context Protocol (MCP) server import that file directly.
- The Next.js page lives in `app/page.tsx`. Keep the website independent of the `mcp/` package. Check keyboard navigation, empty results, clearing filters and the details dialog at phone and desktop widths when changing the page.
- The optional server in `mcp/server.ts` exposes one read-only tool. Validate input before searching and reserve stdout for protocol messages. Resolve the server entry by absolute path so a client can launch it from another working directory.
- Use Node.js 24. From this project's folder, run `npm ci` and `npm run verify`. For the add-on, also run `npm --prefix mcp ci` and `npm --prefix mcp run verify`. Update both test suites when shared behavior changes.
- The README has a copyable first exercise and steps to try the website and tool.
