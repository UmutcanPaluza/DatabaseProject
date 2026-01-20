"""
Docker Manager - Container management for databases
"""

import subprocess
import json
from typing import Dict, List, Optional, Tuple


class DockerManager:
    """Manage Docker containers for database servers"""
    
    def __init__(self):
        self.docker_available = self._check_docker()
    
    def _check_docker(self) -> bool:
        """Check if Docker is available and running"""
        try:
            # First check if docker command exists
            result = subprocess.run(
                ["docker", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode != 0:
                return False
            
            # Then check if Docker daemon is running
            result = subprocess.run(
                ["docker", "info"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
        except Exception:
            return False
    
    def is_available(self) -> bool:
        """Check if Docker is available"""
        return self.docker_available
    
    def install_postgresql(self, port: int = 5432, password: str = "postgres") -> Tuple[bool, str]:
        """Install PostgreSQL using Docker"""
        if not self.is_available():
            return False, "Docker yüklü değil veya çalışmıyor. Docker Desktop'ı başlatın veya Docker'ı yükleyin."
        
        try:
            container_name = "db-postgresql"
            # Check if container already exists
            result = subprocess.run(
                ["docker", "ps", "-a", "--filter", f"name={container_name}", "--format", "{{.Names}}"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if container_name in result.stdout:
                # Container exists, start it
                subprocess.run(
                    ["docker", "start", container_name],
                    capture_output=True,
                    timeout=10
                )
                return True, f"PostgreSQL container started on port {port}"
            
            # Create new container
            cmd = [
                "docker", "run", "-d",
                "--name", container_name,
                "-e", f"POSTGRES_PASSWORD={password}",
                "-p", f"{port}:5432",
                "postgres:latest"
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                return True, f"PostgreSQL installed and running on port {port}"
            else:
                return False, result.stderr
        except subprocess.TimeoutExpired:
            return False, "Docker command timed out"
        except Exception as e:
            return False, str(e)
    
    def install_mysql(self, port: int = 3306, password: str = "root") -> Tuple[bool, str]:
        """Install MySQL using Docker"""
        if not self.is_available():
            return False, "Docker yüklü değil veya çalışmıyor. Docker Desktop'ı başlatın veya Docker'ı yükleyin."
        
        try:
            container_name = "db-mysql"
            # Check if container already exists
            result = subprocess.run(
                ["docker", "ps", "-a", "--filter", f"name={container_name}", "--format", "{{.Names}}"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if container_name in result.stdout:
                # Container exists, start it
                subprocess.run(
                    ["docker", "start", container_name],
                    capture_output=True,
                    timeout=10
                )
                return True, f"MySQL container started on port {port}"
            
            # Create new container
            cmd = [
                "docker", "run", "-d",
                "--name", container_name,
                "-e", f"MYSQL_ROOT_PASSWORD={password}",
                "-p", f"{port}:3306",
                "mysql:latest"
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                return True, f"MySQL installed and running on port {port}"
            else:
                return False, result.stderr
        except subprocess.TimeoutExpired:
            return False, "Docker command timed out"
        except Exception as e:
            return False, str(e)
    
    def install_redis(self, port: int = 6379) -> Tuple[bool, str]:
        """Install Redis using Docker"""
        if not self.is_available():
            return False, "Docker yüklü değil veya çalışmıyor. Docker Desktop'ı başlatın veya Docker'ı yükleyin."
        
        try:
            container_name = "db-redis"
            # Check if container already exists
            result = subprocess.run(
                ["docker", "ps", "-a", "--filter", f"name={container_name}", "--format", "{{.Names}}"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if container_name in result.stdout:
                # Container exists, start it
                subprocess.run(
                    ["docker", "start", container_name],
                    capture_output=True,
                    timeout=10
                )
                return True, f"Redis container started on port {port}"
            
            # Create new container
            cmd = [
                "docker", "run", "-d",
                "--name", container_name,
                "-p", f"{port}:6379",
                "redis:latest"
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                return True, f"Redis installed and running on port {port}"
            else:
                return False, result.stderr
        except subprocess.TimeoutExpired:
            return False, "Docker command timed out"
        except Exception as e:
            return False, str(e)
    
    def get_container_status(self, container_name: str) -> Dict:
        """Get container status"""
        if not self.is_available():
            return {"status": "error", "message": "Docker yüklü değil veya çalışmıyor"}
        
        try:
            result = subprocess.run(
                ["docker", "ps", "-a", "--filter", f"name={container_name}", "--format", "{{.Status}}"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.stdout.strip():
                status_line = result.stdout.strip()
                if "Up" in status_line:
                    return {"status": "running", "details": status_line}
                else:
                    return {"status": "stopped", "details": status_line}
            else:
                return {"status": "not_found"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def list_containers(self) -> List[Dict]:
        """List all database containers"""
        if not self.is_available():
            return []
        
        try:
            result = subprocess.run(
                ["docker", "ps", "-a", "--filter", "name=db-", "--format", "{{.Names}}|{{.Status}}"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            containers = []
            for line in result.stdout.strip().split('\n'):
                if '|' in line:
                    name, status = line.split('|', 1)
                    containers.append({
                        "name": name,
                        "status": status,
                        "running": "Up" in status
                    })
            return containers
        except Exception as e:
            print(f"Error listing containers: {e}")
            return []
