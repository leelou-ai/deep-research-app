"""
Research Agent - Core functionality for AI-powered research
"""

from dotenv import load_dotenv
from typing import AsyncGenerator, Dict, Any, List
from src.deepresearch.ui import ResearchUI
from src.deepresearch.research.analyst_agent import AnalystAgent
from src.deepresearch.research.manager_agent import ManagerAgent
import logging
            
load_dotenv(override=True)

# Configure logging
logger = logging.getLogger(__name__)

class ResearchAgent:
    """Main research agent that coordinates research operations."""
    
    def __init__(self, config=None):
        self.config = config
        self.manager_agent = None
        self.ui_instance = None 

    async def process_research_request(self, query: str, email: str):
        """
        Orchestrate the research process with agent handoffs.
        
        Args:
            query: The research query to process
            email: The email address to send the research report to
            
        Yields:
            Progress updates and agent interactions
        """
        yield "🔍 **Starting Research Process**\n\n"
        
        try:
            # Step 1: Manager agent receives the query
            yield "**Manager Agent**: Analyzing research request...\n"
            
            self.manager_agent = ManagerAgent(self.ui_instance)

            print(f"Initializing manager agent for {email}")
            self.manager_agent.set_email_recipient(email)
            self.manager_agent.init_manager_agent()

            print(f"Running manager agent with query: {query}")
            async for chunk in self.manager_agent.run(query):
                yield chunk

            print(f"Manager agent completed")
            
        except Exception as e:
            yield f"**Error during agent execution:** {str(e)}"

    def start_ui(self) -> None:
        """Launch the Gradio web interface for interactive research."""
        try:
            # Reuse existing UI instance or create new one
            if self.ui_instance is None:
                self.ui_instance = ResearchUI(request_submit_callback=self.process_research_request)
            
            self.ui_instance.launch()
        except Exception as e:
            print(f"Error launching UI: {e}")
            logger.error(f"Error launching UI: {e}")
            logger.error("Please check that all dependencies are installed (gradio, etc.)")
            
    