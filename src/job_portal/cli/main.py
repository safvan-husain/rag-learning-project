"""
Main entry point for the Job Portal CLI.
"""

import uuid
import typer
from typing import Optional
from .ui import (
    print_welcome,
    print_user_type_selection,
    get_user_type_choice,
    print_user_message,
    print_assistant_message,
    print_system_message,
    print_error,
    print_divider,
    get_input,
    console
)
from .session import SessionState, SessionManager
from .commands import CommandHandler


app = typer.Typer(
    name="job-portal",
    help="Interactive AI assistant for job portal",
    add_completion=False
)


def run_conversation_loop(session: SessionState, session_manager: SessionManager):
    """Run the main conversation loop."""
    command_handler = CommandHandler(session)
    
    # Show user type if already set
    if session.user_type:
        user_type_display = "Job Seeker" if session.user_type == "job_seeker" else "Company"
        print_system_message(f"Continuing as: {user_type_display}")
        print_divider()
    
    while True:
        try:
            # Get user input
            user_input = get_input()
            
            # Skip empty input
            if not user_input.strip():
                continue
            
            # Handle commands
            result = command_handler.handle_command(user_input)
            
            if result == "exit":
                # Save session before exit
                session_manager.save_session(session)
                break
            elif result is None:
                # Command was handled, continue loop
                continue
            
            # Add user message to history
            session.add_message("user", user_input)
            print_user_message(user_input)
            
            # For now, just echo back (will be replaced with agent in Phase 2)
            response = f"[Echo mode] You said: {user_input}"
            session.add_message("assistant", response)
            print_assistant_message(response)
            
            # Save session after each interaction
            session_manager.save_session(session)
            
            print_divider()
            
        except KeyboardInterrupt:
            console.print("\n")
            print_system_message("Use 'exit' to quit properly.")
            continue
        except EOFError:
            console.print("\n")
            break
        except Exception as e:
            print_error(f"An error occurred: {str(e)}")
            continue


@app.command()
def start(
    session_id: Optional[str] = typer.Option(
        None,
        "--session",
        "-s",
        help="Resume a previous session by ID"
    ),
    new: bool = typer.Option(
        False,
        "--new",
        "-n",
        help="Force start a new session"
    )
):
    """
    Start the Job Portal AI Assistant CLI.
    """
    session_manager = SessionManager()
    
    # Display welcome screen
    print_welcome()
    
    # Handle session
    if new or not session_id:
        # Create new session
        session_id = str(uuid.uuid4())
        session = SessionState(session_id=session_id)
        print_system_message(f"Session ID: {session_id}")
        
        # Get user type
        print_user_type_selection()
        user_type = get_user_type_choice()
        session.set_user_type(user_type)
        
        print_divider()
        print_system_message("Great! How can I help you today?")
        print_system_message("(Type 'help' for available commands)")
        print_divider()
    else:
        # Try to resume session
        session = session_manager.load_session(session_id)
        if session:
            print_system_message(f"Resuming session: {session_id}")
        else:
            print_error(f"Session '{session_id}' not found. Starting new session.")
            session_id = str(uuid.uuid4())
            session = SessionState(session_id=session_id)
            print_system_message(f"New session ID: {session_id}")
            
            # Get user type
            print_user_type_selection()
            user_type = get_user_type_choice()
            session.set_user_type(user_type)
        
        print_divider()
    
    # Save initial session
    session_manager.save_session(session)
    
    # Run conversation loop
    run_conversation_loop(session, session_manager)


@app.command()
def list_sessions():
    """List all available sessions."""
    session_manager = SessionManager()
    sessions = session_manager.list_sessions()
    
    if not sessions:
        print_system_message("No saved sessions found.")
        return
    
    console.print("\n[bold cyan]Available Sessions:[/bold cyan]")
    for session_id in sessions:
        session = session_manager.load_session(session_id)
        if session:
            user_type = session.user_type or "Not set"
            msg_count = len(session.conversation_history)
            console.print(f"  • {session_id}")
            console.print(f"    Type: {user_type} | Messages: {msg_count}")
            console.print(f"    Created: {session.created_at}")
    console.print()


@app.command()
def delete_session(session_id: str):
    """Delete a session by ID."""
    session_manager = SessionManager()
    
    if session_id not in session_manager.list_sessions():
        print_error(f"Session '{session_id}' not found.")
        return
    
    session_manager.delete_session(session_id)
    print_system_message(f"Session '{session_id}' deleted.")


def main():
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()
