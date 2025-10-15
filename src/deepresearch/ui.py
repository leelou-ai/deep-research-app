"""
User Interface module for DeepResearch
Handles all Gradio UI components and interactions
"""

import gradio as gr
from typing import Callable, AsyncGenerator
from src.deepresearch.research.analyst_agent import NUM_OF_CLARIFYING_QUESTIONS
import traceback
from src.deepresearch.research.analyst_agent import analyst_ui_helper

class ResearchUI:
    """
    Handles the Gradio web interface for the research agent.
    Separated from business logic for better maintainability.
    """
    
    def __init__(self, request_submit_callback: Callable[[str], AsyncGenerator[str, None]] = None) -> None:
        self.request_submit_callback = request_submit_callback
        self.ui = None
        self.questions_group = None
        self.question_components = []
        self.answer_components = []
        self.pending_questions = []

    
    def create_interface(self) -> gr.Blocks:
        """Create and configure the Gradio interface."""
        
        with gr.Blocks(
            theme=gr.themes.Default(primary_hue="sky"),
            title="DeepResearch - AI Research Assistant"
        ) as ui:
            
            # Header
            gr.Markdown("""
            # 🔬 Deep Research
            ### AI-Powered Research Assistant
            
            Enter your research query below to get comprehensive analysis.
            """)

            # Hidden state for questions
            questions_state = gr.State([])
        
            
            # Main interface layout
            with gr.Row():
                with gr.Column(scale=2):
                    # Input components
                    query_input = gr.Textbox(
                        label="Research Query",
                        placeholder="e.g., 'Latest developments in quantum computing'",
                        lines=3,
                        value="Pickleball 2025"
                    )
                    
                    email_input = gr.Textbox(
                        label="Email (Optional)",
                        placeholder="your@email.com - Leave empty to view results only",
                        type="email"
                    )
                    
                    # Clarifying Questions Section (initially hidden)
                    with gr.Group(visible=False) as questions_group:
                        gr.Markdown(
                            """
                            <div style="padding: 20px;">
                                <h3 style="margin-top: 0; color: #0ea5e9;">🔍 Clarifying Questions</h3>
                                <p style="margin-bottom: 0; color: #6b7280;">Please answer these questions to help us provide better research:</p>
                            </div>
                            """
                        )
                        
                        # Store the questions group for later reference
                        self.questions_group = questions_group
                        
                        for i in range(NUM_OF_CLARIFYING_QUESTIONS):
                            question_component = gr.Markdown(
                                value=f"Question {i+1}",
                                label=f"Question {i+1}"
                            )
                            self.question_components.append(question_component)
                      
                            answer_component = gr.Textbox(
                                label="Your Answers",
                                placeholder=f"Answer {i+1}",
                                lines=4,
                                info=f"Please provide answer for the question {i+1}"
                            )
                            self.answer_components.append(answer_component)

                        # Answer submission button (initially hidden)
                        answer_btn = gr.Button(
                            "📝 Submit Answers",
                            variant="primary",
                            size="lg",
                            visible=False
                        )
                                    
                    # Action buttons
                    with gr.Row():
                        submit_btn = gr.Button(
                            "🔍 Start Research", 
                            variant="primary", 
                            size="lg"
                        )
    
                        clear_btn = gr.Button(
                            "🗑️ Clear", 
                            variant="secondary"
                        )
                
                with gr.Column(scale=3):
                    # Output area
                    output = gr.Markdown(
                        label="Research Results",
                        value="Enter a query and click 'Start Research' to begin...",
                        height=600
                    )
            
            # Event handlers
            submit_btn.click(
                fn=self._submit_research_request,
                inputs=[query_input, email_input],
                outputs=[output, questions_state],
                show_progress=True
            )
        
            clear_btn.click(
                fn=self._clear_interface,
                outputs=[query_input, email_input, output]
            )

            questions_state.change(
                fn=self.populate_questions,
                inputs=[questions_state],
                outputs=[
                    questions_group, 
                    *self.question_components, 
                    *self.answer_components, 
                    answer_btn
                ]
            )
            self.questions_state = questions_state

            answer_btn.click(
                fn=self.submit_answers_and_continue,
                inputs=[*self.answer_components],
                outputs=[questions_group, *self.question_components, *self.answer_components, answer_btn]
            )
        
        self.ui = ui
        return ui

    def show_questions(self, questions: list):
        """Store questions - will be picked up by async generator."""
        self.pending_questions = questions

    def populate_questions(self, questions: list):
        """Show questions in the UI."""
        outputs = []
        try:
            # 1) show the whole group
            outputs = [gr.update(visible=True)]

            # 2) set each question markdown
            for i in range(NUM_OF_CLARIFYING_QUESTIONS):
                text = questions[i] if i < len(questions) else ""
                # You can return either a string (the new Markdown value) or gr.update(value=...)
                outputs.append(gr.update(value=f"**Question {i+1}:** {text}"))

            # 3) (optional) clear answers and enable them
            for _ in range(NUM_OF_CLARIFYING_QUESTIONS):
                outputs.append(gr.update(value="", interactive=True))

            # 4) (optional) show the submit button
            outputs.append(gr.update(visible=True))
            
            return outputs

        except Exception as e:
            print(f"Error in show_questions: {e}")
            print("Full stack trace:")
            traceback.print_exc()
    
    def submit_answers_and_continue(self, *answer_values):  
        """Submit answers and continue the research process."""
        try:
            self.user_answers = list(answer_values)
            print(f"User answers: {self.user_answers}")

            self.pending_questions = []

            ui_updates = self._clear_question_group()
            
            analyst_ui_helper.set_user_answers(self.user_answers)
        
            return ui_updates

        except Exception as e:
            print(f"Error submitting answers: {e}")
            traceback.print_exc()

    def _clear_question_group(self):
        outputs = []

        outputs = [gr.update(visible=False)]

        for i in range(NUM_OF_CLARIFYING_QUESTIONS):
            outputs.append(gr.update(value=""))

        for _ in range(NUM_OF_CLARIFYING_QUESTIONS):
            outputs.append(gr.update(value="", interactive=True))

        outputs.append(gr.update(visible=False))
        
        return outputs
    
    async def _submit_research_request(self, query: str, email: str):
        """Process a research request from the UI."""
        if not query.strip():
            yield "Please enter a research query.", []
            return

        if email and email.strip():
            yield f"\n\n📧 Email will be sent to: {email}", []
        
        yield "Processing research request...\n\n", []
        
        async for update in self.request_submit_callback(query, email):
            questions = getattr(self, 'pending_questions', [])
            if questions:
                self.pending_questions = []
                yield update, questions
            else:
                yield update, gr.skip()
        
    def _clear_interface(self) -> tuple:
        """Clear all input and output fields."""
        return (
            "",  # Clear query input
            "",  # Clear email input
            "Enter a query and click 'Start Research' to begin..."  # Reset output
        )
    
    def launch(self, **kwargs) -> None:
        """
        Launch the Gradio interface.
        
        Args:
            **kwargs: Additional arguments passed to gr.Blocks.launch()
        """
        if not self.ui:
            self.create_interface()
        
        # Default launch settings
        launch_settings = {
            "inbrowser": True,
            "share": False,
            "server_name": "0.0.0.0",
            "server_port": 7860
        }
        
        # Override with user settings
        launch_settings.update(kwargs)
        
        self.ui.launch(**launch_settings)
    
    