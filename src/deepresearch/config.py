"""
Configuration management for DeepResearch
"""

import os
import logging
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Config:
    """Configuration class for DeepResearch application."""
    
    openai_api_key: str
    sendgrid_api_key: str
    sender_email: str
    recipient_email: Optional[str] = None
    log_level: str = "INFO"
    verbose: bool = False
    
    @classmethod
    def load(cls, config_path: Optional[str] = None) -> "Config":
        """Load configuration from environment variables."""
        # Load environment variables
        if config_path:
            load_dotenv(config_path, override=True)
        else:
            load_dotenv(override=True)
        
        # Validate required environment variables
        required_vars = {
            "OPENAI_API_KEY": "OpenAI API key is required",
            "SENDGRID_API_KEY": "SendGrid API key is required", 
            "SENDER_EMAIL_ADDRESS": "Sender email address is required"
        }
        
        missing_vars = []
        for var, description in required_vars.items():
            if not os.getenv(var):
                missing_vars.append(f"{var}: {description}")
        
        if missing_vars:
            raise ValueError(
                f"Missing required environment variables:\n" + 
                "\n".join(missing_vars) +
                "\n\nPlease check your .env file or environment variables."
            )
        
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            sendgrid_api_key=os.getenv("SENDGRID_API_KEY"),
            sender_email=os.getenv("SENDER_EMAIL_ADDRESS"),
            recipient_email=os.getenv("RECIPIENT_EMAIL_ADDRESS"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            verbose=os.getenv("VERBOSE", "false").lower() == "true"
        )
    
    def enable_verbose_logging(self):
        """Enable verbose logging."""
        self.log_level = "DEBUG"
        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def setup_logging(self):
        """Setup logging configuration."""
        logging.basicConfig(
            level=getattr(logging, self.log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
