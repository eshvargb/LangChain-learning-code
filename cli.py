#!/usr/bin/env python3
"""
Simple CLI interface for the Conversational Memory System.
"""

import argparse
import sys
import json
from typing import Optional

from conversational_agent import ConversationalAgent, ConversationManager


def create_parser():
    """Create command line argument parser."""
    parser = argparse.ArgumentParser(
        description="Conversational Memory System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s chat --session my_session "Hello, how are you?"
  %(prog)s interactive --session my_session
  %(prog)s search --session my_session "cooking recipes"
  %(prog)s stats --session my_session
  %(prog)s export --session my_session --output conversation.json
        """
    )
    
    parser.add_argument(
        'command',
        choices=['chat', 'interactive', 'search', 'stats', 'export', 'clear'],
        help='Command to execute'
    )
    
    parser.add_argument(
        '--session', '-s',
        type=str,
        help='Session ID for the conversation'
    )
    
    parser.add_argument(
        '--model', '-m',
        type=str,
        help='Ollama model to use (overrides config)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output file for export command'
    )
    
    parser.add_argument(
        '--k',
        type=int,
        default=5,
        help='Number of results for search command'
    )
    
    parser.add_argument(
        'text',
        nargs='*',
        help='Text input for chat or search commands'
    )
    
    return parser


def handle_chat(agent: ConversationalAgent, text: str) -> None:
    """Handle single chat interaction."""
    if not text:
        print("Error: No text provided for chat command")
        sys.exit(1)
    
    response = agent.chat(text)
    print(f"AI: {response}")


def handle_interactive(agent: ConversationalAgent) -> None:
    """Handle interactive chat mode."""
    print(f"🤖 Interactive mode started (Session: {agent.memory.session_id})")
    print("Type 'quit', 'exit', or press Ctrl+C to end the conversation")
    print("Special commands: !stats, !search <query>, !summary, !clear")
    print()
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if user_input.lower() in ['quit', 'exit']:
                break
            
            if user_input.startswith('!'):
                # Handle special commands
                if user_input == '!stats':
                    stats = agent.get_session_info()
                    print(json.dumps(stats["memory_stats"], indent=2))
                elif user_input.startswith('!search '):
                    query = user_input[8:]
                    results = agent.search_memory(query, k=3)
                    print(f"Search results for '{query}':")
                    for i, result in enumerate(results, 1):
                        print(f"  {i}. {result['content'][:100]}...")
                elif user_input == '!summary':
                    summary = agent.get_conversation_summary()
                    print(f"Summary: {summary}")
                elif user_input == '!clear':
                    result = agent.clear_memory("short-term")
                    print(result)
                else:
                    print("Unknown command. Available: !stats, !search <query>, !summary, !clear")
                continue
            
            if user_input:
                response = agent.chat(user_input)
                print(f"AI: {response}")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\nGoodbye!")


def handle_search(agent: ConversationalAgent, query: str, k: int) -> None:
    """Handle memory search."""
    if not query:
        print("Error: No query provided for search command")
        sys.exit(1)
    
    results = agent.search_memory(query, k=k)
    
    if not results:
        print(f"No results found for query: '{query}'")
        return
    
    print(f"Search results for '{query}' (top {len(results)}):")
    print("-" * 50)
    
    for i, result in enumerate(results, 1):
        timestamp = result['metadata'].get('timestamp', 'Unknown')
        print(f"{i}. [{timestamp}]")
        print(f"   {result['content']}")
        print()


def handle_stats(agent: ConversationalAgent) -> None:
    """Handle stats display."""
    stats = agent.get_session_info()
    
    print("Session Information:")
    print(f"  Session ID: {stats['session_id']}")
    print(f"  Model: {stats['model']}")
    print()
    
    print("Memory Statistics:")
    memory_stats = stats['memory_stats']
    print(f"  Conversation messages: {memory_stats['conversation_messages']}")
    print(f"  Vector store documents: {memory_stats['vector_store_documents']}")
    print(f"  Memory summary length: {memory_stats['memory_summary_length']}")
    print(f"  Has summary: {memory_stats['has_summary']}")
    print()
    
    print("Configuration:")
    config = stats['config']
    for key, value in config.items():
        print(f"  {key}: {value}")


def handle_export(agent: ConversationalAgent, output_file: Optional[str]) -> None:
    """Handle conversation export."""
    export_data = agent.export_conversation()
    
    if output_file:
        try:
            with open(output_file, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
            print(f"Conversation exported to: {output_file}")
        except Exception as e:
            print(f"Error writing to file: {e}")
            sys.exit(1)
    else:
        print(json.dumps(export_data, indent=2, default=str))


def handle_clear(agent: ConversationalAgent) -> None:
    """Handle memory clearing."""
    result = agent.clear_memory("short-term")
    print(result)


def main():
    """Main CLI function."""
    parser = create_parser()
    args = parser.parse_args()
    
    try:
        # Create agent
        agent = ConversationalAgent(
            session_id=args.session,
            model=args.model
        )
        
        # Join text arguments
        text = ' '.join(args.text) if args.text else ''
        
        # Handle commands
        if args.command == 'chat':
            handle_chat(agent, text)
        elif args.command == 'interactive':
            handle_interactive(agent)
        elif args.command == 'search':
            handle_search(agent, text, args.k)
        elif args.command == 'stats':
            handle_stats(agent)
        elif args.command == 'export':
            handle_export(agent, args.output)
        elif args.command == 'clear':
            handle_clear(agent)
        
    except KeyboardInterrupt:
        print("\nOperation cancelled")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()