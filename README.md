# Content Engine — From Zero to AI

> Your content creation and publishing workflow for LinkedIn + Instagram.

## Quick Start

```bash
# See all scheduled content
python3 tools/content_cli.py list

# See the dashboard
python3 tools/content_cli.py dashboard

# Update a post's status
python3 tools/content_cli.py status W1-01 ready

# Mark a post as published
python3 tools/content_cli.py publish W1-01

# Log performance metrics
python3 tools/content_cli.py metrics W1-01 --impressions 1500 --engagement 45 --leads 2

# Add a new post
python3 tools/content_cli.py new "Post title" --week 3 --type "Educational" --platform linkedin

# Regenerate the markdown calendar from JSON
python3 tools/content_cli.py export-md

# Adapt a LinkedIn post for Instagram
python3 tools/adapt_content.py drafts/week-01/01-smbs-waste-money-on-ai.md --format carousel
```

## Folder Structure

```
content-engine/
├── brand/              # Voice guide, LinkedIn profile copy, Instagram strategy
├── calendar/           # Content calendar (JSON + markdown) and topic bank
├── templates/          # Fill-in-the-blank templates for each post type
├── drafts/             # Ready-to-post content organized by week
├── tools/              # CLI tools for content workflow
└── analytics/          # Performance tracking
```

## How It Works

1. **Plan** — Pick topics from `calendar/topic-bank.md`
2. **Draft** — Copy a template from `templates/`, write in `drafts/week-XX/`
3. **Track** — Use `content_cli.py` to manage status (draft → ready → published → tracking)
4. **Adapt** — Use `adapt_content.py` to reformat LinkedIn posts for Instagram
5. **Measure** — Log metrics with `content_cli.py metrics` and review in `analytics/`

## Links

- [AI Transformation Action Plan](../secondbrain/projects/ai-transformation/ACTION-PLAN.md)
- [Notion Workspace](https://www.notion.so/309a28b07c4d8144bed0f05ac5cec892)
- [Research & Signal Detection](../secondbrain/projects/ai-transformation/research-approach.md)
