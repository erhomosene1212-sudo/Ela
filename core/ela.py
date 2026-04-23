"""
ELA Core — The Brain
Connects Claude AI, memory, tools, and voice together
"""

import anthropic
import os
import re
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.spinner import Spinner
from rich.markdown import Markdown
from rich.rule import Rule

from core.config import Config
from core.prompt import get_system_prompt
from memory.memory import Memory
from tools.tools import Tools
from voice.voice import Voice

console = Console()

# Special commands ELA understands locally
COMMANDS = {
    "help":        "Show all commands",
    "clear":       "Clear conversation memory",
    "workspace":   "List files ELA has created",
    "sysinfo":     "Show system information",
    "voice on":    "Enable voice output",
    "voice off":   "Disable voice output",
    "listen":      "Activate voice input (microphone)",
    "run <cmd>":   "Run a terminal command",
    "read <file>": "Read a file and show to ELA",
    "save <text>": "Save text to a file",
    "history":     "Show conversation summary",
    "exit":        "Shutdown ELA",
}

class ELA:
    def __init__(self, config: Config):
        self.config = config
        self.name = config.ASSISTANT_NAME
        self.user_name = config.USER_NAME
        self.voice_active = config.VOICE_ENABLED

        console.print(f"\n[dim]  Initializing {self.name}...[/dim]")

        # Initialize components
        self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        self.memory = Memory(config.MEMORY_DIR, config.MAX_MEMORY_ENTRIES)
        self.tools = Tools(config.WORKSPACE_DIR)
        self.voice = Voice(config.VOICE_RATE, config.VOICE_VOLUME)

        console.print(f"[dim]  Memory: {self.memory.summary()}[/dim]")
        console.print(f"[dim]  Workspace: {config.WORKSPACE_DIR}[/dim]")

    # ─────────────────────────────────────────────────────────
    #  MAIN LOOP
    # ─────────────────────────────────────────────────────────

    def run(self):
        """Main interaction loop"""
        while True:
            try:
                # Get input
                user_input = self._get_input()

                if not user_input:
                    continue

                # Handle special local commands first
                if self._handle_command(user_input):
                    continue

                # Send to ELA (Claude AI)
                response = self._ask_ela(user_input)

                if response:
                    # Display response
                    self._display_response(response)

                    # Speak if voice enabled
                    if self.voice_active:
                        self.voice.speak(response)

                    # Auto-save any code in response
                    if self.config.AUTO_SAVE_CODE:
                        saved = self.tools.extract_and_save_code(response)
                        if saved:
                            self.tools.display_file_saved(saved)

            except KeyboardInterrupt:
                console.print("\n\n[yellow]  Interrupted. Type 'exit' to shutdown ELA.[/yellow]")
            except Exception as e:
                console.print(f"\n[red]  System error: {e}[/red]")

    def _get_input(self) -> str:
        """Get input from user (text or voice)"""
        try:
            console.print()
            text = console.input(f"[bold yellow]  You[/bold yellow] [dim]›[/dim] ").strip()
            return text
        except EOFError:
            return "exit"

    # ─────────────────────────────────────────────────────────
    #  CLAUDE AI CALL — STREAMING
    # ─────────────────────────────────────────────────────────

    def _ask_ela(self, user_input: str) -> str:
        """Send message to Claude and get streaming response"""

        # Add to memory
        self.memory.add("user", user_input)

        console.print()
        console.print(f"  [bold cyan]{self.name}[/bold cyan] [dim]›[/dim] ", end="")

        full_response = ""

        try:
            # Stream response from Claude
            with self.client.messages.stream(
                model=self.config.MODEL,
                max_tokens=self.config.MAX_TOKENS,
                system=get_system_prompt(self.user_name),
                messages=self.memory.get_messages(),
            ) as stream:
                for text in stream.text_stream:
                    print(text, end="", flush=True)
                    full_response += text

        except anthropic.APIConnectionError:
            console.print("[red]Connection error. Check your internet.[/red]")
            self.memory.history.pop()  # Remove failed message
            return ""
        except anthropic.AuthenticationError:
            console.print("[red]Invalid API key. Check ANTHROPIC_API_KEY.[/red]")
            return ""
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return ""

        print("\n")

        # Save ELA's response to memory
        if full_response:
            self.memory.add("assistant", full_response)

        return full_response

    # ─────────────────────────────────────────────────────────
    #  DISPLAY
    # ─────────────────────────────────────────────────────────

    def _display_response(self, response: str):
        """Response is already streamed, just add separator"""
        console.print(Rule(style="dim cyan"))

    # ─────────────────────────────────────────────────────────
    #  LOCAL COMMANDS
    # ─────────────────────────────────────────────────────────

    def _handle_command(self, text: str) -> bool:
        """Handle special commands that don't go to Claude"""
        cmd = text.lower().strip()

        if cmd in ("exit", "quit", "shutdown"):
            console.print(f"\n[cyan]  {self.name}: Shutting down. Goodbye, {self.user_name}.[/cyan]\n")
            raise SystemExit(0)

        elif cmd == "help":
            self._show_help()
            return True

        elif cmd == "clear":
            self.memory.clear()
            console.print(f"[cyan]  {self.name}: Memory cleared. Fresh start.[/cyan]")
            return True

        elif cmd == "workspace":
            files = self.tools.list_workspace()
            console.print(f"\n[bold cyan]  Workspace Files:[/bold cyan]")
            console.print(files)
            return True

        elif cmd == "sysinfo":
            info = self.tools.system_info()
            console.print(f"\n[bold cyan]  System Information:[/bold cyan]")
            console.print(info)
            return True

        elif cmd == "voice on":
            self.voice_active = True
            console.print(f"[cyan]  {self.name}: Voice enabled.[/cyan]")
            return True

        elif cmd == "voice off":
            self.voice_active = False
            console.print(f"[cyan]  {self.name}: Voice disabled.[/cyan]")
            return True

        elif cmd == "listen":
            spoken = self.voice.listen()
            if spoken:
                console.print(f"[dim]  Heard: {spoken}[/dim]")
                # Process voice input as regular message
                response = self._ask_ela(spoken)
                if response:
                    self._display_response(response)
                    if self.voice_active:
                        self.voice.speak(response)
            return True

        elif cmd == "history":
            console.print(f"\n[bold cyan]  Memory: {self.memory.summary()}[/bold cyan]")
            return True

        elif cmd.startswith("run "):
            command = text[4:].strip()
            console.print(f"\n[dim]  Running: {command}[/dim]")
            success, output = self.tools.run_command(command)
            status = "[green]✓[/green]" if success else "[red]✗[/red]"
            console.print(f"  {status} {output}")
            return True

        elif cmd.startswith("read "):
            filepath = text[5:].strip()
            success, content = self.tools.read_file(filepath)
            if success:
                console.print(f"\n[dim]  Sending file to ELA...[/dim]")
                response = self._ask_ela(f"I'm sharing this file with you:\n\n```\n{content[:3000]}\n```\n\nPlease review it.")
                if response:
                    self._display_response(response)
            else:
                console.print(f"[red]  {content}[/red]")
            return True

        return False  # Not a command, send to Claude

    def _show_help(self):
        """Display help menu"""
        console.print(f"\n[bold cyan]  {self.name} Commands[/bold cyan]")
        console.print(f"  [dim]{'─' * 50}[/dim]")
        for cmd, desc in COMMANDS.items():
            console.print(f"  [cyan]{cmd:<20}[/cyan] {desc}")
        console.print(f"  [dim]{'─' * 50}[/dim]")
        console.print(f"  [dim]Or just talk to {self.name} naturally![/dim]\n")
