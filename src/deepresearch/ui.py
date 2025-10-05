"""
User Interface module for DeepResearch
Handles all Gradio UI components and interactions
"""

import gradio as gr
from typing import Callable, AsyncGenerator

class ResearchUI:
    """
    Handles the Gradio web interface for the research agent.
    Separated from business logic for better maintainability.
    """
    
    def __init__(self, request_submit_callback: Callable[[str], AsyncGenerator[str, None]] = None) -> None:
        self.request_submit_callback = request_submit_callback
        self.ui = None
        self.current_state = "initial"  # Track UI state: initial, waiting_for_answers, processing
        self.pending_questions = []
        self.original_query = ""
    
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
                        gr.Markdown("### 🤔 Clarifying Questions")
                        gr.Markdown("Please answer these questions to help us provide better research:")
                        
                        questions_display = gr.Markdown(
                            value="",
                            label="Questions"
                        )
                        
                        answers_input = gr.Textbox(
                            label="Your Answers",
                            placeholder="Answer 1 | Answer 2 | Answer 3 (separate answers with |)",
                            lines=4,
                            info="Please provide answers separated by | (pipe symbol)"
                        )
                    
                    # Action buttons
                    with gr.Row():
                        submit_btn = gr.Button(
                            "🔍 Start Research", 
                            variant="primary", 
                            size="lg"
                        )
                        
                        # Answer submission button (initially hidden)
                        answer_btn = gr.Button(
                            "📝 Submit Answers",
                            variant="primary",
                            size="lg",
                            visible=False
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
                outputs=[output],
                show_progress=True
            )
            
            query_input.submit(
                fn=self._submit_research_request,
                inputs=[query_input, email_input],
                outputs=[output],
                show_progress=True
            )
            
            # Handle answer submission
            # answer_btn.click(
            #     fn=self._submit_answers,
            #     inputs=[answers_input, email_input],
            #     outputs=[output, questions_group, submit_btn, answer_btn],
            #     show_progress=True
            # )
            
            clear_btn.click(
                fn=self._clear_interface,
                outputs=[query_input, email_input, output, questions_group, questions_display, answers_input, submit_btn, answer_btn]
            )
        
        self.ui = ui
        return ui
    
    async def _submit_research_request(self, query: str, email: str):
        """Process a research request from the UI."""
        if not query.strip():
            yield "⚠️ Please enter a research query."
            return
        
        if not self.request_submit_callback:
            yield "❌ No research function available. Please check configuration."
            return
        

        # Handle email sending if email is provided
        if email and email.strip():
            yield f"\n\n📧 Email will be sent to: {email}"
        
        yield "Processing research request...\n\n"
        
        # Call the research function passed from the agent
        async for update in self.request_submit_callback(query):
            yield update
        
    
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
    
    