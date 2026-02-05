"""
Example usage of the Interactive Fiction Engine - GROQ VERSION

This script includes the 'Quit' logic and basic error handling.
"""

import os
import time
from dotenv import load_dotenv
from interactive_fiction_engine import InteractiveFictionEngine

load_dotenv()

def play_interactive_story():
    """Run an interactive fiction session with Groq."""
    
    print("=" * 60)
    print("LANGGRAPH INTERACTIVE FICTION ENGINE")
    print("Powered by Groq (FREE API)")
    print("=" * 60)
    print()
    
    # Initialize the engine
    print("Initializing with Groq's Llama 3.1 8B Instant model...")
    engine = InteractiveFictionEngine(
        model_name="llama-3.1-8b-instant",
        temperature=0.8
    )
    
    # Get story premise
    print("\nEnter your story prompt (or press Enter for example):")
    story_prompt = input("> ").strip()
    
    if not story_prompt:
        story_prompt = "Create a sci-fi mystery about a detective on Mars investigating a series of impossible thefts from sealed habitats"
        print(f"\nUsing example: {story_prompt}")
    
    print("\nEnter genre (or press Enter for 'sci-fi mystery'):")
    genre = input("> ").strip()
    if not genre:
        genre = "sci-fi mystery"
        
    print("\n" + "=" * 60)
    print("STARTING YOUR STORY... (Type '0' at any time to quit)")
    print("=" * 60)
    
    # Start the story
    try:
        result = engine.start_story(story_prompt, genre=genre)
        current_state = result["state"]
    except Exception as e:
        print(f"Error starting story: {e}")
        return

    # Main game loop
    while not result["complete"]:
        # Display current scene
        print(f"\n--- SCENE {result['scene_number']} ---")
        print(result["scene"])
        print()
        
        # Display choices
        print("What do you do?")
        for i, choice in enumerate(result["choices"], 1):
            print(f"  {i}. {choice}")
        
        # Get user input
        while True:
            try:
                choice_input = input("\nEnter your choice (number): ").strip()
                
                # Check for QUIT command
                if choice_input == '0' or choice_input.lower() == 'quit':
                    print("\n" + "=" * 60)
                    print("STORY PAUSED: Thank you for playing!")
                    print("=" * 60)
                    return 
                
                choice_num = int(choice_input)
                
                if 1 <= choice_num <= len(result["choices"]):
                    break
                else:
                    print(f"Please enter a number between 1 and {len(result['choices'])}")
            except ValueError:
                print("Please enter a valid number (or '0' to quit)")
            except KeyboardInterrupt:
                print("\n\nStory interrupted. Exiting...")
                return
        
        print("\n" + "-" * 60)
        
        # Make the choice and continue
        try:
            result = engine.make_choice(current_state, choice_num - 1)
            current_state = result["state"]
        except Exception as e:
            print(f"\nCRITICAL ERROR: {str(e)}")
            print("Trying to wait 60 seconds (Rate Limit)...")
            time.sleep(60)
            try:
                result = engine.make_choice(current_state, choice_num - 1)
                current_state = result["state"]
            except:
                print("Retry failed. Exiting.")
                break

    # End of story
    if result["complete"]:
        print("\n" + "=" * 60)
        print("THE END")
        print("=" * 60)
        
        print("\nWould you like a summary of your story? (y/n)")
        if input("> ").lower().startswith('y'):
            print("\nGenerating summary...")
            try:
                summary = engine.get_story_summary(current_state)
                print("\n" + "=" * 60)
                print("YOUR STORY SUMMARY")
                print("=" * 60)
                print(summary)
            except:
                print("Could not generate summary.")

if __name__ == "__main__":
    if not os.getenv("GROQ_API_KEY"):
        print("ERROR: GROQ_API_KEY not found in .env file.")
    else:
        play_interactive_story()