import streamlit as st
import os
import json
from datetime import datetime
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from crewai_tools import MCPServerAdapter
from crewai.llm import LLM
from mcp import StdioServerParameters

load_dotenv()


llm = LLM(
    model="gpt-3.5-turbo",
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0.7
)

server_params = StdioServerParameters(
    command="npx",
    args=["@brightdata/mcp"],
    env={
        "API_TOKEN": os.getenv("BRIGHT_DATA_API_TOKEN"),
        "WEB_UNLOCKER_ZONE": os.getenv("WEB_UNLOCKER_ZONE"),
        "BROWSER_ZONE": os.getenv("BROWSER_ZONE"),
    },
)


def build_research_agent(mcp_tools):
    return Agent(
        role="Competitor Researcher",
        goal="Extract competitor data: company info, products, pricing, and positioning.",
        backstory="Specialist in gathering competitive intelligence from websites.",
        tools=mcp_tools,
        llm=llm,
        max_iter=5,
        verbose=True,
    )


def build_analysis_agent():
    """Create the Analysis Agent responsible for strategic evaluation."""
    return Agent(
        role="Strategy Analyst",
        goal="Analyze competitors to identify market gaps, pricing strategies, and opportunities.",
        backstory="Analyst specialized in competitive positioning and market intelligence.",
        llm=llm,
        max_iter=2,
        verbose=False,
    )


def build_analysis_agent():
    """Create the Analysis Agent responsible for strategic evaluation."""
    return Agent(
        role="Strategy Analyst",
        goal="Analyze competitors to identify market gaps, pricing strategies, and opportunities.",
        backstory="Analyst specialized in competitive positioning and market intelligence.",
        llm=llm,
        max_iter=2,
        verbose=False,
    )


def build_report_agent():
    return Agent(
        role="Report Writer",
        goal="Create clear competitive intelligence reports with insights and recommendations.",
        backstory="Specialist in transforming analysis into actionable business reports.",
        llm=llm,
        max_iter=2,
        verbose=False,
    )


def build_research_task(agent, competitor_urls):
    return Task(
        description=f"""Research these competitor websites: {competitor_urls}

        IMPORTANT: If you encounter scraping issues, try these approaches:
        1. Use search_engine tool to find basic information about the companies
        2. Try scrape_as_markdown tool with different parameters
        3. Look for pricing pages by appending /pricing to the URLs
        4. Search for company information online if direct scraping fails

        For each competitor, extract:
        1. Company name and main value proposition
        2. Specific product/service offerings and key features  
        3. Exact pricing tiers and costs (check /pricing, /plans pages)
        4. Target customer segments and industries
        5. Key differentiators and unique selling points
        6. Customer testimonials or case studies

        If direct website scraping fails, use search engines to find this information about each company.""",
        expected_output="Detailed competitor profiles with specific pricing, features, target markets, and competitive positioning for each company.",
        agent=agent,
    )

class CompetitorDataCollector:
    """Handle all competitor data extraction operations."""
    
    def __init__(self):
        self.server_params = StdioServerParameters(
            command="npx",
            args=["@brightdata/mcp"],
            env={
                "API_TOKEN": os.getenv("BRIGHT_DATA_API_TOKEN"),
                "WEB_UNLOCKER_ZONE": os.getenv("WEB_UNLOCKER_ZONE"),
                "BROWSER_ZONE": os.getenv("BROWSER_ZONE"),
            },
        )
    
    def scrape_competitor_website(self, url, max_length=15000):
        """Extract content from competitor website using Bright Data MCP tools."""
        try:
            with MCPServerAdapter(self.server_params) as mcp_tools:
                if not mcp_tools:
                    st.warning("No MCP tools available for scraping")
                    return {"error": "No tools available", "url": url}
                
                for tool in mcp_tools:
                    try:
                        tool_name = getattr(tool, 'name', str(tool))
                        
                        if 'scrape_as_markdown' in tool_name:
                            try:
                                if hasattr(tool, '_run'):
                                    result = tool._run(url=url)
                                elif hasattr(tool, 'run'):
                                    result = tool.run(url=url)
                                elif hasattr(tool, '__call__'):
                                    result = tool(url=url)
                                else:
                                    result = tool.scrape_as_markdown(url=url)
                                
                                if result:
                                    content = self._extract_content_from_result(result)
                                    if content:
                                        cleaned = self._clean_content(content, max_length)
                                        return {
                                            "url": url,
                                            "content": cleaned,
                                            "scraped_at": datetime.now().isoformat(),
                                            "success": True
                                        }
                            except Exception as method_error:
                                st.warning(f"Scraping method failed for {tool_name}: {str(method_error)}")
                                continue
                                
                    except Exception as tool_error:
                        st.warning(f"Tool {tool_name} failed for {url}: {str(tool_error)}")
                        continue
                
                st.warning(f"No scrape_as_markdown tool could process: {url}")
                return {"error": "Scraping failed", "url": url, "success": False}
                
        except Exception as e:
            st.error(f"Failed to scrape {url}: {str(e)}")
            return {"error": str(e), "url": url, "success": False}
    
    def _extract_content_from_result(self, result):
        """Extract content from MCP tool result."""
        if isinstance(result, str):
            return result
        elif isinstance(result, dict):
            for key in ['content', 'text', 'body', 'markdown', 'html']:
                if key in result and result[key]:
                    return result[key]
        elif isinstance(result, list) and len(result) > 0:
            return str(result[0])
        
        return str(result) if result else ""
    
    def _clean_content(self, content, max_length):
        """Clean and format scraped content."""
        if isinstance(content, dict):
            content = content.get('text', content.get('content', str(content)))
        
        # Remove HTML tags if present
        if '<' in content and '>' in content:
            import re
            content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
            content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
            content = re.sub(r'<[^>]+>', '', content)
        
        # Clean whitespace
        lines = (line.strip() for line in content.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text[:max_length]
    
    def extract_pricing_info(self, content):
        """Parse pricing information from scraped content."""
        import re
        
        pricing_patterns = {
            'currency_amounts': r'\$\d+(?:,\d{3})*(?:\.\d{2})?|\d+(?:,\d{3})*(?:\.\d{2})?\s*(?:USD|EUR|GBP)',
            'plan_names': r'(?:Basic|Pro|Professional|Enterprise|Starter|Premium|Business|Standard|Plus|Ultimate)\s*(?:Plan|Tier)?',
            'billing_terms': r'(?:per month|per year|monthly|annually|\/month|\/year|\/mo|\/yr|billed monthly|billed annually)'
        }
        
        pricing_data = {
            'amounts': list(set(re.findall(pricing_patterns['currency_amounts'], content, re.IGNORECASE))),
            'plans': list(set(re.findall(pricing_patterns['plan_names'], content, re.IGNORECASE))),
            'terms': list(set(re.findall(pricing_patterns['billing_terms'], content, re.IGNORECASE)))
        }
        
        return pricing_data
    
    def extract_features(self, content):
        """Identify key product features mentioned in content."""
        feature_keywords = [
            'integration', 'API', 'automation', 'analytics', 'dashboard',
            'reporting', 'collaboration', 'security', 'mobile app',
            'customer support', '24/7', 'cloud-based', 'real-time',
            'customization', 'scalability'
        ]
        
        features_found = []
        content_lower = content.lower()
        
        for keyword in feature_keywords:
            if keyword.lower() in content_lower:
                features_found.append(keyword)
        
        return features_found


def build_analysis_task(agent):
    return Task(
        description="""Analyze the competitor research data to provide actionable business insights:
        
        1. Compare pricing strategies and identify pricing gaps or opportunities
        2. Analyze feature differences and identify what competitors offer that we don't
        3. Identify target market overlaps and underserved segments
        4. Score each competitor on: product quality, pricing, market reach, innovation
        5. Identify the biggest competitive threats and opportunities
        6. Recommend specific actions we can take to compete better
        
        Focus on practical, actionable insights that can inform business strategy.""",
        expected_output="Strategic analysis with specific competitive insights, pricing recommendations, feature gaps, market opportunities, and competitor threat assessments.",
        agent=agent,
    )



def build_report_task(agent):
    return Task(
        description="""Create a comprehensive competitive intelligence report that business leaders can act on:
        
        1. Executive Summary: Key findings and top 3 recommendations
        2. Competitor Profiles: Detailed breakdown of each competitor's strengths, weaknesses, pricing, and positioning
        3. Competitive Analysis: Direct feature and pricing comparisons in table format
        4. Strategic Recommendations: Specific actions to take based on the analysis
        5. Market Opportunities: Underserved segments and gaps we can exploit
        
        Make it practical and actionable - focus on what we should DO with this information.""",
        expected_output="Executive-ready competitive intelligence report with specific competitor data, actionable recommendations, and strategic insights for business decision-making.",
        agent=agent,
    )



def main():
    st.set_page_config(
        page_title="Competitor Intelligence System",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 Competitor Analysis")
    st.markdown("AI-powered competitive intelligence reports")
    
    # Sidebar configuration
    st.sidebar.header("Configuration")
    
    num_competitors = st.sidebar.number_input("Competitors to analyze", 1, 5, 3)
    
    competitor_urls = []
    for i in range(num_competitors):
        url = st.sidebar.text_input(f"URL {i+1}", placeholder="https://example.com", key=f"url_{i}")
        if url and url.startswith('http'):
            competitor_urls.append(url)
    
    # Analysis trigger
    if competitor_urls:
        st.success(f"Ready to analyze {len(competitor_urls)} competitors")
    else:
        st.warning("Add competitor URLs to begin")
    
    analyze_button = st.button("Start Analysis", type="primary", disabled=len(competitor_urls) == 0)
    
    if analyze_button and competitor_urls:
        try:
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Create tabs for results
            tab1, tab2 = st.tabs(["Agent Progress", "Report"])
            
            with tab1:
                agent_status = st.container()
            
            # Step 1: Initialize agents
            status_text.text("🤖 Initializing AI agent team...")
            progress_bar.progress(0.1)
            
            with MCPServerAdapter(server_params) as mcp_tools:
                with agent_status:
                    st.markdown("#### Agent Initialization")
                    
                research_agent = build_research_agent(mcp_tools)
                st.success("✅ Research Agent: Ready to collect competitor data")
                
                analysis_agent = build_analysis_agent()
                st.success("✅ Analysis Agent: Ready to evaluate competitive position")
                
                report_agent = build_report_agent()
                st.success("✅ Report Agent: Ready to synthesize insights")
                
                st.markdown("---")
                st.markdown("#### Agent Collaboration Workflow")
                st.write("**Phase 1:** Research Agent scrapes competitor websites")
                st.write("**Phase 2:** Analysis Agent processes data and generates insights")
                st.write("**Phase 3:** Report Agent creates executive-ready intelligence")
                
                # Step 2: Create tasks
                status_text.text("📋 Defining analysis tasks and workflows...")
                progress_bar.progress(0.2)
                
                research_task = build_research_task(research_agent, competitor_urls)
                analysis_task = build_analysis_task(analysis_agent)
                report_task = build_report_task(report_agent)
                
                with agent_status:
                    st.markdown("---")
                    st.info("📋 Tasks configured: Research → Analysis → Report")
                
                # Step 3: Assemble crew
                status_text.text("👥 Assembling multi-agent crew...")
                progress_bar.progress(0.3)
                
                crew = Crew(
                    agents=[research_agent, analysis_agent, report_agent],
                    tasks=[research_task, analysis_task, report_task],
                    process=Process.sequential,
                    verbose=True
                )
                
                with agent_status:
                    st.success("✅ Crew assembled: 3 agents working collaboratively")
                
                # Step 4: Execute workflow
                status_text.text("🔄 Agents executing competitive intelligence workflow...")
                progress_bar.progress(0.4)
                
                with agent_status:
                    st.markdown("---")
                    st.markdown("#### Workflow Execution")
                    
                    research_status = st.empty()
                    research_status.info("🔍 **Research Agent:** Scraping competitor websites...")
                
                # Kickoff crew workflow
                progress_bar.progress(0.5)
                result = crew.kickoff()
                
                progress_bar.progress(0.7)
                with agent_status:
                    research_status.success("✅ **Research Agent:** Data collection complete")
                    
                    analysis_status = st.empty()
                    analysis_status.info("📊 **Analysis Agent:** Evaluating competitive landscape...")
                
                progress_bar.progress(0.85)
                with agent_status:
                    analysis_status.success("✅ **Analysis Agent:** Strategic insights generated")
                    
                    report_status = st.empty()
                    report_status.info("📝 **Report Agent:** Synthesizing intelligence report...")
                
                progress_bar.progress(0.95)
                with agent_status:
                    report_status.success("✅ **Report Agent:** Report generation complete")
                
                progress_bar.progress(1.0)
                status_text.text("✅ Competitive intelligence analysis complete!")
                
                with agent_status:
                    st.markdown("---")
                    st.success("🎉 **All agents completed successfully!** Results available in tabs above.")
            
            # Parse and display results
            try:
                # Extract structured data from crew result
                result_str = str(result)
                
                # Display final report
                with tab2:
                    st.markdown("## Competitive Intelligence Report")
                    
                    # Display the complete report
                    st.markdown(result_str)
                    
                    st.markdown("---")
                    
                    # Download options
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.download_button(
                            label="📥 Download Markdown Report",
                            data=result_str,
                            file_name=f"competitor_analysis_{datetime.now().strftime('%Y%m%d')}.md",
                            mime="text/markdown"
                        )
                    
                    with col2:
                        # Convert to simple text for download
                        text_report = result_str.replace('#', '').replace('*', '')
                        st.download_button(
                            label="📥 Download Text Report",
                            data=text_report,
                            file_name=f"competitor_analysis_{datetime.now().strftime('%Y%m%d')}.txt",
                            mime="text/plain"
                        )
                    
                    with col3:
                        # Create JSON summary
                        summary_json = json.dumps({
                            "analysis_date": datetime.now().isoformat(),
                            "competitors_analyzed": len(competitor_urls)
                        }, indent=2)
                        
                        st.download_button(
                            label="📥 Download Metadata (JSON)",
                            data=summary_json,
                            file_name=f"competitor_analysis_metadata_{datetime.now().strftime('%Y%m%d')}.json",
                            mime="application/json"
                        )
                
            except Exception as parse_error:
                st.error(f"Error parsing results: {str(parse_error)}")
                st.markdown("### Raw Results")
                st.code(str(result))
            
        except Exception as e:
            st.error(f"❌ Analysis failed: {str(e)}")
            st.markdown("### Troubleshooting")
            st.write("Common issues:")
            st.write("- Verify API credentials in .env file")
            st.write("- Check competitor URLs are accessible")
            st.write("- Ensure Bright Data zones are configured")
            st.write("- Confirm OpenAI API key has sufficient credits")
    
    # Help section
    with st.sidebar:
        st.markdown("---")
        st.markdown("### 💡 Usage Tips")
        st.markdown("""
        **Best Practices:**
        - Use competitor homepage URLs
        - Include 2-5 competitors for best results
        - Select relevant focus areas
        - Review agent activity in real-time
        
        **Report Uses:**
        - Strategic planning sessions
        - Product roadmap prioritization
        - Sales competitive intelligence
        - Market positioning decisions
        """)

if __name__ == "__main__":
    main()
