#!/usr/bin/env python3
"""
Simple Docker MCP Server - Execute and manage Docker commands via AI
"""
import os
import sys
import logging
import subprocess
from datetime import datetime, timezone
from mcp.server.fastmcp import FastMCP

# Configure logging to stderr
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger("docker-server")

# Initialize MCP server - NO PROMPT PARAMETER!
mcp = FastMCP("docker")

# === UTILITY FUNCTIONS ===

def run_docker_command(command: str, timeout: int = 30) -> str:
    """Execute a docker command and return the result."""
    logger.info(f"Executing Docker command: {command}")
    
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=True
        )
        
        if result.returncode == 0:
            output = result.stdout.strip()
            return f"✅ Success:\n{output}" if output else "✅ Command executed successfully"
        else:
            error = result.stderr.strip()
            return f"❌ Error (exit code {result.returncode}):\n{error}"
            
    except subprocess.TimeoutExpired:
        logger.error(f"Command timed out after {timeout} seconds")
        return f"⏱️ Command timed out after {timeout} seconds"
    except Exception as e:
        logger.error(f"Error executing command: {e}")
        return f"❌ Error: {str(e)}"

# === MCP TOOLS ===

@mcp.tool()
async def docker_ps(all_containers: str = "false") -> str:
    """List Docker containers with optional flag to show all containers including stopped ones."""
    logger.info(f"Listing containers (all={all_containers})")
    
    try:
        flag = "-a" if all_containers.lower() in ["true", "yes", "1"] else ""
        command = f"docker ps {flag}"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error listing containers: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_images(all_images: str = "false") -> str:
    """List Docker images with optional flag to show all images including intermediate ones."""
    logger.info(f"Listing images (all={all_images})")
    
    try:
        flag = "-a" if all_images.lower() in ["true", "yes", "1"] else ""
        command = f"docker images {flag}"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error listing images: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_run(image: str = "", options: str = "", command_args: str = "") -> str:
    """Run a Docker container from an image with optional run options and command arguments."""
    logger.info(f"Running container from image: {image}")
    
    if not image.strip():
        return "❌ Error: Image name is required"
    
    try:
        cmd = f"docker run {options} {image} {command_args}".strip()
        return run_docker_command(cmd)
    except Exception as e:
        logger.error(f"Error running container: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_stop(container: str = "") -> str:
    """Stop a running Docker container by name or ID."""
    logger.info(f"Stopping container: {container}")
    
    if not container.strip():
        return "❌ Error: Container name or ID is required"
    
    try:
        command = f"docker stop {container}"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error stopping container: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_start(container: str = "") -> str:
    """Start a stopped Docker container by name or ID."""
    logger.info(f"Starting container: {container}")
    
    if not container.strip():
        return "❌ Error: Container name or ID is required"
    
    try:
        command = f"docker start {container}"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error starting container: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_rm(container: str = "", force: str = "false") -> str:
    """Remove a Docker container by name or ID with optional force flag."""
    logger.info(f"Removing container: {container}")
    
    if not container.strip():
        return "❌ Error: Container name or ID is required"
    
    try:
        flag = "-f" if force.lower() in ["true", "yes", "1"] else ""
        command = f"docker rm {flag} {container}".strip()
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error removing container: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_rmi(image: str = "", force: str = "false") -> str:
    """Remove a Docker image by name or ID with optional force flag."""
    logger.info(f"Removing image: {image}")
    
    if not image.strip():
        return "❌ Error: Image name or ID is required"
    
    try:
        flag = "-f" if force.lower() in ["true", "yes", "1"] else ""
        command = f"docker rmi {flag} {image}".strip()
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error removing image: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_logs(container: str = "", tail: str = "100") -> str:
    """Get logs from a Docker container with optional tail parameter to limit number of lines."""
    logger.info(f"Getting logs for container: {container}")
    
    if not container.strip():
        return "❌ Error: Container name or ID is required"
    
    try:
        tail_value = tail.strip() if tail.strip() else "100"
        command = f"docker logs --tail {tail_value} {container}"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error getting logs: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_inspect(target: str = "") -> str:
    """Inspect a Docker container or image to get detailed information in JSON format."""
    logger.info(f"Inspecting: {target}")
    
    if not target.strip():
        return "❌ Error: Container or image name/ID is required"
    
    try:
        command = f"docker inspect {target}"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error inspecting: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_exec(container: str = "", exec_command: str = "") -> str:
    """Execute a command inside a running Docker container."""
    logger.info(f"Executing command in container: {container}")
    
    if not container.strip():
        return "❌ Error: Container name or ID is required"
    
    if not exec_command.strip():
        return "❌ Error: Command to execute is required"
    
    try:
        command = f"docker exec {container} {exec_command}"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error executing command: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_build(path: str = ".", tag: str = "", dockerfile: str = "Dockerfile") -> str:
    """Build a Docker image from a Dockerfile with optional tag and custom Dockerfile name."""
    logger.info(f"Building image from path: {path}")
    
    try:
        tag_arg = f"-t {tag}" if tag.strip() else ""
        file_arg = f"-f {dockerfile}" if dockerfile.strip() and dockerfile != "Dockerfile" else ""
        command = f"docker build {tag_arg} {file_arg} {path}".strip()
        return run_docker_command(command, timeout=300)
    except Exception as e:
        logger.error(f"Error building image: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_pull(image: str = "") -> str:
    """Pull a Docker image from a registry."""
    logger.info(f"Pulling image: {image}")
    
    if not image.strip():
        return "❌ Error: Image name is required"
    
    try:
        command = f"docker pull {image}"
        return run_docker_command(command, timeout=300)
    except Exception as e:
        logger.error(f"Error pulling image: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_push(image: str = "") -> str:
    """Push a Docker image to a registry."""
    logger.info(f"Pushing image: {image}")
    
    if not image.strip():
        return "❌ Error: Image name is required"
    
    try:
        command = f"docker push {image}"
        return run_docker_command(command, timeout=300)
    except Exception as e:
        logger.error(f"Error pushing image: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_network_ls() -> str:
    """List all Docker networks."""
    logger.info("Listing Docker networks")
    
    try:
        command = "docker network ls"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error listing networks: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_volume_ls() -> str:
    """List all Docker volumes."""
    logger.info("Listing Docker volumes")
    
    try:
        command = "docker volume ls"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error listing volumes: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_system_df() -> str:
    """Show Docker disk usage information."""
    logger.info("Getting Docker disk usage")
    
    try:
        command = "docker system df"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error getting disk usage: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def docker_system_prune(all_unused: str = "false", volumes: str = "false") -> str:
    """Remove unused Docker data with optional flags to remove all unused images and volumes."""
    logger.info("Pruning Docker system")
    
    try:
        flags = "-f"
        if all_unused.lower() in ["true", "yes", "1"]:
            flags += " -a"
        if volumes.lower() in ["true", "yes", "1"]:
            flags += " --volumes"
        
        command = f"docker system prune {flags}"
        return run_docker_command(command)
    except Exception as e:
        logger.error(f"Error pruning system: {e}")
        return f"❌ Error: {str(e)}"

# === SERVER STARTUP ===
if __name__ == "__main__":
    logger.info("Starting Docker MCP server...")
    
    # Check if docker is available
    try:
        result = subprocess.run(
            ["docker", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            logger.info(f"Docker found: {result.stdout.strip()}")
        else:
            logger.warning("Docker may not be properly installed")
    except Exception as e:
        logger.warning(f"Could not verify Docker installation: {e}")
    
    try:
        mcp.run(transport='stdio')
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)
