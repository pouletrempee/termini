import os
import sys
import json
from pathlib import Path

import google.generativeai as genai
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.live import Live

try:
    import msvcrt
except ImportError:
    msvcrt = None

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

config_path = Path.home() / ".termini_config.json"
console = Console()

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def banner():
    clear()
    text = r"""
               _______                  _       _ 
              |__   __|                (_)     (_)
                 | | ___ _ __ _ __ ___  _ _ __  _ 
                 | |/ _ \ '__| '_ ` _ \| | '_ \| |
                 | |  __/ |  | | | | | | | | | | |
                 |_|\___|_|  |_| |_| |_|_|_| |_|_|
                                     
 ✨ Gemini in Terminal - poule_trempee https://pouletrempee.pages.dev/ ✨
    """
    console.print(Panel(text, style="bold cyan", expand=False))

def load_key():
    if config_path.exists():
        try:
            with open(config_path, "r") as f:
                return json.load(f).get("api_key")
        except:
            return None
    return None

def save_key(key):
    try:
        with open(config_path, "w") as f:
            json.dump({"api_key": key}, f)
        console.print("[green]Saved![/green]")
    except Exception as e:
        console.print(f"[red]Error saving: {e}[/red]")

def get_key():
    key = load_key()
    if key:
        console.print("[bold green]Key loaded.[/bold green]")
        return key
    
    console.print("[yellow]Key not found.[/yellow]")
    
    if msvcrt:
        console.print("Enter [bold blue]Gemini API Key[/bold blue]: ", end="")
        chars = []
        while True:
            ch = msvcrt.getch()
            if ch in (b'\r', b'\n'):
                print()
                break
            elif ch == b'\x08':
                if chars:
                    chars.pop()
                    sys.stdout.write('\b \b')
                    sys.stdout.flush()
            elif ch == b'\x03':
                raise KeyboardInterrupt
            else:
                try:
                    c = ch.decode('utf-8')
                    chars.append(c)
                    sys.stdout.write('*')
                    sys.stdout.flush()
                except:
                    pass
        key = "".join(chars)
    else:
        key = Prompt.ask("Enter [bold blue]Gemini API Key[/bold blue]", password=True)
    
    if Confirm.ask("Save key?"):
        save_key(key)
        
    return key

def main():
    banner()
    
    try:
        key = get_key()
        genai.configure(api_key=key)
        
        model = genai.GenerativeModel('gemini-flash-latest')
        chat = model.start_chat(history=[])
        
        console.print("\n[bold purple]Termini ready. 'exit' to quit.[/bold purple]\n")
        
        while True:
            msg = Prompt.ask("[bold cyan]You[/bold cyan]")
            
            if msg.lower() in ['exit', 'quit']:
                console.print("[bold red]Bye![/bold red]")
                break
            
            if not msg.strip():
                continue

            with console.status("[bold green]Thinking...[/bold green]", spinner="dots"):
                try:
                    resp = chat.send_message(msg, stream=True)
                    
                    console.print("[bold magenta]Gemini:[/bold magenta]")
                    full_text = ""
                    with Live(Markdown(""), refresh_per_second=10) as live:
                         for chunk in resp:
                            if chunk.text:
                                full_text += chunk.text
                                live.update(Markdown(full_text))
                    console.print()
                    
                except Exception as e:
                    if "429" in str(e):
                         console.print(f"\n[bold yellow]Rate limit hit. Wait a sec...[/bold yellow]")
                    else:
                         console.print(f"\n[bold red]Error:[/bold red] {e}")

    except KeyboardInterrupt:
        console.print("\n[bold red]Bye![/bold red]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[bold red]Fatal:[/bold red] {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
