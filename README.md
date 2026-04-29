# Insighta CLI

A command line tool for interacting with the Insighta Labs+ platform.

## Installation

```bash
pip install -e .
```

## Usage

### Auth Commands

```bash
# Login with GitHub
insighta login

# Logout
insighta logout

# Show current user
insighta whoami
```

### Profile Commands

```bash
# List all profiles
insighta profiles list

# Filter profiles
insighta profiles list --gender male
insighta profiles list --country NG
insighta profiles list --age-group adult
insighta profiles list --min-age 25 --max-age 40

# Sort profiles
insighta profiles list --sort-by age --order desc

# Paginate
insighta profiles list --page 2 --limit 20

# Get a single profile
insighta profiles get <id>

# Search profiles
insighta profiles search "young males from nigeria"

# Create a profile (admin only)
insighta profiles create --name "Harriet Tubman"

# Export profiles to CSV
insighta profiles export --format csv
insighta profiles export --format csv --gender male --country NG
```

## Token Handling

- Tokens are stored at `~/.insighta/credentials.json`
- Every request automatically uses the stored access token
- If the access token is expired, the CLI automatically refreshes it using the refresh token
- If the refresh token is also expired, the CLI prompts you to run `insighta login` again

## Credentials File

```json
{
  "access_token": "...",
  "refresh_token": "...",
  "username": "yourusername"
}
```

## Backend URL

By default the CLI points to the live backend:

https://hng-project-3-backend-production.up.railway.app

To use a different backend set the environment variable:
```bash
export INSIGHTA_API_URL=http://localhost:8000
```