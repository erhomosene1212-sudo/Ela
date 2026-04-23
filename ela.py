import os
import sys
from dotenv import load_dotenv
from anthropic import Anthropic, APIError, AuthenticationError
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

# Load environment variables
load_dotenv()

# Initialize Rich console for clean and beautiful terminal output
console = Console()

def main():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_actual_api_key_here":
        console.print("[bold red]Error:[/] ANTHROPIC_API_KEY is not set or invalid.")
        console.print("Please update your .env file with a valid Anthropic API key.")
        sys.exit(1)

    try:
        client = Anthropic(api_key=api_key)
    except Exception as e:
        console.print(f"[bold red]Failed to initialize Anthropic client:[/] {e}")
        sys.exit(1)

    # Welcome message
    console.print(Panel.fit(
        "[bold cyan]ELA - AI Assistant[/]\nPowered by Anthropic Claude 3 Sonnet",
        border_style="cyan"
    ))
    console.print("Type your message below. Type [bold red]'exit'[/] or [bold red]'quit'[/] to end the chat.")
    console.print("Press [bold red]Ctrl+C[/] to interrupt safely.\n")

    conversation_history = []

    # Chat System Continuous Loop
    while True:
        try:
            # User types message
            user_input = console.input("\n[bold green]You:[/] ")
            
            # Commands to end program
            if user_input.lower() in ['exit', 'quit']:
                console.print("\n[bold yellow]Goodbye![/]")
                break
                
            if not user_input.strip():
                continue

            conversation_history.append({"role": "user", "content": user_input})
            
            # AI responds
            with console.status("[bold cyan]ELA is thinking...[/]", spinner="dots"):
                try:
                    response = client.messages.create(
                        model="claude-3-sonnet-20240229",
                        max_tokens=4096,
                        messages=conversation_history
                    )
                    
                    ai_response = response.content[0].text
                    conversation_history.append({"role": "assistant", "content": ai_response})
                    
                    console.print("\n[bold cyan]ELA:[/]")
                    console.print(Markdown(ai_response))
                    
                except AuthenticationError:
                    console.print("\n[bold red]Authentication Error:[/] Invalid API key. Please check your .env file.")
                    break
                except APIError as e:
                    console.print(f"\n[bold red]API Error:[/] {e}")
                except Exception as e:
                    console.print(f"\n[bold red]An unexpected error occurred:[/] {e}")

        # Interrupt safely
        except KeyboardInterrupt:
            console.print("\n\n[bold yellow]Chat interrupted by user. Goodbye![/]")
            break
        except EOFError:
            console.print("\n\n[bold yellow]Goodbye![/]")
            break

if __name__ == "__main__":
    main()