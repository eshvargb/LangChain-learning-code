#!/usr/bin/env python3
"""
Demo script for the Conversational Memory System.

This script demonstrates how to use the conversational AI agent with memory capabilities.
It provides both interactive and scripted examples.
"""

import sys
import json
import asyncio
from typing import List, Dict

from conversational_agent import ConversationalAgent
from config import Config


def print_separator(title: str = None):
    """Print a visual separator with optional title."""
    print("\n" + "="*60)
    if title:
        print(f"  {title}")
        print("="*60)
    print()


def demo_basic_conversation():
    """Demonstrate basic conversation with memory."""
    print_separator("Basic Conversation Demo")
    
    # Create a new agent
    agent = ConversationalAgent()
    
    # Sample conversation
    conversations = [
        "Hello! My name is Alex and I'm a software developer.",
        "I'm working on a Python project using machine learning.",
        "Can you help me understand neural networks?",
        "What did I tell you about my profession earlier?",
        "What programming language did I mention I was using?"
    ]
    
    for i, user_input in enumerate(conversations, 1):
        print(f"👤 User: {user_input}")
        response = agent.chat(user_input)
        print(f"🤖 AI: {response}")
        print()
    
    # Show memory statistics
    stats = agent.get_session_info()
    print("📊 Memory Statistics:")
    print(json.dumps(stats["memory_stats"], indent=2))


def demo_memory_search():
    """Demonstrate memory search functionality."""
    print_separator("Memory Search Demo")
    
    agent = ConversationalAgent()
    
    # Build up some conversation history
    setup_conversations = [
        ("I love reading science fiction books, especially Isaac Asimov.", "Great choice! Asimov's Foundation series is a classic."),
        ("I'm also into cooking Italian food.", "Italian cuisine is wonderful! Do you have a favorite dish to cook?"),
        ("Yes, I make a mean carbonara pasta.", "Carbonara is delicious! The key is getting the egg mixture just right."),
        ("I work as a data scientist at a tech company.", "That's an exciting field! What kind of data do you work with?"),
        ("Mostly customer behavior analytics and recommendation systems.", "Those are fascinating applications of data science!")
    ]
    
    # Add conversations to memory
    for human_msg, ai_msg in setup_conversations:
        agent.memory.add_message(human_msg, ai_msg)
    
    # Demonstrate memory search
    search_queries = [
        "cooking",
        "books",
        "work",
        "data science",
        "Italian"
    ]
    
    print("🔍 Searching memory with different queries:")
    for query in search_queries:
        print(f"\nQuery: '{query}'")
        results = agent.search_memory(query, k=2)
        
        for i, result in enumerate(results, 1):
            print(f"  Result {i}:")
            print(f"    Content: {result['content'][:100]}...")
            print(f"    Timestamp: {result['metadata'].get('timestamp', 'N/A')}")


def demo_conversation_persistence():
    """Demonstrate conversation persistence across sessions."""
    print_separator("Conversation Persistence Demo")
    
    session_id = "demo_session_123"
    
    print("🚀 Creating first session...")
    agent1 = ConversationalAgent(session_id=session_id)
    
    # First conversation
    response1 = agent1.chat("My favorite color is blue and I have a pet cat named Whiskers.")
    print(f"👤 User: My favorite color is blue and I have a pet cat named Whiskers.")
    print(f"🤖 AI: {response1}")
    
    response2 = agent1.chat("I work as a teacher at a local elementary school.")
    print(f"👤 User: I work as a teacher at a local elementary school.")
    print(f"🤖 AI: {response2}")
    
    print("\n💾 Ending first session...")
    
    # Create new session with same ID (simulating restart)
    print("🔄 Creating new session with same ID...")
    agent2 = ConversationalAgent(session_id=session_id)
    
    # Test if it remembers
    response3 = agent2.chat("What do you remember about my pet?")
    print(f"👤 User: What do you remember about my pet?")
    print(f"🤖 AI: {response3}")
    
    response4 = agent2.chat("What's my profession?")
    print(f"👤 User: What's my profession?")
    print(f"🤖 AI: {response4}")


def demo_conversation_manager():
    """Demonstrate the conversation manager for multiple sessions."""
    print_separator("Conversation Manager Demo")
    
    manager = ConversationManager()
    
    # Create multiple sessions
    print("🔧 Creating multiple conversation sessions...")
    
    session1 = manager.create_session("user_alice")
    session2 = manager.create_session("user_bob")
    
    # Different conversations for different users
    print("\n👤 Alice's conversation:")
    alice_response = session1.chat("I'm Alice, and I love gardening and growing tomatoes.")
    print(f"🤖 AI to Alice: {alice_response}")
    
    print("\n👤 Bob's conversation:")
    bob_response = session2.chat("Hi, I'm Bob. I'm really into rock climbing and mountaineering.")
    print(f"🤖 AI to Bob: {bob_response}")
    
    # More interactions
    alice_response2 = session1.chat("What vegetables grow well with tomatoes?")
    print(f"👤 Alice: What vegetables grow well with tomatoes?")
    print(f"🤖 AI to Alice: {alice_response2}")
    
    bob_response2 = session2.chat("What's the best equipment for a beginner climber?")
    print(f"👤 Bob: What's the best equipment for a beginner climber?")
    print(f"🤖 AI to Bob: {bob_response2}")
    
    # Show session info
    print(f"\n📋 Active sessions: {manager.list_sessions()}")


async def demo_async_conversation():
    """Demonstrate asynchronous conversation capabilities."""
    print_separator("Async Conversation Demo")
    
    agent = ConversationalAgent()
    
    print("🔄 Running multiple async conversations...")
    
    # Multiple async conversations
    tasks = [
        agent.chat_async("Tell me about machine learning."),
        agent.chat_async("What's the weather like on Mars?"),
        agent.chat_async("How do you make a good cup of coffee?")
    ]
    
    questions = [
        "Tell me about machine learning.",
        "What's the weather like on Mars?",
        "How do you make a good cup of coffee?"
    ]
    
    responses = await asyncio.gather(*tasks)
    
    for question, response in zip(questions, responses):
        print(f"👤 User: {question}")
        print(f"🤖 AI: {response[:100]}...")
        print()


def interactive_mode():
    """Interactive conversation mode."""
    print_separator("Interactive Mode")
    
    agent = ConversationalAgent()
    print("🤖 Starting interactive conversation. Type 'quit' to exit.")
    print("🤖 Special commands:")
    print("   - 'stats': Show memory statistics")
    print("   - 'search <query>': Search memory")
    print("   - 'summary': Get conversation summary")
    print("   - 'clear': Clear short-term memory")
    print("   - 'export': Export conversation")
    print()
    
    while True:
        try:
            user_input = input("👤 You: ").strip()
            
            if user_input.lower() == 'quit':
                print("👋 Goodbye!")
                break
            
            elif user_input.lower() == 'stats':
                stats = agent.get_session_info()
                print("📊 Memory Statistics:")
                print(json.dumps(stats["memory_stats"], indent=2))
                continue
            
            elif user_input.lower().startswith('search '):
                query = user_input[7:]  # Remove 'search ' prefix
                results = agent.search_memory(query, k=3)
                print(f"🔍 Search results for '{query}':")
                for i, result in enumerate(results, 1):
                    timestamp = result['metadata'].get('timestamp', 'N/A')
                    print(f"  {i}. [{timestamp}] {result['content'][:100]}...")
                continue
            
            elif user_input.lower() == 'summary':
                summary = agent.get_conversation_summary()
                print(f"📋 Conversation Summary: {summary}")
                continue
            
            elif user_input.lower() == 'clear':
                result = agent.clear_memory("short-term")
                print(f"🗑️ {result}")
                continue
            
            elif user_input.lower() == 'export':
                export_data = agent.export_conversation()
                print("💾 Conversation exported:")
                print(json.dumps(export_data, indent=2, default=str))
                continue
            
            # Regular conversation
            response = agent.chat(user_input)
            print(f"🤖 AI: {response}")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def main():
    """Main demo function."""
    print("🧠 Conversational Memory System Demo")
    print("=====================================")
    
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
    else:
        print("\nAvailable demo modes:")
        print("1. basic - Basic conversation with memory")
        print("2. search - Memory search functionality")
        print("3. persistence - Conversation persistence")
        print("4. manager - Multiple session management")
        print("5. async - Asynchronous conversation")
        print("6. interactive - Interactive chat mode")
        print("7. all - Run all demos")
        
        mode = input("\nSelect demo mode (or press Enter for interactive): ").strip().lower()
        if not mode:
            mode = "interactive"
    
    try:
        if mode == "basic":
            demo_basic_conversation()
        elif mode == "search":
            demo_memory_search()
        elif mode == "persistence":
            demo_conversation_persistence()
        elif mode == "manager":
            demo_conversation_manager()
        elif mode == "async":
            asyncio.run(demo_async_conversation())
        elif mode == "interactive":
            interactive_mode()
        elif mode == "all":
            demo_basic_conversation()
            demo_memory_search()
            demo_conversation_persistence()
            demo_conversation_manager()
            asyncio.run(demo_async_conversation())
        else:
            print(f"❌ Unknown mode: {mode}")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n👋 Demo interrupted. Goodbye!")
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()