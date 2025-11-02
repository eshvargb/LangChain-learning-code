"""
Memory management system for conversational AI.

Handles conversation history, vector storage, and memory retrieval.
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Any, Optional

# LangChain imports
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import Config


# ==============================
# Conversation Buffer
# ==============================
class ConversationBuffer:
    """Manages conversation history with token limit awareness."""

    def __init__(self, max_tokens: int = 4000, max_messages: int = 20):
        self.max_tokens = max_tokens
        self.max_messages = max_messages
        self.messages: List[BaseMessage] = []
        self.summary = ""

    def add_message(self, message: BaseMessage):
        """Add a message to the conversation buffer."""
        self.messages.append(message)
        self._trim_if_needed()

    def _trim_if_needed(self):
        """Trim messages if they exceed token or count limits."""
        total_tokens = sum(len(msg.content) // 4 for msg in self.messages)

        while (len(self.messages) > self.max_messages or total_tokens > self.max_tokens) and len(self.messages) > 2:
            removed = self.messages.pop(0)
            total_tokens -= len(removed.content) // 4

    def get_messages(self) -> List[BaseMessage]:
        """Get all messages in the buffer."""
        return self.messages.copy()

    def clear(self):
        """Clear all messages."""
        self.messages.clear()


# ==============================
# Conversational Memory
# ==============================
class ConversationalMemory:
    """Manages long-term conversational memory using vector storage."""

    def __init__(self, session_id: str, persist_directory: str = None):
        self.session_id = session_id
        self.persist_directory = persist_directory or Config.MEMORY_STORE_PATH

        # Ensure directory exists
        os.makedirs(self.persist_directory, exist_ok=True)

        # Initialize embeddings with Ollama
        self.embeddings = OllamaEmbeddings(
            base_url=Config.OLLAMA_BASE_URL,
            model=Config.OLLAMA_MODEL
        )

        # Initialize vector store
        self.vector_store = Chroma(
            collection_name=f"memory_{session_id}",
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )

        # Initialize conversation buffer
        self.conversation_buffer = ConversationBuffer(
            max_tokens=Config.MAX_MEMORY_TOKENS,
            max_messages=Config.MAX_CONVERSATION_HISTORY
        )

        # Text splitter for chunking long texts
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

    def add_interaction(self, human_message: str, ai_message: str):
        """Add a human-AI interaction to memory."""
        timestamp = datetime.now().isoformat()

        # Add to buffer
        self.conversation_buffer.add_message(HumanMessage(content=human_message))
        self.conversation_buffer.add_message(AIMessage(content=ai_message))

        # Prepare interaction text
        interaction_text = f"Human: {human_message}\nAI: {ai_message}"
        chunks = self.text_splitter.split_text(interaction_text)

        documents = [
            Document(
                page_content=chunk,
                metadata={
                    "session_id": self.session_id,
                    "timestamp": timestamp,
                    "interaction_type": "conversation",
                    "chunk_index": i
                }
            )
            for i, chunk in enumerate(chunks)
        ]

        if documents:
            self.vector_store.add_documents(documents)

    def search_memory(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Search through stored memories."""
        try:
            results = self.vector_store.similarity_search_with_score(query, k=k)
            return [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "similarity_score": score
                }
                for doc, score in results
            ]
        except Exception as e:
            print(f"Error searching memory: {e}")
            return []

    def get_conversation_history(self) -> List[BaseMessage]:
        """Return recent conversation history."""
        return self.conversation_buffer.get_messages()

    def get_memory_stats(self) -> Dict[str, Any]:
        """Return memory statistics."""
        try:
            collection = self.vector_store._collection
            doc_count = collection.count()
        except Exception:
            doc_count = 0

        return {
            "session_id": self.session_id,
            "conversation_messages": len(self.conversation_buffer.messages),
            "vector_store_documents": doc_count,
            "has_summary": bool(self.conversation_buffer.summary)
        }

    def clear_memory(self):
        """Clear all memory for this session."""
        self.conversation_buffer.clear()
        try:
            self.vector_store.delete_collection()
            self.vector_store = Chroma(
                collection_name=f"memory_{self.session_id}",
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory
            )
        except Exception as e:
            print(f"Error clearing memory: {e}")


# ==============================
# Memory Context Builder
# ==============================
class MemoryContextBuilder:
    """Builds a contextual memory string for conversation."""

    def __init__(self, memory: ConversationalMemory):
        self.memory = memory

    def build_context(self, current_input: str, max_context_tokens: int = 2000) -> str:
        """Build context string from relevant memory and recent messages."""
        context_parts = []

        # Add relevant memories
        memory_results = self.memory.search_memory(current_input, k=3)
        if memory_results:
            context_parts.append("Relevant past conversations:")
            for result in memory_results[:2]:
                context_parts.append(f"- {result['content'][:200]}...")

        # Add recent conversation
        recent_messages = self.memory.get_conversation_history()
        if recent_messages:
            context_parts.append("\nRecent conversation:")
            for msg in recent_messages[-4:]:
                role = "Human" if isinstance(msg, HumanMessage) else "AI"
                context_parts.append(f"{role}: {msg.content}")

        context = "\n".join(context_parts)

        # Trim if too long
        if len(context) > max_context_tokens * 4:
            context = context[:max_context_tokens * 4] + "..."

        return context
