"""
╔══════════════════════════════════════════════════════════════╗
║                  ELA — Enhanced Learning Assistant           ║
║              Your Personal AI Engineer & Companion           ║
╚══════════════════════════════════════════════════════════════╝

Run:  python main.py
"""

import sys
import os
from core.ela import ELA
from core.config import Config
from rich.console import Console
from rich.panel import Panel
from  import Text

console = Console()

def print_banner():
    banner = Text()
    banner.append("\n  ███████╗██╗      █████╗ \n", style="bold cyan")
    banner.append("  ██╔════╝██║     ██╔══██╗\n", style="bold cyan")
    banner.append("  █████╗  ██║     ███████║\n", style="bold blue")
    banner.append("  ██╔══╝  ██║     ██╔══██║\n", style="bold blue")
    banner.append("  ███████╗███████╗██║  ██║\n", style="bold cyan")
    banner.append("  ╚══════╝╚══════╝╚═╝  ╚═╝\n", style="bold cyan")
    banner.append("\n  Enhanced Learning Assistant — AI Engineer\n", style="dim cyan")
    banner.append("  Powered by Claude AI  |  Built for You\n", style="dim")

    console.print(Panel(banner, border_style="cyan", padding=(0, 2)))

def main():
    print_banner()

    # Check API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        console.print("\n[bold red]⚠  ANTHROPIC_API_KEY not set![/bold red]")
        console.print("[yellow]Set it in your .env file or run:[/yellow]")
        console.print("[cyan]  export ANTHROPIC_API_KEY=your_key_here[/cyan]\n")
        console.print("[dim]Get your key at: https://console.anthropic.com[/dim]\n")
        ---sys.exit(1)

    config = Config()
    ela = ELA(config)

    console.print("\n[bold green]✓ ELA is online.[/bold green]")
    console.print("[dim]Type [bold]help[/bold] for commands  |  [bold]exit[/bold] to shutdown[/dim]\n")

    # Start ELA
    ela.run()

if __name__ == "__main__":
    main()
