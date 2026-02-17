#!/usr/bin/env python3
"""Content Engine CLI — manage your content workflow from the terminal."""

import json
import os
from datetime import date, datetime
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

CALENDAR_PATH = Path(__file__).parent.parent / "calendar" / "content-calendar.json"
CALENDAR_MD_PATH = Path(__file__).parent.parent / "calendar" / "content-calendar.md"

VALID_STATUSES = ["draft", "ready", "published", "tracking"]
VALID_PLATFORMS = ["linkedin", "instagram"]


def load_calendar() -> list[dict]:
    """Load the content calendar from JSON."""
    if not CALENDAR_PATH.exists():
        console.print("[red]No content-calendar.json found.[/red]")
        raise SystemExit(1)
    with open(CALENDAR_PATH) as f:
        return json.load(f)


def save_calendar(data: list[dict]) -> None:
    """Save the content calendar to JSON."""
    with open(CALENDAR_PATH, "w") as f:
        json.dump(data, f, indent=2)
    console.print(f"[dim]Saved to {CALENDAR_PATH}[/dim]")


@click.group()
def cli():
    """Content Engine CLI — manage your content workflow."""
    pass


@cli.command()
@click.option("--week", type=int, help="Filter by week number")
@click.option("--status", type=click.Choice(VALID_STATUSES), help="Filter by status")
@click.option("--platform", type=click.Choice(VALID_PLATFORMS), help="Filter by platform")
def list(week: int | None, status: str | None, platform: str | None):
    """List all posts in the content calendar."""
    data = load_calendar()

    if week:
        data = [p for p in data if p["week"] == week]
    if status:
        data = [p for p in data if p["status"] == status]
    if platform:
        data = [p for p in data if p["platform"] == platform]

    if not data:
        console.print("[yellow]No posts match your filters.[/yellow]")
        return

    table = Table(title="Content Calendar", show_lines=True)
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Week", justify="center")
    table.add_column("Date", style="dim")
    table.add_column("Title", style="bold", max_width=45)
    table.add_column("Type")
    table.add_column("Platform")
    table.add_column("Status")

    status_colors = {
        "draft": "yellow",
        "ready": "blue",
        "published": "green",
        "tracking": "magenta",
    }

    for post in data:
        status_style = status_colors.get(post["status"], "white")
        table.add_row(
            post["id"],
            str(post["week"]),
            post.get("target_date", "—"),
            post["title"],
            post["type"],
            post["platform"],
            f"[{status_style}]{post['status']}[/{status_style}]",
        )

    console.print(table)
    console.print(f"\n[dim]{len(data)} posts[/dim]")


@cli.command()
@click.argument("post_id")
@click.argument("new_status", type=click.Choice(VALID_STATUSES))
def status(post_id: str, new_status: str):
    """Update a post's status (draft → ready → published → tracking)."""
    data = load_calendar()
    post = next((p for p in data if p["id"] == post_id), None)

    if not post:
        console.print(f"[red]Post '{post_id}' not found.[/red]")
        raise SystemExit(1)

    old_status = post["status"]
    post["status"] = new_status
    save_calendar(data)

    console.print(
        f"[green]Updated {post_id}:[/green] {old_status} → [bold]{new_status}[/bold]"
    )


@cli.command()
@click.argument("post_id")
def publish(post_id: str):
    """Mark a post as published and set the publish date to today."""
    data = load_calendar()
    post = next((p for p in data if p["id"] == post_id), None)

    if not post:
        console.print(f"[red]Post '{post_id}' not found.[/red]")
        raise SystemExit(1)

    post["status"] = "published"
    post["publish_date"] = date.today().isoformat()
    save_calendar(data)

    console.print(
        f"[green]Published {post_id}:[/green] '{post['title']}' on {post['publish_date']}"
    )


@cli.command()
@click.argument("post_id")
@click.option("--impressions", type=int, help="Number of impressions")
@click.option("--engagement", type=int, help="Number of engagements (likes, comments, shares)")
@click.option("--leads", type=int, help="Number of leads generated")
def metrics(post_id: str, impressions: int | None, engagement: int | None, leads: int | None):
    """Log performance metrics for a published post."""
    data = load_calendar()
    post = next((p for p in data if p["id"] == post_id), None)

    if not post:
        console.print(f"[red]Post '{post_id}' not found.[/red]")
        raise SystemExit(1)

    if "metrics" not in post:
        post["metrics"] = {}

    if impressions is not None:
        post["metrics"]["impressions"] = impressions
    if engagement is not None:
        post["metrics"]["engagement"] = engagement
    if leads is not None:
        post["metrics"]["leads"] = leads

    # Auto-move to tracking if metrics are being logged
    if post["status"] == "published":
        post["status"] = "tracking"

    save_calendar(data)

    console.print(f"[green]Metrics updated for {post_id}:[/green]")
    for key, val in post["metrics"].items():
        if val is not None:
            console.print(f"  {key}: {val}")


@cli.command()
def dashboard():
    """Show a content dashboard with stats overview."""
    data = load_calendar()

    # Status breakdown
    status_counts = {}
    for post in data:
        s = post["status"]
        status_counts[s] = status_counts.get(s, 0) + 1

    # Platform breakdown
    platform_counts = {}
    for post in data:
        p = post["platform"]
        platform_counts[p] = platform_counts.get(p, 0) + 1

    # Metrics summary
    total_impressions = 0
    total_engagement = 0
    total_leads = 0
    tracked_posts = 0
    for post in data:
        m = post.get("metrics", {})
        if m.get("impressions") is not None:
            total_impressions += m["impressions"]
            tracked_posts += 1
        if m.get("engagement") is not None:
            total_engagement += m["engagement"]
        if m.get("leads") is not None:
            total_leads += m["leads"]

    # Upcoming posts (draft or ready)
    upcoming = [p for p in data if p["status"] in ("draft", "ready")]
    upcoming.sort(key=lambda p: p.get("target_date", "9999"))

    # Build dashboard
    console.print()
    console.print(Panel("[bold]Content Engine Dashboard[/bold]", style="cyan"))

    # Status table
    status_table = Table(title="Post Status", show_lines=False)
    status_table.add_column("Status", style="bold")
    status_table.add_column("Count", justify="center")
    status_colors = {"draft": "yellow", "ready": "blue", "published": "green", "tracking": "magenta"}
    for s in VALID_STATUSES:
        count = status_counts.get(s, 0)
        color = status_colors.get(s, "white")
        if count > 0:
            status_table.add_row(f"[{color}]{s}[/{color}]", str(count))
    console.print(status_table)

    # Platform table
    platform_table = Table(title="By Platform", show_lines=False)
    platform_table.add_column("Platform", style="bold")
    platform_table.add_column("Count", justify="center")
    for p, c in platform_counts.items():
        platform_table.add_row(p, str(c))
    console.print(platform_table)

    # Metrics summary
    if tracked_posts > 0:
        metrics_table = Table(title="Performance (Tracked Posts)", show_lines=False)
        metrics_table.add_column("Metric", style="bold")
        metrics_table.add_column("Total", justify="right")
        metrics_table.add_column("Avg/Post", justify="right")
        metrics_table.add_row("Impressions", str(total_impressions), str(total_impressions // tracked_posts))
        metrics_table.add_row("Engagement", str(total_engagement), str(total_engagement // tracked_posts))
        metrics_table.add_row("Leads", str(total_leads), str(total_leads // tracked_posts))
        console.print(metrics_table)
    else:
        console.print("\n[dim]No metrics tracked yet. Publish posts and log metrics to see performance data.[/dim]")

    # Upcoming posts
    if upcoming:
        console.print(f"\n[bold]Next up:[/bold]")
        for post in upcoming[:5]:
            status_color = status_colors.get(post["status"], "white")
            console.print(
                f"  [{status_color}]{post['status']:>9}[/{status_color}]  "
                f"[cyan]{post['id']}[/cyan]  "
                f"[dim]{post.get('target_date', '—'):>10}[/dim]  "
                f"{post['title']}"
            )

    console.print(f"\n[dim]Total posts: {len(data)}[/dim]")


@cli.command()
@click.argument("title")
@click.option("--week", type=int, required=True, help="Week number")
@click.option("--type", "post_type", required=True, help="Post type (e.g., Educational, Contrarian Take)")
@click.option("--platform", type=click.Choice(VALID_PLATFORMS), default="linkedin", help="Platform")
@click.option("--date", "target_date", help="Target publish date (YYYY-MM-DD)")
@click.option("--hook", help="Hook / first line")
def new(title: str, week: int, post_type: str, platform: str, target_date: str | None, hook: str | None):
    """Add a new post to the content calendar."""
    data = load_calendar()

    # Generate ID
    existing_ids = {p["id"] for p in data}
    prefix = f"W{week}-"
    if platform == "instagram":
        prefix = f"W{week}-IG"

    counter = 1
    while True:
        new_id = f"{prefix}{counter:02d}" if platform == "linkedin" else f"{prefix}{counter}"
        if new_id not in existing_ids:
            break
        counter += 1

    # Generate draft file path
    if platform == "instagram":
        draft_dir = f"drafts/instagram"
    else:
        draft_dir = f"drafts/week-{week:02d}"

    safe_title = title.lower().replace(" ", "-").replace("'", "").replace('"', "")[:40]
    draft_file = f"{draft_dir}/{safe_title}.md"

    post = {
        "id": new_id,
        "title": title,
        "week": week,
        "type": post_type,
        "platform": platform,
        "status": "draft",
        "target_date": target_date,
        "publish_date": None,
        "hook": hook,
        "cta": None,
        "draft_file": draft_file,
        "instagram_format": None,
        "metrics": {
            "impressions": None,
            "engagement": None,
            "leads": None,
        },
    }

    data.append(post)
    save_calendar(data)

    # Create the draft directory if it doesn't exist
    full_draft_dir = Path(__file__).parent.parent / draft_dir
    full_draft_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"[green]Added:[/green] {new_id} — '{title}'")
    console.print(f"[dim]Draft file: {draft_file}[/dim]")


@cli.command("export-md")
def export_md():
    """Regenerate content-calendar.md from the JSON source."""
    data = load_calendar()

    # Group by week
    weeks: dict[int, list[dict]] = {}
    for post in data:
        w = post["week"]
        weeks.setdefault(w, []).append(post)

    lines = [
        "# Content Calendar",
        "",
        f"> Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')} (auto-generated by content_cli.py)",
        "",
    ]

    status_emoji = {
        "draft": "📝",
        "ready": "✅",
        "published": "🚀",
        "tracking": "📊",
    }

    for week_num in sorted(weeks.keys()):
        posts = weeks[week_num]
        posts.sort(key=lambda p: p.get("target_date") or "9999")

        lines.append(f"## Week {week_num}")
        lines.append("")
        lines.append("| Status | ID | Date | Title | Type | Platform |")
        lines.append("|--------|-----|------|-------|------|----------|")

        for post in posts:
            emoji = status_emoji.get(post["status"], "")
            target = post.get("target_date", "—") or "—"
            lines.append(
                f"| {emoji} {post['status']} | {post['id']} | {target} | {post['title']} | {post['type']} | {post['platform']} |"
            )

        lines.append("")

    # Summary
    total = len(data)
    by_status = {}
    for p in data:
        by_status[p["status"]] = by_status.get(p["status"], 0) + 1

    lines.append("## Summary")
    lines.append("")
    lines.append(f"**Total posts:** {total}")
    for s in VALID_STATUSES:
        if s in by_status:
            lines.append(f"- {status_emoji.get(s, '')} {s}: {by_status[s]}")
    lines.append("")

    md_content = "\n".join(lines)
    with open(CALENDAR_MD_PATH, "w") as f:
        f.write(md_content)

    console.print(f"[green]Exported to {CALENDAR_MD_PATH}[/green]")
    console.print(f"[dim]{total} posts across {len(weeks)} weeks[/dim]")


if __name__ == "__main__":
    cli()
