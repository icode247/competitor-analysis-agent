<div align="center">

<img src="https://raw.githubusercontent.com/Studio1HQ/Studio1HQ/main/assets/banners/competitor-analysis-agent.webp" alt="Competitor Analysis Agent with Bright Data: Multi-agent competitor research and reports with CrewAI and Bright Data MCP" width="100%" />

<br />
<br />

# Competitor Analysis Agent with Bright Data

### Multi-agent competitor research and reports with CrewAI and Bright Data MCP

A Streamlit app where CrewAI research, analysis and report agents scrape up to five competitor sites through the Bright Data MCP server and produce a strategic report you can download.

<br />

[![Built by Studio1](https://img.shields.io/badge/Built_by_Studio1-f97316?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxNjAgMTYwIiBmaWxsPSJub25lIj48cGF0aCBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGNsaXAtcnVsZT0iZXZlbm9kZCIgZD0iTTAgMzVDMCAxNi42ODA3IDE0LjA3NDQgMS42NDg0NCAzMiAwLjEyNjk1M1YxNDFINTEuMDUyM0M1Mi40MzA4IDEzNy4zNDQgNTQuNzQ0NiAxMzMuNjg5IDU3Ljk5MzggMTMwLjAzM0M2MS4xNDQ2IDEyNi41MDggNjQuNjg5MiAxMjMuNDQgNjguNjI3NyAxMjAuODI5QzcyLjU2NjIgMTE4LjM0OSA3Ni4zNTY5IDExNi43ODIgODAgMTE2LjEyOVY4Ni43NTQ0Qzc1LjQ3MDggODcuOTI5MiA3MS4zODQ2IDg5LjY5MTkgNjcuNzQxNSA5Mi4wNDE1QzY0IDk0LjUyMjUgNjAuNzUwOCA5Ny40NiA1Ny45OTM4IDEwMC44NTRDNTYuNTM0NSAxMDIuNzIgNTUuMjU0NSAxMDQuNjU5IDU0LjE1MzkgMTA2LjY3MVYwSDEyNUMxNDQuMzMgMCAxNjAgMTUuNjY5OSAxNjAgMzVWMTI1QzE2MCAxNDQuMzMgMTQ0LjMzIDE2MCAxMjUgMTYwSDEyNFYxOEgxMDQuOTQ4QzEwMy41NjkgMjEuNjgxNiAxMDEuMjU1IDI1LjM2MjggOTguMDA2MiAyOS4wNDQ0Qzk0Ljg1NTQgMzIuNTk0MiA5MS4zMTA4IDM1LjY4NDEgODcuMzcyMyAzOC4zMTRDODMuNDMzOCA0MC44MTIgNzkuNjQzMSA0Mi4zODk2IDc2IDQzLjA0NzRWNzIuNjMwNEM4MC41MjkyIDcxLjQ0NzMgODQuNjE1NCA2OS42NzI0IDg4LjI1ODUgNjcuMzA1N0M5MiA2NC44MDc2IDk1LjI0OTIgNjEuODQ5MSA5OC4wMDYyIDU4LjQzMDdDOTkuNDY1NSA1Ni41NTEzIDEwMC43NDUgNTQuNTk4NiAxMDEuODQ2IDUyLjU3MjNWMTYwSDM1QzE1LjY3IDE2MCAwIDE0NC4zMyAwIDEyNVYzNVoiIGZpbGw9IiNmZmZmZmYiLz48L3N2Zz4K)](https://studio1hq.com)
[![Built with Bright Data](https://img.shields.io/badge/Built_with_Bright_Data-141414?style=for-the-badge)](https://brightdata.com)

[Bright Data docs](https://docs.brightdata.com) &nbsp;·&nbsp; [Bright Data](https://brightdata.com) &nbsp;·&nbsp; [More examples](https://github.com/Studio1HQ) &nbsp;·&nbsp; [studio1hq.com](https://studio1hq.com)

</div>

<br />

## Overview

A Streamlit app that analyzes up to five competitor websites. Three CrewAI agents work in sequence: a Research agent scrapes each site, an Analysis agent compares pricing, features and market gaps, and a Report agent writes the final document.

Scraping goes through the Bright Data MCP server (`@brightdata/mcp`), launched over stdio with `npx`. The server uses a Web Unlocker zone and a Browser zone, so pages with anti-bot protection can still be read.

## Features

- **Multi-agent flow**: Research, Analysis and Report agents run in sequence.
- **Bright Data MCP scraping**: Agents get the MCP tools through CrewAI's `MCPServerAdapter`.
- **Strategic analysis**: Pricing comparison, feature analysis and market gap identification.
- **Streamlit UI**: Enter 1 to 5 competitor URLs and click Start Analysis.
- **Export**: Download the report as Markdown, text or JSON.

## Tech stack

| Layer | Tool |
| --- | --- |
| UI | [Streamlit](https://streamlit.io) |
| Agents | [CrewAI](https://www.crewai.com) and crewai-tools |
| Web data | [Bright Data MCP](https://brightdata.com) (Web Unlocker and Browser zones) |
| LLM | [OpenAI](https://platform.openai.com) GPT-3.5-turbo |

## Getting started

### Prerequisites

- Python 3 with pip
- Node.js (for `npx @brightdata/mcp`)
- A [Bright Data](https://brightdata.com) account with a Web Unlocker zone and a Browser zone
- An OpenAI API key

### Installation

```bash
git clone https://github.com/Studio1HQ/competitor-analysis-agent.git
cd competitor-analysis-agent
pip install streamlit python-dotenv crewai crewai-tools
npm install -g @brightdata/mcp
```

### Environment variables

Create a `.env` file:

| Variable | Description |
| --- | --- |
| `OPENAI_API_KEY` | OpenAI API key for agent reasoning. |
| `BRIGHT_DATA_API_TOKEN` | Bright Data API token (passed to the MCP server as `API_TOKEN`). |
| `WEB_UNLOCKER_ZONE` | Name of your Bright Data Web Unlocker zone. |
| `BROWSER_ZONE` | Name of your Bright Data Browser zone. |

### Run

```bash
streamlit run competitor_analysis.py
```

1. Enter 1 to 5 competitor URLs (they must start with http or https).
2. Click Start Analysis.
3. Download the report as Markdown, text or JSON.

## How it works

```text
Input URLs -> Research Agent -> Analysis Agent -> Report Agent -> Final Report
```

The whole app is in `competitor_analysis.py`. It starts the Bright Data MCP server with `StdioServerParameters` (`npx @brightdata/mcp`), passes the tools to the Research agent, and hands each stage's output to the next agent. If a run fails, check the credentials in `.env` and the Streamlit logs.

## Resources

- [Bright Data docs](https://docs.brightdata.com): MCP server and zone setup.
- [Bright Data](https://brightdata.com): Account and API token.
- [CrewAI docs](https://docs.crewai.com): Agents, tasks and MCP tools.

<br />

---

<div align="center">

<a href="https://studio1hq.com">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Studio1HQ/website/main/brand/studio1-logo-on-dark.svg" />
    <img src="https://raw.githubusercontent.com/Studio1HQ/website/main/brand/studio1-logo-on-light.svg" alt="Studio1" width="160" />
  </picture>
</a>

Built by **[Studio1](https://studio1hq.com)**, the technical content and DevRel partner for devtool teams. Made with [Bright Data](https://brightdata.com).<br />
Browse more open-source examples at [github.com/Studio1HQ](https://github.com/Studio1HQ).

[![Website](https://img.shields.io/badge/studio1hq.com-0b0807?style=for-the-badge&logo=googlechrome&logoColor=white)](https://studio1hq.com)
[![Book a call](https://img.shields.io/badge/Book_a_strategy_call-f97316?style=for-the-badge&logo=googlecalendar&logoColor=white)](https://cal.com/studio1/collab)
[![X](https://img.shields.io/badge/%40Studio1HQ-141414?style=for-the-badge&logo=x&logoColor=white)](https://x.com/Studio1HQ)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0a66c2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/company/studio1hq/)

<sub><a href="https://studio1hq.com">studio1hq.com</a> · Technical content, docs, video and DevRel for devtools</sub>

</div>
