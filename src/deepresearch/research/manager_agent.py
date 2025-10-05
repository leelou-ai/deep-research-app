import os
from pydantic import BaseModel
from agents import Agent, Runner, trace, gen_trace_id
from typing import Dict, Any, AsyncGenerator
from .writer_agent import ReportData
from .planner_agent import planner_agent
from .search_agent import search_agent
from .writer_agent import writer_agent
from .email_agent import email_agent


# Import other agents
from .analyst_agent import AnalystAgent

INSTRUCTIONS = """You are a research manager agent. You are responsible for managing the research process and ensuring that the research is completed to the highest standard.

Follow the following steps:
1. Understand the research request
2. If the request needs clarification, call research_request_clarification tool to ask clarifying questions to the user and receive the refined research request
4. Once refined research request is received, proceed with research planning by calling research_planning tool
5. Once research planning is complete, call web_search tool to search the web for the research
6. Once search is complete, call write_report tool to write the report
7. Once report is written, call send_email tool to send the report via email. Include the report in the email body.

Coordinate with other agents as needed.
When you receive clarifying questions back, present them to the user.
"""

class ManagerAgent:
    def __init__(self, ui_instance):
        self.ui_reference = ui_instance  # Store UI reference
        self.manager_agent = Agent(
            name="Research Manager",
            instructions=INSTRUCTIONS,
            model="gpt-4o-mini",
            tools=[
                AnalystAgent().set_ui_reference(self.ui_reference).get_agent().as_tool(
                    tool_name="research_request_clarification",
                    tool_description="Ask clarifying questions to the user to better understand their research request. Record the answers and use them to refine the research request."
                ),
                planner_agent.as_tool(
                    tool_name="research_planning",
                    tool_description="Plan the research to be done."
                ),
                search_agent.as_tool(
                    tool_name="web_search",
                    tool_description="Search the web for the research."
                ),
                writer_agent.as_tool(
                    tool_name="write_report",
                    tool_description="Write the report."
                ),
                email_agent.as_tool(
                    tool_name="send_email",
                    tool_description="Send the report via email."
                ),
            ],
        )

    async def run(self, query: str):
        trace_id = gen_trace_id()
        with trace("Research trace", trace_id=trace_id):
            print(f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}")
            yield f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}"

            yield "🔄 **Manager Agent**: Processing query...\n"
            
            try:
                # Run the agent
                result = await Runner.run(self.manager_agent, f"Query: {query}")
                print("\nManager Agent is done running!")
                
            except Exception as e:
                yield f"❌ **Manager Agent Error**: {str(e)}\n"
