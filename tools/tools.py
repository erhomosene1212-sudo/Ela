"""
ELA Tools — What ELA can DO on your computer
File operations, code saving, system info, running commands
"""

import os
import sys
import platform
import subprocess
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple
from rich.console import Console
from rich.syntax import Syntax
from rich.panel import Panel

console = Console()

class Tools:
    def __init__(self, workspace: Path):
        self.workspace = workspace

    # ─────────────────────────────────────────────────────────
    #  CODE EXTRACTION & SAVING
    # ─────────────────────────────────────────────────────────

    def extract_and_save_code(self, response: str) -> list:
        """
        Automatically detects code blocks in ELA's response and saves them.
        Returns list of saved file paths.
        """
        import re
        saved_files = []

        # Match ```language\ncode\n``` blocks
        pattern = r'```(\w+)?\n(.*?)```'
        matches = re.findall(pattern, response, re.DOTALL)

        for i, (lang, code) in enumerate(matches):
            if not lang or len(code.strip()) < 20:
                continue

            ext = self._lang_to_ext(lang)
            if not ext:
                continue

            # Try to find filename in code (e.g., # filename: app.py)
            filename = self._detect_filename(code, lang) or f"ela_code_{i+1}{ext}"
            filepath = self.workspace / filename

            try:
                filepath.write_text(code.strip())
                saved_files.append(filepath)
            except Exception as e:
                console.print(f"[dim red]Could not save {filename}: {e}[/dim red]")

        return saved_files

    def _lang_to_ext(self, lang: str) -> Optional[str]:
        mapping = {
            "python": ".py", "py": ".py",
            "javascript": ".js", "js": ".js",
            "typescript": ".ts", "ts": ".ts",
            "html": ".html", "css": ".css",
            "json": ".json", "yaml": ".yaml", "yml": ".yml",
            "bash": ".sh", "shell": ".sh", "sh": ".sh",
            "sql": ".sql", "dockerfile": "Dockerfile",
            "go": ".go", "rust": ".rs", "java": ".java",
        }
        return mapping.get(lang.lower())

    def _detect_filename(self, code: str, lang: str) -> Optional[str]:
        """Look for filename hints in code comments"""
        import re
        patterns = [
            r'#\s*(?:filename|file):\s*(\S+)',
            r'//\s*(?:filename|file):\s*(\S+)',
            r'#\s*(\w+\.\w+)\s*$',
        ]
        for pattern in patterns:
            match = re.search(pattern, code[:200], re.MULTILINE | re.IGNORECASE)
            if match:
                return match.group(1)
        return None

    def write_file(self, filename: str, content: str) -> str:
        """Write any file to the workspace"""
        path = self.workspace / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return str(path)

    def read_file(self, filepath: str) -> Tuple[bool, str]:
        """Read a file and return its contents"""
        try:
            path = Path(filepath)
            if not path.exists():
                # Try in workspace
                path = self.workspace / filepath
            if path.exists():
                return True, path.read_text()
            return False, f"File not found: {filepath}"
        except Exception as e:
            return False, str(e)

    def list_workspace(self) -> str:
        """List all files ELA has created"""
        files = list(self.workspace.rglob("*"))
        if not files:
            return "Workspace is empty."
        result = []
        for f in sorted(files):
            if f.is_file():
                size = f.stat().st_size
                result.append(f"  📄 {f.name}  ({size} bytes)  →  {f}")
        return "\n".join(result) if result else "No files yet."

    # ─────────────────────────────────────────────────────────
    #  SYSTEM INFORMATION
    # ─────────────────────────────────────────────────────────

    def system_info(self) -> str:
        """Get system information"""
        info = {
            "OS": platform.system(),
            "OS Version": platform.version()[:50],
            "Machine": platform.machine(),
            "Python": sys.version.split()[0],
            "Processor": platform.processor() or "Unknown",
            "Workspace": str(self.workspace),
        }

        # Check installed tools
        tools_to_check = ["git", "docker", "node", "npm", "pip", "pip3"]
        installed = []
        for tool in tools_to_check:
            if shutil.which(tool):
                installed.append(tool)

        info["Available Tools"] = ", ".join(installed) if installed else "None detected"

        lines = [f"  {k}: {v}" for k, v in info.items()]
        return "\n".join(lines)

    def run_command(self, command: str, confirm: bool = True) -> Tuple[bool, str]:
        """
        Run a shell command safely.
        Returns (success, output)
        """
        # Safety check — block dangerous commands
        dangerous = ["rm -rf /", "format", "del /s", "shutdown", "reboot", ":(){"]
        if any(d in command.lower() for d in dangerous):
            return False, "⚠ Command blocked for safety. I won't execute potentially destructive commands."

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                cwd=str(self.workspace)
            )
            output = result.stdout or result.stderr or "(no output)"
            return result.returncode == 0, output[:2000]
        except subprocess.TimeoutExpired:
            return False, "Command timed out after 30 seconds."
        except Exception as e:
            return False, str(e)

    def install_package(self, package: str) -> Tuple[bool, str]:
        """Install a Python package"""
        success, output = self.run_command(f"pip install {package}", confirm=False)
        return success, output

    # ─────────────────────────────────────────────────────────
    #  DISPLAY HELPERS
    # ─────────────────────────────────────────────────────────

    def display_code(self, code: str, language: str = "python"):
        """Display code with syntax highlighting"""
        syntax = Syntax(code, language, theme="monokai", line_numbers=True)
        console.print(syntax)

    def display_file_saved(self, paths: list):
        """Show user that files were saved"""
        if paths:
            console.print("\n[bold green]  ✓ Code saved to workspace:[/bold green]")
            for p in paths:
                console.print(f"  [cyan]  → {p}[/cyan]")
