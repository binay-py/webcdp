# For MCP directories (Glama) that start the server in a container to list its tools.
# Real use needs a browser with remote debugging on the same machine: `claude mcp add webcdp -- npx -y webcdp`.
FROM node:22-alpine
WORKDIR /app
COPY package.json ./
COPY bin ./bin
COPY scripts ./scripts
ENTRYPOINT ["node", "bin/webcdp.mjs", "mcp"]
