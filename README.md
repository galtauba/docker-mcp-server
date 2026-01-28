# Docker MCP Server

A Model Context Protocol (MCP) server that allows AI assistants (such as Claude Desktop) to safely interact with Docker using structured tools.

This project exposes Docker operations (containers, images, networks, etc.) as MCP tools, enabling natural-language control over Docker.

---

## ✨ Features

This MCP server provides the following tools:

* **`docker_ps`** – List running containers (optional: include stopped)
* **`docker_images`** – List Docker images
* **`docker_run`** – Run containers with custom options
* **`docker_stop`** – Stop running containers
* **`docker_start`** – Start stopped containers
* **`docker_rm`** – Remove containers (optional: force)
* **`docker_rmi`** – Remove images (optional: force)
* **`docker_logs`** – Fetch container logs
* **`docker_inspect`** – Inspect containers or images
* **`docker_exec`** – Execute commands inside containers
* **`docker_build`** – Build images from Dockerfiles
* **`docker_pull`** – Pull images from registries
* **`docker_push`** – Push images to registries
* **`docker_network_ls`** – List networks
* **`docker_volume_ls`** – List volumes
* **`docker_system_df`** – Show disk usage
* **`docker_system_prune`** – Clean unused Docker resources

---

## 📦 Architecture

```
Claude Desktop (or other MCP client)
        ↓
Docker MCP Server (this project)
        ↓
Docker CLI inside container
        ↓
Host Docker daemon via /var/run/docker.sock
```

> ⚠️ This server requires access to the Docker socket and therefore has full control over the host Docker daemon.

---

## ⚙️ Requirements

* Docker Desktop or Docker Engine
* Docker daemon running
* Ability to mount Docker socket:

  ```
  /var/run/docker.sock
  ```

No API keys or external services are required.

---

## 🚀 Quick Start (Docker)

### Build the image

```bash
docker build -t docker-mcp-server .
```

### Run the MCP server

```bash
docker run -it --rm \
  -v /var/run/docker.sock:/var/run/docker.sock \
  docker-mcp-server
```

The server will start and wait for MCP (stdio) input.

---

## 🧠 Using with Claude Desktop

Add this to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "docker-mcp": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "-v", "/var/run/docker.sock:/var/run/docker.sock",
        "docker-mcp-server:latest"
      ]
    }
  }
}
```

Restart Claude Desktop.

Then you can ask things like:

* "Show me all Docker containers"
* "Stop the container named redis"
* "Build an image from this folder and tag it as myapp:v1"
* "Show me Docker disk usage"
* "Remove all stopped containers"

---

## 🧪 Local Development (without Docker)

You can run the server directly:

```bash
pip install -r requirements.txt
python docker_server.py
```

Test MCP protocol manually:

```bash
echo '{"jsonrpc":"2.0","method":"tools/list","id":1}' | python docker_server.py
```

---

## 🛠 Adding New Tools

1. Add a function in `docker_server.py`
2. Decorate it with `@mcp.tool()`
3. Use a clear one-line docstring
4. Return readable messages
5. Rebuild the Docker image if running via container

---

## 🔐 Security Notes

This project intentionally exposes Docker control. Be aware:

* Access to `/var/run/docker.sock` == full control of host Docker
* Any user who can access this MCP can:

  * Mount host filesystem
  * Run privileged containers
  * Remove data

**Do not expose this publicly without additional security layers.**

Recommended for:

* Local usage
* Dev environments
* Trusted internal tools

---

## 📄 License

MIT License