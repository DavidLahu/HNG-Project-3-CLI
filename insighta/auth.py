import secrets
import httpx
import webbrowser
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from insighta.config import save_credentials, load_credentials, clear_credentials, BASE_URL
from rich.console import Console

console = Console()

callback_result = {}


class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        callback_result["access_token"] = params.get("access_token", [None])[0]
        callback_result["refresh_token"] = params.get("refresh_token", [None])[0]
        callback_result["username"] = params.get("username", [None])[0]

        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b"""
            <html>
            <body style='font-family: sans-serif; text-align: center; padding: 50px'>
                <h2>Login successful!</h2>
                <p>You can close this tab and return to the terminal.</p>
            </body>
            </html>
        """)

    def log_message(self, format, *args):
        pass


def get_valid_token() -> str | None:
    creds = load_credentials()
    if not creds:
        return None

    try:
        response = httpx.post(
            f"{BASE_URL}/auth/refresh",
            json={"refresh_token": creds["refresh_token"]}
        )
        if response.status_code == 200:
            data = response.json()
            save_credentials(
                data["access_token"],
                data["refresh_token"],
                creds["username"]
            )
            return data["access_token"]
        else:
            # Refresh failed — clear credentials and prompt re-login
            clear_credentials()
            console.print("[bold yellow]Session expired. Please run: insighta login[/bold yellow]")
            return None
    except Exception:
        console.print("[bold red]Could not connect to server. Is the backend running?[/bold red]")
        return None


def login():
    server = HTTPServer(("localhost", 8080), CallbackHandler)

    def run_server():
        server.handle_request()

    thread = threading.Thread(target=run_server)
    thread.daemon = True
    thread.start()

    auth_url = f"{BASE_URL}/auth/github?source=cli"
    console.print("[bold blue]Opening browser for GitHub login...[/bold blue]")
    webbrowser.open(auth_url)

    thread.join(timeout=120)
    time.sleep(1)

    access_token = callback_result.get("access_token")
    refresh_token = callback_result.get("refresh_token")
    username = callback_result.get("username")

    if not access_token:
        console.print("[bold red]Login failed. No token received.[/bold red]")
        return

    save_credentials(access_token, refresh_token, username)
    console.print(f"[bold green]Logged in as @{username}[/bold green]")


def logout():
    creds = load_credentials()
    if not creds:
        console.print("[yellow]You are not logged in.[/yellow]")
        return

    try:
        httpx.post(
            f"{BASE_URL}/auth/logout",
            json={"refresh_token": creds["refresh_token"]}
        )
    except Exception:
        pass

    clear_credentials()
    console.print("[bold green]Logged out successfully.[/bold green]")


def whoami():
    creds = load_credentials()
    if not creds:
        console.print("[yellow]You are not logged in.[/yellow]")
        return
    console.print(f"[bold]Logged in as:[/bold] @{creds['username']}")