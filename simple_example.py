"""
Simple example of using the Conversational Memory System.
"""

from conversational_agent import ConversationalAgent


def main():
    """Simple example demonstrating the conversational memory system."""
    
    print("🧠 Simple Conversational Memory Example")
    print("="*50)
    
    # Create a conversational agent
    print("Creating conversational agent...")
    agent = ConversationalAgent(session_id="example_session")
    
    # Have a conversation with memory
    conversations = [
        "Hi! My name is Sarah and I'm a data scientist.",
        "I'm currently working on a project involving natural language processing.",
        "I'm using Python and I particularly like working with pandas and scikit-learn.",
        "What programming language did I mention I'm using?",
        "What's my profession?",
        "Can you help me with my NLP project based on what I told you?"
    ]
    
    print("\n🤖 Starting conversation with memory...")
    print("-" * 50)
    
    for i, user_input in enumerate(conversations, 1):
        print(f"\n👤 User ({i}): {user_input}")
        
        # Get AI response (this automatically stores the interaction in memory)
        response = agent.chat(user_input)
        
        print(f"🤖 AI: {response}")
    
    # Show memory statistics
    print("\n" + "="*50)
    print("📊 Memory Statistics:")
    stats = agent.get_session_info()
    memory_stats = stats["memory_stats"]
    
    print(f"Session ID: {stats['session_id']}")
    print(f"Conversation messages: {memory_stats['conversation_messages']}")
    print(f"Vector store documents: {memory_stats['vector_store_documents']}")
    print(f"Has summary: {memory_stats['has_summary']}")
    
    # Demonstrate memory search
    print("\n🔍 Memory Search Example:")
    search_results = agent.search_memory("Python programming", k=2)
    
    for i, result in enumerate(search_results, 1):
        timestamp = result['metadata'].get('timestamp', 'N/A')
        print(f"  Result {i} [{timestamp}]: {result['content'][:100]}...")
    
    print("\n✅ Example completed!")
    print("The agent remembered your name, profession, and interests!")


if __name__ == "__main__":
    main()