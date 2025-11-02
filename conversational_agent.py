"""
Conversational agent with memory capabilities using Ollama and LangChain.
"""

import os
import json
from typing import Dict, List, Any
from datetime import datetime

# LangChain imports
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from config import Config
from memory_system import ConversationalMemory, MemoryContextBuilder


class ConversationalAgent:
    """
    A conversational AI agent with persistent memory capabilities.
    """
    
    def __init__(self, session_id: str = None, model_name: str = None):
        """Initialize the conversational agent."""
        
        # Ensure Metal acceleration is enabled for macOS
        Config.ensure_metal_env()
        
        # Set session ID
        self.session_id = session_id or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize Ollama LLM
        self.llm = OllamaLLM(
            base_url=Config.OLLAMA_BASE_URL,
            model=model_name or Config.OLLAMA_MODEL,
            temperature=Config.TEMPERATURE
        )
        
        # Initialize memory system
        self.memory = ConversationalMemory(
            session_id=self.session_id,
            persist_directory=Config.MEMORY_STORE_PATH
        )
        
        # Initialize context builder
        self.context_builder = MemoryContextBuilder(self.memory)
        
        # Create prompt template
        self.prompt_template = ChatPromptTemplate.from_template(
            """You are a helpful AI assistant with access to conversation history and memory.

Context from memory and recent conversations:
{context}

Current conversation:
Human: {input}

Please provide a helpful, conversational response that takes into account the context and memory. 
If you remember information about the user from previous conversations, feel free to reference it naturally.

AI: """
        )
        
        # Create the processing chain
        self.chain = (
            self.prompt_template
            | self.llm
            | StrOutputParser()
        )
    
    def chat(self, user_input: str) -> str:
        """Process user input and return AI response with memory."""
        try:
            # Build context from memory
            context = self.context_builder.build_context(user_input)
            
            # Generate response
            response = self.chain.invoke({
                "context": context,
                "input": user_input
            })
            
            # Store interaction in memory
            self.memory.add_interaction(user_input, response)
            
            return response
            
        except Exception as e:
            error_msg = f"Error processing message: {str(e)}"
            print(error_msg)
            return "I apologize, but I encountered an error processing your message. Please try again."
    
    def search_memory(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Search through stored memories."""
        return self.memory.search_memory(query, k)
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get information about the current session."""
        memory_stats = self.memory.get_memory_stats()
        return {
            "session_id": self.session_id,
            "model": self.llm.model,
            "memory_stats": memory_stats
        }
    
    def clear_memory(self):
        """Clear all memory for this session."""
        self.memory.clear_memory()
