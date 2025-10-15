"""
Analyst Agent Module

This module provides the AnalystAgent class and related functionality for
clarifying research requests through interactive questioning.
"""

from typing import Optional, List, Dict, Any, Callable
import asyncio
import inspect
import logging

from pydantic import BaseModel, Field
from agents import Agent, function_tool
from agents.agent import StopAtTools
import asyncio
import inspect

# Configure logging
logger = logging.getLogger(__name__)

# Constants
NUM_OF_CLARIFYING_QUESTIONS = 3

INSTRUCTIONS = f"""You are a research analyst agent. Your job is to clarify research requests by asking targeted questions.

Follow these steps:
1. Analyze the research topic and identify areas that need clarification
2. Generate exactly {NUM_OF_CLARIFYING_QUESTIONS} specific, relevant questions
3. Use the ask_clarifying_questions_tool to present these questions to the user and get their answers
4. Use the answers to create a refined, detailed research request

Always use the ask_clarifying_questions_tool when you have questions to ask the user.
Be specific and actionable in your questions.
Output the refined research request in the following format
"""

class RefinedResearchRequest(BaseModel):
    """Model for refined research requests after clarification."""
    
    refined_research_request: str = Field(
        description="The refined and detailed research request based on user answers"
    )

class AnalystAgentUiHelper:
    def __init__(self):
        self.ui_reference = None
        self.user_answers = []
        self.waiting_for_answers = False
        self.resume_callback = None
    
    def set_ui_reference(self, ui_instance):
        self.ui_reference = ui_instance

    def show_questions_in_ui(self, questions: list):
        """Show questions in the UI if available."""
        if self.ui_reference:
            self.waiting_for_answers = True
            self.ui_reference.show_questions(questions)
        return None
    
    def set_resume_callback(self, callback):
        """Set callback to call when answers are ready."""
        self.resume_callback = callback
    
    def set_user_answers(self, answers: list):
        """Set user answers and mark as no longer waiting."""
        self.user_answers = answers
        self.waiting_for_answers = False

        if self.resume_callback:
            print(f"Calling resume callback with answers: {self.user_answers}")
        
            # Check if the callback is a coroutine function (async)
            if inspect.iscoroutinefunction(self.resume_callback):
                print("[Helper] Resume callback is async - scheduling as task")
                
                try:
                    # Try to get the running event loop
                    loop = asyncio.get_running_loop()
                    # Loop is running - create a task
                    asyncio.create_task(self.resume_callback(self.user_answers))
                    print("[Helper] Scheduled async callback as task")
                    
                except RuntimeError:
                    # No running event loop - this shouldn't happen in Gradio context
                    # but handle it just in case
                    print("[Helper] No running loop - creating new one")
                    asyncio.run(self.resume_callback(self.user_answers))
            else:
                # Sync callback - call normally
                print("[Helper] Resume callback is sync - calling directly")
                self.resume_callback(self.user_answers)
    
    def ask_clarifying_questions(self, questions: list[str]) -> None:
        """Ask clarifying questions to the user."""
        self.show_questions_in_ui(questions)

# Global helper instance
analyst_ui_helper = AnalystAgentUiHelper()

@function_tool
def ask_clarifying_questions_tool(questions: list[str]) -> dict:
    """
    Ask clarifying questions to the user and get their answers.
    
    Args:
        questions: List of questions to ask the user
        
    Returns:
        String containing the questions and their corresponding answers
    """
    global analyst_ui_helper
    
    # Show questions to user
    analyst_ui_helper.show_questions_in_ui(questions)
    
    return {"awaiting_input": True, "questions": questions}

class AnalystAgent:
    """Wrapper for analyst agent to add UI interaction capabilities."""
    
    def __init__(self):
        self.ui_reference = None
        self.agent = Agent(
            name="Research Analyst",
            tools=[ask_clarifying_questions_tool],
            instructions=INSTRUCTIONS,
            model="gpt-4o-mini",
            tool_use_behavior=StopAtTools(stop_at_tool_names=[ask_clarifying_questions_tool.name])
        )
        self.paused_session = None

    def __getattr__(self, name):
        """
        Delegate any undefined attributes/methods to the underlying agent.
        
        This allows the wrapper to act as a transparent proxy for the agent.
        """
        return getattr(self.agent, name)

    def set_ui_reference(self, ui_instance):
        """Set reference to UI instance."""
        global analyst_ui_helper
        self.ui_reference = ui_instance
        analyst_ui_helper.set_ui_reference(ui_instance)
        analyst_ui_helper.set_resume_callback(self.resume_with_answers)
        return self

    def run(self, query: str, session=None):
        """Run the agent."""
        result = self.agent.run(query, session=session)
        print(f"Analyst Agent running: {result}")

        if hasattr(result, 'awaiting_input') and result.awaiting_input:
            print(f"Stopped at tool: {result.awaiting_input}")
            self.paused_session = session

        return result

    def resume_with_answers(self, answers: list):
        """Resume the agent with answers."""
        if not self.paused_session:
            print("Warning: No paused session to resume")
            return None
        
        answer_message = self._format_answers_for_agent(answers)
        
        result = self.agent.run(
            answer_message,
            session=self.paused_session  
        )

        self._clear_paused_session()
        
        return result

    def _clear_paused_session(self):
        """Clear the paused session."""
        self.paused_session = None
        self.pending_result = None

    def _format_answers_for_agent(self, answers: list) -> str:
        """Format user answers in a way the agent can understand."""
        formatted = "The user has provided answers to the clarifying questions:\n\n"
        
        # Get the questions from pending_questions if available
        if hasattr(analyst_ui_helper, 'pending_questions') and analyst_ui_helper.pending_questions:
            questions = analyst_ui_helper.pending_questions
            for i, (question, answer) in enumerate(zip(questions, answers), 1):
                formatted += f"**Q{i}:** {question}\n"
                formatted += f"**A{i}:** {answer}\n\n"
        else:
            # Fallback if questions aren't available
            for i, answer in enumerate(answers, 1):
                formatted += f"**Answer {i}:** {answer}\n"
        
        formatted += "\nPlease use these answers to refine the research request."
        return formatted

    def as_tool(self, tool_name: str, tool_description: str):
        tool = self.agent.as_tool(tool_name, tool_description)

        return tool
    