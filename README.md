# Conversational Memory System

A sophisticated conversational AI system built with LangChain and Ollama that maintains persistent memory across conversations. The system combines short-term conversation memory with long-term semantic memory using vector storage for contextually aware responses.

## Features

- **Persistent Memory**: Maintains conversation history across sessions
- **Semantic Search**: Vector-based memory retrieval for relevant context
- **Multiple Session Support**: Handle multiple independent conversations
- **Async Support**: Asynchronous conversation processing
- **Memory Management**: Configurable memory limits and cleanup
- **Export/Import**: Conversation data export for backup and analysis
- **CLI Interface**: Command-line tools for interaction
- **Interactive Demo**: Comprehensive demonstration scripts

## Architecture

### Core Components

1. **ConversationalAgent**: Main interface for AI conversations with memory
2. **ConversationalMemory**: Memory management system with dual storage:
   - Short-term: LangChain's ConversationSummaryBufferMemory
   - Long-term: ChromaDB vector store for semantic search
3. **ConversationManager**: Multi-session management
4. **MemoryContextBuilder**: Context construction from memories

### Memory System

- **Short-term Memory**: Recent conversation history with automatic summarization
- **Long-term Memory**: Vector embeddings of all interactions for semantic retrieval
- **Context Integration**: Intelligent context building from relevant memories

## Installation

### Prerequisites

1. **Python 3.8+**
2. **Ollama**: Install and set up Ollama with your preferred model
   ```bash
   # Install Ollama (visit https://ollama.ai for platform-specific instructions)
   
   # Pull a model (e.g., llama3.2)
   ollama pull llama3.2:latest
   ```

### Setup

1. **Clone and Navigate**:
   ```bash
   cd /path/to/your/project
   ```

2. **Create Virtual Environment** (if not already done):
   ```bash
   python -m venv myenv
   source myenv/bin/activate  # On Windows: myenv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install langchain langchain-ollama langchain-community langchain-chroma chromadb python-dotenv
   ```

4. **Configure Environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

## Configuration

Edit the `.env` file to customize your setup:

```env
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:latest

# Memory Configuration
MEMORY_STORE_PATH=./memory_store
MAX_MEMORY_TOKENS=4000
MEMORY_SEARCH_K=5

# Conversation Configuration
MAX_CONVERSATION_HISTORY=20
TEMPERATURE=0.7
```

## Usage

### Basic Python Usage

```python
from conversational_agent import ConversationalAgent

# Create an agent
agent = ConversationalAgent()

# Have a conversation
response = agent.chat("Hello! I'm working on a Python project.")
print(response)

# Continue the conversation
response = agent.chat("What did I tell you about my project?")
print(response)  # The AI will remember the previous context
```

### Advanced Usage

```python
from conversational_agent import ConversationalAgent, ConversationManager

# Create with specific session ID
agent = ConversationalAgent(session_id="my_session")

# Search memory
results = agent.search_memory("Python project", k=3)
for result in results:
    print(result['content'])

# Get session statistics
stats = agent.get_session_info()
print(stats)

# Export conversation
export_data = agent.export_conversation()
print(export_data)

# Multiple sessions
manager = ConversationManager()
session1 = manager.create_session("user1")
session2 = manager.create_session("user2")
```

### Command Line Interface

The CLI provides easy access to all features:

```bash
# Single chat interaction
python cli.py chat --session my_session "Hello, how are you?"

# Interactive mode
python cli.py interactive --session my_session

# Search memory
python cli.py search --session my_session "Python programming"

# Get statistics
python cli.py stats --session my_session

# Export conversation
python cli.py export --session my_session --output conversation.json

# Clear memory
python cli.py clear --session my_session
```

### Demo Modes

Run the comprehensive demo script:

```bash
# Interactive demo
python demo.py

# Or run specific demos
python demo.py basic        # Basic conversation
python demo.py search       # Memory search
python demo.py persistence  # Session persistence
python demo.py manager      # Multi-session
python demo.py async        # Async capabilities
python demo.py all          # All demos
```

## API Reference

### ConversationalAgent

Main class for AI conversations with memory.

#### Methods

- `chat(user_input: str) -> str`: Process user input and return AI response
- `chat_async(user_input: str) -> str`: Async version of chat
- `search_memory(query: str, k: int = 5) -> List[Dict]`: Search conversation memory
- `get_session_info() -> Dict`: Get session and memory information
- `get_conversation_summary() -> str`: Get conversation summary
- `clear_memory(memory_type: str = "short-term") -> str`: Clear memory
- `export_conversation() -> Dict`: Export conversation data

### ConversationalMemory

Memory management system.

#### Methods

- `add_message(human_message: str, ai_message: str)`: Add interaction to memory
- `get_relevant_memories(query: str, k: int) -> List[Document]`: Retrieve relevant memories
- `get_conversation_history() -> List[BaseMessage]`: Get conversation history
- `get_memory_summary() -> str`: Get conversation summary
- `clear_short_term_memory()`: Clear short-term memory
- `clear_all_memory()`: Clear all memory

### ConversationManager

Multi-session management.

#### Methods

- `create_session(session_id: str = None) -> ConversationalAgent`: Create new session
- `get_session(session_id: str) -> ConversationalAgent`: Get existing session
- `list_sessions() -> List[str]`: List active sessions
- `remove_session(session_id: str) -> bool`: Remove session

## Examples

### Example 1: Personal Assistant

```python
from conversational_agent import ConversationalAgent

# Create a personal assistant
assistant = ConversationalAgent(session_id="personal_assistant")

# Build up context over time
assistant.chat("I'm planning a trip to Japan next month.")
assistant.chat("I love sushi and want to try authentic ramen.")
assistant.chat("My budget is around $3000 for the whole trip.")

# Later, the assistant remembers your preferences
response = assistant.chat("Can you suggest some restaurants in Tokyo?")
# The AI will consider your previous mentions of sushi, ramen, and budget
```

### Example 2: Code Review Assistant

```python
from conversational_agent import ConversationalAgent

# Create a code review assistant
reviewer = ConversationalAgent(session_id="code_review")

# Discuss different projects
reviewer.chat("I'm working on a Flask web application with user authentication.")
reviewer.chat("I'm using SQLAlchemy for the database and JWT for tokens.")
reviewer.chat("Here's my user model: [code snippet]")

# Later, ask for specific help
response = reviewer.chat("I'm getting authentication errors. What should I check?")
# The AI will remember your Flask setup, SQLAlchemy usage, and JWT implementation
```

### Example 3: Learning Companion

```python
import asyncio
from conversational_agent import ConversationalAgent

async def learning_session():
    tutor = ConversationalAgent(session_id="learning_companion")
    
    # Async learning interactions
    topics = [
        "Explain machine learning basics",
        "What are neural networks?",
        "How does backpropagation work?"
    ]
    
    for topic in topics:
        response = await tutor.chat_async(topic)
        print(f"Question: {topic}")
        print(f"Answer: {response[:100]}...")
        print()

# Run the learning session
asyncio.run(learning_session())
```

## Troubleshooting

### Common Issues

1. **Ollama Connection Error**:
   - Ensure Ollama is running: `ollama serve`
   - Check the base URL in your `.env` file
   - Verify the model is pulled: `ollama pull llama3.2:latest`

2. **Memory Store Errors**:
   - Check write permissions for the memory store directory
   - Ensure sufficient disk space
   - Try clearing the memory store: `rm -rf ./memory_store`

3. **Import Errors**:
   - Verify all dependencies are installed
   - Check Python version compatibility
   - Activate your virtual environment

4. **Performance Issues**:
   - Reduce `MAX_MEMORY_TOKENS` in configuration
   - Lower `MEMORY_SEARCH_K` value
   - Use a smaller/faster Ollama model

### Debug Mode

Enable debug logging by setting environment variable:

```bash
export LANGCHAIN_VERBOSE=true
python your_script.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Changelog

### Version 1.0.0
- Initial release
- Basic conversational memory system
- CLI interface
- Demo scripts
- Documentation

## Roadmap

- [ ] Web interface
- [ ] Multiple embedding models support
- [ ] Conversation export formats (PDF, HTML)
- [ ] Memory compression techniques
- [ ] Integration with more LLM providers
- [ ] Advanced memory search features
- [ ] Conversation analytics and insights