# Competitor Analysis Agent

AI-powered competitive intelligence system that scrapes competitor websites and generates strategic analysis reports.

## Features

- **Multi-Agent System**: Research → Analysis → Report agents working collaboratively
- **Web Scraping**: Automated data extraction using Bright Data MCP tools  
- **Strategic Analysis**: Pricing comparison, feature analysis, market gap identification
- **Export Options**: Download reports in Markdown, Text, or JSON formats

## Workflow

```
Input URLs → Research Agent → Analysis Agent → Report Agent → Final Report
```

## Installation

1. **Install Dependencies**
   ```bash
   pip install streamlit python-dotenv crewai crewai-tools
   npm install -g @brightdata/mcp
   ```

2. **Environment Setup**
   Create `.env` file:
   ```env
   OPENAI_API_KEY=your_openai_api_key
   BRIGHT_DATA_API_TOKEN=your_bright_data_token
   WEB_UNLOCKER_ZONE=your_web_unlocker_zone
   BROWSER_ZONE=your_browser_zone
   ```

## Usage

```bash
streamlit run competitor_analysis.py
```

1. Enter competitor website URLs (1-5 competitors)
2. Click "Start Analysis" 
3. Download reports in Markdown, Text, or JSON format

## Requirements

- **OpenAI API**: GPT-3.5-turbo for AI agent reasoning
- **Bright Data**: Web scraping with anti-bot protection

## Troubleshooting

**Common Issues:**
- Verify API credentials in `.env` file
- Ensure URLs start with http/https
- Check Streamlit logs for detailed errors