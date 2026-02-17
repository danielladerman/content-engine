#!/usr/bin/env python3
"""Cross-platform content adapter — restructure LinkedIn posts for Instagram."""

import re
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel

console = Console()


def extract_linkedin_post(content: str) -> dict:
    """Extract the LinkedIn post body and metadata from a draft file."""
    result = {"hook": "", "body": "", "title": ""}

    # Extract title
    title_match = re.search(r"^# (.+)$", content, re.MULTILINE)
    if title_match:
        result["title"] = title_match.group(1)

    # Extract hook
    hook_match = re.search(r"## Hook\s*\n\n(.+?)(?:\n\n|$)", content, re.DOTALL)
    if hook_match:
        result["hook"] = hook_match.group(1).strip()

    # Extract full post
    post_match = re.search(r"## Full Post\s*\n\n(.+?)(?=\n---|\n## Instagram)", content, re.DOTALL)
    if post_match:
        result["body"] = post_match.group(1).strip()

    return result


def extract_paragraphs(body: str) -> list[str]:
    """Split a LinkedIn post body into meaningful paragraphs."""
    paragraphs = []
    current = []

    for line in body.split("\n"):
        stripped = line.strip()
        if stripped == "":
            if current:
                paragraphs.append("\n".join(current))
                current = []
        else:
            current.append(stripped)

    if current:
        paragraphs.append("\n".join(current))

    return paragraphs


def extract_key_points(body: str) -> list[str]:
    """Extract bold key points and numbered/bulleted items from the body."""
    points = []

    # Find bold headers like **1. Point** or **Point:**
    bold_matches = re.findall(r"\*\*(.+?)\*\*", body)
    for match in bold_matches:
        cleaned = match.strip().rstrip(":")
        if len(cleaned) > 5:  # Skip very short bold text
            points.append(cleaned)

    # Find numbered items
    numbered = re.findall(r"^\d+\.\s+(.+)$", body, re.MULTILINE)
    points.extend(numbered)

    # Find bulleted items
    bulleted = re.findall(r"^[-•]\s+(.+)$", body, re.MULTILINE)
    points.extend(bulleted)

    # Deduplicate while preserving order
    seen = set()
    unique = []
    for p in points:
        clean = p.strip()
        if clean not in seen:
            seen.add(clean)
            unique.append(clean)

    return unique


def adapt_to_carousel(post: dict) -> str:
    """Generate an Instagram carousel structure from a LinkedIn post."""
    points = extract_key_points(post["body"])
    paragraphs = extract_paragraphs(post["body"])

    lines = [
        "# Instagram Carousel Adaptation",
        "",
        f"**Adapted from:** {post['title']}",
        "",
        "---",
        "",
        "## Slide 1 — Cover",
        f'**Text:** "{post["hook"]}"',
        "**Design:** Dark background, bold white text, From 0 to AI branding",
        "",
    ]

    # Use key points for slides, or fall back to paragraphs
    content_items = points if points else [p[:80] for p in paragraphs[1:7]]

    for i, item in enumerate(content_items[:6], start=2):
        lines.append(f"## Slide {i}")
        lines.append(f"**Text:** {item}")
        lines.append("")

    cta_slide = len(content_items[:6]) + 2
    lines.extend([
        f"## Slide {cta_slide} — CTA",
        '**Text:** "Save this for later. Follow @from0toai."',
        "**Design:** Match slide 1 branding",
        "",
        "---",
        "",
        "## Caption",
        "",
        f"{post['hook']}",
        "",
        f"Full breakdown in the carousel. Save this if it's useful.",
        "",
        "---",
        "",
        "## Hashtags (first comment)",
        "#FromZeroToAI #AIforBusiness #SmallBusinessAI #Automation #AIStrategy",
    ])

    return "\n".join(lines)


def adapt_to_reel(post: dict) -> str:
    """Generate an Instagram reel script from a LinkedIn post."""
    points = extract_key_points(post["body"])
    paragraphs = extract_paragraphs(post["body"])

    # Pick key content for reel scenes
    scene_content = points[:3] if points else [p[:60] for p in paragraphs[1:4]]

    lines = [
        "# Instagram Reel Script",
        "",
        f"**Adapted from:** {post['title']}",
        "**Target length:** 30-45 seconds",
        "",
        "---",
        "",
        "## Hook (0-3 seconds)",
        f'**On-screen text:** "{post["hook"]}"',
        "**Visual:** Talking head or bold text animation",
        "",
        "## Scene 1 (3-15 seconds)",
    ]

    if len(scene_content) > 0:
        lines.append(f"**Text overlay:** {scene_content[0]}")
        lines.append("**Visual:** Talking head or relevant screen recording")
        lines.append("")

    lines.append("## Scene 2 (15-30 seconds)")
    if len(scene_content) > 1:
        lines.append(f"**Text overlay:** {scene_content[1]}")
        lines.append("**Visual:** Supporting visual or demo")
        lines.append("")

    if len(scene_content) > 2:
        lines.append("## Scene 3 (30-40 seconds)")
        lines.append(f"**Text overlay:** {scene_content[2]}")
        lines.append("**Visual:** Result or payoff moment")
        lines.append("")

    lines.extend([
        "## CTA (final 5 seconds)",
        '**On-screen text:** "Follow @from0toai for more"',
        "",
        "---",
        "",
        "## Caption",
        "",
        f"{post['hook']} Full breakdown on LinkedIn. Follow for more.",
        "",
        "---",
        "",
        "## Production Notes",
        "- Add captions/subtitles (80% watch without sound)",
        "- Keep cuts every 3-5 seconds",
        "- Film vertically (9:16)",
    ])

    return "\n".join(lines)


@click.command()
@click.argument("draft_file", type=click.Path(exists=True))
@click.option(
    "--format", "output_format",
    type=click.Choice(["carousel", "reel"]),
    required=True,
    help="Instagram format to adapt to",
)
@click.option("--output", "-o", type=click.Path(), help="Output file path (default: print to terminal)")
def adapt(draft_file: str, output_format: str, output: str | None):
    """Adapt a LinkedIn draft for Instagram.

    Reads a draft markdown file and generates an Instagram-formatted version.
    """
    content = Path(draft_file).read_text()
    post = extract_linkedin_post(content)

    if not post["body"]:
        console.print("[red]Could not extract LinkedIn post content from the draft file.[/red]")
        console.print("[dim]Make sure the file has '## Hook' and '## Full Post' sections.[/dim]")
        raise SystemExit(1)

    console.print(f"[cyan]Adapting:[/cyan] {post['title']}")
    console.print(f"[cyan]Format:[/cyan] {output_format}")
    console.print()

    if output_format == "carousel":
        result = adapt_to_carousel(post)
    else:
        result = adapt_to_reel(post)

    if output:
        Path(output).write_text(result)
        console.print(f"[green]Written to {output}[/green]")
    else:
        console.print(Panel(result, title=f"Instagram {output_format.title()}", border_style="cyan"))


if __name__ == "__main__":
    adapt()
