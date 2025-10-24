"""
Logging utilities for the persona document intelligence system.
"""
import logging
import os
from datetime import datetime
from typing import Optional

class PersonaLogger:
    """Custom logger for persona processing."""
    
    def __init__(self, log_dir: str = "logs", log_level: str = "INFO"):
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
        # Create logger
        self.logger = logging.getLogger("persona_doc_intelligence")
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # File handler
        log_file = os.path.join(log_dir, f"persona_processing_{datetime.now().strftime('%Y%m%d')}.log")
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, log_level.upper()))
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def log_persona_processing(self, persona_name: str, collection: str, 
                              num_sections: int, avg_score: float):
        """Log persona processing results."""
        self.logger.info(
            f"Processed {persona_name} for {collection}: "
            f"{num_sections} relevant sections, avg score: {avg_score:.3f}"
        )
    
    def log_collection_processing(self, collection: str, num_documents: int, 
                                 num_personas: int, processing_time: float):
        """Log collection processing results."""
        self.logger.info(
            f"Processed collection {collection}: {num_documents} documents, "
            f"{num_personas} personas in {processing_time:.2f}s"
        )
    
    def log_error(self, error: Exception, context: str = ""):
        """Log errors with context."""
        self.logger.error(f"Error in {context}: {str(error)}", exc_info=True)
    
    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)
    
    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message."""
        self.logger.error(message)
