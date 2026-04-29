import httpx
import click
from rich.console import Console
from rich.table import Table
from insighta.config import load_credentials, BASE_URL
from insighta.auth import get_valid_token

console = Console()


def get_headers():
    token = get_valid_token()
    if not token:
        console.print("[bold red]Not logged in. Run: insighta login[/bold red]")
        raise SystemExit(1)
    return {
        "Authorization": f"Bearer {token}",
        "X-API-Version": "1"
    }


def list_profiles(gender, country, age_group, min_age, max_age, sort_by, order, page, limit):
    params = {
        "page": page,
        "limit": limit,
    }
    if gender:
        params["gender"] = gender
    if country:
        params["country_id"] = country
    if age_group:
        params["age_group"] = age_group
    if min_age:
        params["min_age"] = min_age
    if max_age:
        params["max_age"] = max_age
    if sort_by:
        params["sort_by"] = sort_by
    if order:
        params["order"] = order

    with console.status("[bold green]Fetching profiles...[/bold green]"):
        response = httpx.get(
            f"{BASE_URL}/api/profiles",
            headers=get_headers(),
            params=params
        )

    if response.status_code != 200:
        console.print(f"[bold red]Error: {response.json().get('message', 'Unknown error')}[/bold red]")
        return

    data = response.json()
    profiles = data["data"]

    table = Table(title=f"Profiles (Page {data['page']} of {data['total_pages']})")
    table.add_column("ID", style="dim", no_wrap=True)
    table.add_column("Name")
    table.add_column("Gender")
    table.add_column("Age")
    table.add_column("Age Group")
    table.add_column("Country")

    for p in profiles:
        table.add_row(
            p["id"],
            p["name"],
            p["gender"],
            str(p["age"]),
            p["age_group"],
            p["country_id"]
        )

    console.print(table)
    console.print(f"Total: {data['total']} profiles")


def get_profile(profile_id):
    with console.status("[bold green]Fetching profile...[/bold green]"):
        response = httpx.get(
            f"{BASE_URL}/api/profiles/{profile_id}",
            headers=get_headers()
        )

    if response.status_code != 200:
        console.print(f"[bold red]Error: {response.json().get('message', 'Unknown error')}[/bold red]")
        return

    p = response.json()["data"]

    table = Table(title="Profile Detail")
    table.add_column("Field")
    table.add_column("Value")

    for key, value in p.items():
        table.add_row(str(key), str(value))

    console.print(table)


def search_profiles(query, page, limit):
    with console.status("[bold green]Searching profiles...[/bold green]"):
        response = httpx.get(
            f"{BASE_URL}/api/profiles/search",
            headers=get_headers(),
            params={"q": query, "page": page, "limit": limit}
        )

    if response.status_code != 200:
        console.print(f"[bold red]Error: {response.json().get('message', 'Unknown error')}[/bold red]")
        return

    data = response.json()
    profiles = data["data"]

    table = Table(title=f"Search Results for '{query}'")
    table.add_column("ID", style="dim", no_wrap=True)
    table.add_column("Name")
    table.add_column("Gender")
    table.add_column("Age")
    table.add_column("Age Group")
    table.add_column("Country")

    for p in profiles:
        table.add_row(
            p["id"],
            p["name"],
            p["gender"],
            str(p["age"]),
            p["age_group"],
            p["country_id"]
        )

    console.print(table)
    console.print(f"Total: {data['total']} results")


def create_profile(name):
    with console.status("[bold green]Creating profile...[/bold green]"):
        response = httpx.post(
            f"{BASE_URL}/api/profiles",
            headers=get_headers(),
            json={"name": name}
        )

    if response.status_code not in (200, 201):
        console.print(f"[bold red]Error: {response.json().get('message', 'Unknown error')}[/bold red]")
        return

    p = response.json()["data"]
    console.print(f"[bold green]Profile created successfully![/bold green]")

    table = Table(title="Created Profile")
    table.add_column("Field")
    table.add_column("Value")

    for key, value in p.items():
        table.add_row(str(key), str(value))

    console.print(table)


def export_profiles(format, gender, country, age_group):
    import os
    from datetime import datetime, timezone

    params = {"format": format}
    if gender:
        params["gender"] = gender
    if country:
        params["country_id"] = country
    if age_group:
        params["age_group"] = age_group

    with console.status("[bold green]Exporting profiles...[/bold green]"):
        response = httpx.get(
            f"{BASE_URL}/api/profiles/export",
            headers=get_headers(),
            params=params
        )

    if response.status_code != 200:
        console.print(f"[bold red]Export failed.[/bold red]")
        return

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    filename = f"profiles_{timestamp}.csv"
    filepath = os.path.join(os.getcwd(), filename)

    with open(filepath, "w") as f:
        f.write(response.text)

    console.print(f"[bold green]Exported to {filepath}[/bold green]")