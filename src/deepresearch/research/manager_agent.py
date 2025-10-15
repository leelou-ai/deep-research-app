import os
from pydantic import BaseModel
from agents import Agent, Runner, trace, gen_trace_id
from typing import Dict, Any, AsyncGenerator, Optional
from .writer_agent import ReportData
from .planner_agent import planner_agent
from .search_agent import search_agent
from .writer_agent import writer_agent
from .email_agent import create_email_agent
from agents import SQLiteSession
import asyncio
import uuid
import traceback

from agents.agent import StopAtTools
from .analyst_agent import analyst_ui_helper

# Import other agents
from .analyst_agent import AnalystAgent

INSTRUCTIONS = """You are a research manager agent. You are responsible for managing the research process and ensuring that the research is completed to the highest standard.

Follow the following steps:
1. Understand the research request
2. If the request needs clarification, call research_request_clarification tool to ask clarifying questions to the user
3. Once refined research request is received, proceed with research planning by calling research_planning tool
4. Once research planning is complete, call web_search tool to search the web for the research
5. Once search is complete, call write_report tool to write the report
6. Once report is written, call send_email tool to send the report via email. Include the report in the email body

Coordinate with other agents as needed.
When you receive clarifying questions back, present them to the user.
"""

DB_PATH = os.getenv("DB_PATH", "conversations.db")

def make_session(session_id: str):
    """
    Create or restore a session for a given conversation.
    This lets the Agent resume context across multiple runs.
    """
    return SQLiteSession(session_id, DB_PATH)

class ManagerAgent:
    def __init__(self, ui_instance) -> None:
        self.ui_reference = ui_instance  
        self.analyst_agent = AnalystAgent().set_ui_reference(self.ui_reference)
        self.paused_session = None
        self.resume_result = None
        self.resume_event = None
        self.current_trace_id = None  
        self.email_agent = None
        self.email_recipient = None
    
    def set_email_recipient(self, email: str) -> None:
        self.email_recipient = email
    
    def init_manager_agent(self) -> None:
        global analyst_ui_helper

        self.analyst_agent = AnalystAgent().set_ui_reference(self.ui_reference)
        analyst_ui_helper.set_resume_callback(self.resume_with_answers)

        self.email_agent = create_email_agent(self.email_recipient)

        self.manager_agent = Agent(
            name="Research Manager",
            instructions=INSTRUCTIONS,
            model="gpt-4o-mini",
            tools=[
                self.analyst_agent.as_tool(
                    tool_name="research_request_clarification",
                    tool_description="Ask clarifying questions to the user to better understand their research request. Record the answers and use them to refine the research request."
                ),
                planner_agent.as_tool(
                    tool_name="research_planning",
                    tool_description="Plan the research to be done"
                ),
                search_agent.as_tool(
                    tool_name="web_search",
                    tool_description="Search the web for the research."
                ),
                writer_agent.as_tool(
                    tool_name="write_report",
                    tool_description="Write the report."
                ),
                self.email_agent.as_tool(
                    tool_name="send_email",
                    tool_description=f"Send the report via email."
                )
            ],
            tool_use_behavior=StopAtTools(stop_at_tool_names=["research_request_clarification"]),
        )

    async def run(self, query: str):
        trace_id = gen_trace_id()
        self.current_trace_id = trace_id  # Store for resume
        
        with trace("Research trace", trace_id=trace_id):
            # 1) create a session id per interaction
            session_id = str(uuid.uuid4())
            session = make_session(session_id)

            # 3) Print the trace
            print(f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}")
            yield f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}"

            yield "**Manager Agent**: Processing query...\n"
            
            try:
                # Run the agent
                result = await Runner.run(
                    self.manager_agent,  # agent
                    f"Query: {query}",   # message
                    session=session      # session as keyword arg
                )

                if not result.final_output:
                    # Stopped/paused - no final output produced
                    print(f"**Manager Agent**: Agent stopped - waiting for input")
                    self.paused_session = session
                    yield "**Manager Agent**: Waiting for user input...\n"
                    
                    self.resume_event = asyncio.Event()
                    await self.resume_event.wait()
                    
                    if self.resume_result:
                        yield f"**Manager Agent Resumed**: {self.resume_result}\n"
                else:
                    # Has output - completed
                    yield f"**Manager Agent**: {result.final_output}\n"
                    
            except Exception as e:
                print(f"**Manager Agent Error**: {str(e)}")
                traceback.print_exc()
                yield f"**Manager Agent Error**: {str(e)}\n"

    async def resume_with_answers(self, answers: list):
        """Resume the agent with answers using the same trace_id."""
        if not self.paused_session:
            print("Warning: No paused session to resume")
            return  # Just return without a value in async generator
        
        print(f"[ManagerAgent] Resuming with {len(answers)} answers")
        
        answer_message = self._format_answers(answers)

        with trace("Research trace (resumed)", trace_id=self.current_trace_id):
            result = await Runner.run(
                self.manager_agent,
                answer_message,
                session=self.paused_session
            )

        self.resume_result = result
        self.paused_session = None
        
        if self.resume_event:
            self.resume_event.set()
    
    def _format_answers(self, answers: list) -> str:
        """Format user answers for the agent."""
        formatted = "User provided the following answers:\n\n"
        for i, answer in enumerate(answers, 1):
            formatted += f"**Answer {i}:** {answer}\n"
        formatted += "\nPlease proceed with the refined research request."
        return formatted