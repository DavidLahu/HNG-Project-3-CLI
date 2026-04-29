import click
from insighta import auth, profiles


@click.group()
def cli():
    """Insighta Labs+ CLI"""
    pass


# ── Auth Commands ──────────────────────────────────────────────────

@cli.command()
def login():
    """Login with GitHub"""
    auth.login()


@cli.command()
def logout():
    """Logout and clear credentials"""
    auth.logout()


@cli.command()
def whoami():
    """Show current logged in user"""
    auth.whoami()


# ── Profiles Commands ──────────────────────────────────────────────

@cli.group()
def profiles_group():
    """Manage profiles"""
    pass


@profiles_group.command("list")
@click.option("--gender", default=None, help="Filter by gender")
@click.option("--country", default=None, help="Filter by country code")
@click.option("--age-group", default=None, help="Filter by age group")
@click.option("--min-age", default=None, type=int, help="Minimum age")
@click.option("--max-age", default=None, type=int, help="Maximum age")
@click.option("--sort-by", default=None, help="Sort by field")
@click.option("--order", default=None, help="Sort order (asc/desc)")
@click.option("--page", default=1, type=int, help="Page number")
@click.option("--limit", default=10, type=int, help="Results per page")
def list_cmd(gender, country, age_group, min_age, max_age, sort_by, order, page, limit):
    """List all profiles"""
    profiles.list_profiles(gender, country, age_group, min_age, max_age, sort_by, order, page, limit)


@profiles_group.command("get")
@click.argument("profile_id")
def get_cmd(profile_id):
    """Get a profile by ID"""
    profiles.get_profile(profile_id)


@profiles_group.command("search")
@click.argument("query")
@click.option("--page", default=1, type=int)
@click.option("--limit", default=10, type=int)
def search_cmd(query, page, limit):
    """Search profiles with natural language"""
    profiles.search_profiles(query, page, limit)


@profiles_group.command("create")
@click.option("--name", required=True, help="Name to create profile for")
def create_cmd(name):
    """Create a new profile (admin only)"""
    profiles.create_profile(name)


@profiles_group.command("export")
@click.option("--format", default="csv", help="Export format")
@click.option("--gender", default=None)
@click.option("--country", default=None)
@click.option("--age-group", default=None)
def export_cmd(format, gender, country, age_group):
    """Export profiles to CSV"""
    profiles.export_profiles(format, gender, country, age_group)


# Register profiles group under "profiles" command name
cli.add_command(profiles_group, name="profiles")