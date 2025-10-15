#!/usr/bin/env python3
"""
DeepResearch - Agentic AI Research Assistant
Main entry point for the application
"""

import sys
from typing import Optional
import traceback

from src.deepresearch.agent import ResearchAgent
from src.deepresearch.config import Config

def main() -> None:
    """Main entry point."""
   
    try:
        config = Config.load()
        
        if config.verbose:
            config.enable_verbose_logging()
 
        # Launch web interface
        agent = ResearchAgent(config)
        agent.start_ui()

    except KeyboardInterrupt:
        print("\nGoodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"Unexpected error: {e}")
        print("\nFull stack trace:")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
