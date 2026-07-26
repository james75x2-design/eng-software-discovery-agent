"""Interactive command-line chat. Usage: python -m app.cli"""
from __future__ import annotations

from rich.console import Console
from rich.markdown import Markdown

from app.agent import DiscoveryAgent

console = Console()


def main() -> None:
    agent = DiscoveryAgent()
    console.print(
        "[bold cyan]Engineering Software Discovery Agent[/bold cyan] "
        "(type /quit to exit, /reset to clear history)\n"
    )
    while True:
        try:
            user = console.input("[bold green]You:[/bold green] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\nGoodbye.")
            break
        if not user:
            continue
        if user == "/quit":
            console.print("Goodbye.")
            break
        if user == "/reset":
            agent.reset()
            console.print("[yellow]History cleared.[/yellow]\n")
            continue
        reply = agent.ask(user)
        console.print("\n[bold blue]Agent:[/bold blue]")
        console.print(Markdown(reply))
        console.print()


if __name__ == "__main__":
    main()
