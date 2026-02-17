#!/usr/bin/env python3
"""Sync content calendar to Notion Content Calendar database.

SETUP REQUIRED:
1. Create a Notion integration at https://www.notion.so/my-integrations
2. Share your Content Calendar database with the integration
3. Set environment variables:
   export NOTION_API_KEY="your-api-key"
   export NOTION_CONTENT_CALENDAR_DB_ID="your-database-id"

This script maps content-calendar.json fields to the Notion Content Calendar
database schema defined in NOTION-WORKSPACE.md.
"""

import json
import os
import sys
from pathlib import Path

import click
from rich.console import Console

console = Console()

CALENDAR_PATH = Path(__file__).parent.parent / "calendar" / "content-calendar.json"

NOTION_API_KEY = os.environ.get("NOTION_API_KEY")
NOTION_DB_ID = os.environ.get("NOTION_CONTENT_CALENDAR_DB_ID")
NOTION_API_URL = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"


def check_config():
    """Verify Notion API credentials are configured."""
    if not NOTION_API_KEY:
        console.print("[red]NOTION_API_KEY not set.[/red]")
        console.print("\nTo set up Notion sync:")
        console.print("  1. Create an integration at https://www.notion.so/my-integrations")
        console.print("  2. Share your Content Calendar database with the integration")
        console.print('  3. Run: export NOTION_API_KEY="your-key"')
        console.print('  4. Run: export NOTION_CONTENT_CALENDAR_DB_ID="your-db-id"')
        raise SystemExit(1)
    if not NOTION_DB_ID:
        console.print("[red]NOTION_CONTENT_CALENDAR_DB_ID not set.[/red]")
        raise SystemExit(1)


def load_calendar() -> list[dict]:
    """Load the content calendar from JSON."""
    with open(CALENDAR_PATH) as f:
        return json.load(f)


def map_to_notion_properties(post: dict) -> dict:
    """Map a content-calendar.json entry to Notion database properties.

    Notion Content Calendar schema (from NOTION-WORKSPACE.md):
    - Title (title)
    - Platform (select): LinkedIn, Instagram, Twitter, Blog
    - Content Type (select): Educational, Contrarian, Story, Case Study, etc.
    - Status (select): Idea, Drafting, Ready, Published, Analyzing
    - Publish Date (date)
    - Content/Body (rich_text)
    - Hook/Opening (rich_text)
    - CTA (rich_text)
    - Link (url)
    - Impressions (number)
    - Engagement (number)
    - Leads Generated (number)
    """
    # Map local status to Notion status
    status_map = {
        "draft": "Drafting",
        "ready": "Ready",
        "published": "Published",
        "tracking": "Analyzing",
    }

    properties = {
        "Title": {"title": [{"text": {"content": post["title"]}}]},
        "Platform": {"select": {"name": post["platform"].title()}},
        "Content Type": {"select": {"name": post["type"]}},
        "Status": {"select": {"name": status_map.get(post["status"], "Idea")}},
    }

    if post.get("hook"):
        properties["Hook/Opening"] = {
            "rich_text": [{"text": {"content": post["hook"]}}]
        }

    if post.get("cta"):
        properties["CTA"] = {
            "rich_text": [{"text": {"content": post["cta"]}}]
        }

    # Date fields
    pub_date = post.get("publish_date") or post.get("target_date")
    if pub_date:
        properties["Publish Date"] = {"date": {"start": pub_date}}

    # Metrics
    metrics = post.get("metrics", {})
    if metrics.get("impressions") is not None:
        properties["Impressions"] = {"number": metrics["impressions"]}
    if metrics.get("engagement") is not None:
        properties["Engagement"] = {"number": metrics["engagement"]}
    if metrics.get("leads") is not None:
        properties["Leads Generated"] = {"number": metrics["leads"]}

    return properties


@click.group()
def cli():
    """Sync content calendar with Notion."""
    pass


@cli.command()
@click.option("--status", help="Only push posts with this status")
@click.option("--dry-run", is_flag=True, help="Show what would be pushed without actually doing it")
def push(status: str | None, dry_run: bool):
    """Push content calendar entries to Notion."""
    check_config()

    data = load_calendar()
    if status:
        data = [p for p in data if p["status"] == status]

    if not data:
        console.print("[yellow]No posts to push.[/yellow]")
        return

    console.print(f"[cyan]Pushing {len(data)} posts to Notion...[/cyan]")

    for post in data:
        properties = map_to_notion_properties(post)

        if dry_run:
            console.print(f"  [dim]Would push:[/dim] {post['id']} — {post['title']}")
            continue

        # TODO: Implement actual Notion API call when credentials are configured
        # import httpx
        # response = httpx.post(
        #     f"{NOTION_API_URL}/pages",
        #     headers={
        #         "Authorization": f"Bearer {NOTION_API_KEY}",
        #         "Notion-Version": NOTION_VERSION,
        #         "Content-Type": "application/json",
        #     },
        #     json={
        #         "parent": {"database_id": NOTION_DB_ID},
        #         "properties": properties,
        #     },
        # )
        # if response.status_code == 200:
        #     console.print(f"  [green]Pushed:[/green] {post['id']} — {post['title']}")
        # else:
        #     console.print(f"  [red]Failed:[/red] {post['id']} — {response.text}")

        console.print(f"  [yellow]Skipped (API not yet configured):[/yellow] {post['id']} — {post['title']}")

    if dry_run:
        console.print(f"\n[dim]Dry run complete. {len(data)} posts would be pushed.[/dim]")


@cli.command()
def pull():
    """Pull metrics from Notion back to the local calendar."""
    check_config()
    console.print("[yellow]Pull not yet implemented. Will sync metrics from Notion when API is configured.[/yellow]")


if __name__ == "__main__":
    cli()
