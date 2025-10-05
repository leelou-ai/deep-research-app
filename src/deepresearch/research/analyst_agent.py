from pydantic import BaseModel, Field
from agents import Agent, function_tool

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
    refined_research_request: str = Field(description="The refined research request")

class AnalystAgentUiHelper:
    def __init__(self):
        self.ui_reference = None
    
    def set_ui_reference(self, ui_instance):
        self.ui_reference = ui_instance

    def show_questions_in_ui(self, questions: list):
        """Show questions in the UI if available."""
        if self.ui_reference:
            # You can add methods to UI to update questions dynamically
            #self.ui_reference.show_questions(questions)
            print("show_questions_in_ui...")
            print(questions)

        return None
    
    def get_user_answers_from_ui(self):
        """Get user answers from UI if available."""
        #if self.ui_reference:
            # You can add methods to UI to get current answers
        #    return self.ui_reference.get_current_answers()
        return ["Pickleball tournament 2025", "Pickleball strategy 2025", "Pickleball game 2025"]
    
    def ask_clarifying_questions(self, questions: list[str]) -> list[tuple[str, str]]:
        """Ask clarifying questions to the user."""
        self.show_questions_in_ui(questions)
        answers = self.get_user_answers_from_ui()
        
        return zip(questions, answers)

# Global helper instance
analyst_ui_helper = AnalystAgentUiHelper()

@function_tool
def ask_clarifying_questions_tool(questions: list[str]) -> str:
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
    
    questions_and_answers = analyst_ui_helper.ask_clarifying_questions(questions)

    result = f"Here are the questions and answers:\n"
    for question, answer in questions_and_answers:
        result += f"\n{question}: {answer}"
    
    print(result)
    return result

class AnalystAgent:
    """Wrapper for analyst agent to add UI interaction capabilities."""
    
    def __init__(self):
        self.ui_reference = None
        
        self.agent = Agent(
            name="Research Analyst",
            tools=[ask_clarifying_questions_tool],
            instructions=INSTRUCTIONS,
            model="gpt-4o-mini",
            output_type=RefinedResearchRequest
        )
    
    def get_agent(self):
        """Get the agent."""
        return self.agent
    
    def set_ui_reference(self, ui_instance):
        """Set reference to UI instance."""
        global analyst_ui_helper
        self.ui_reference = ui_instance
        analyst_ui_helper.set_ui_reference(ui_instance)
        return self
        
    def run(self, query: str):
        """Run the analyst agent."""
        return self.agent.run(query)
    
    def as_tool(self, tool_name: str, tool_description: str):
        """Create tool representation of this agent."""
        return self.agent.as_tool(tool_name, tool_description)

    