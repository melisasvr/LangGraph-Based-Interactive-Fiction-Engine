# LangGraph Interactive Fiction Engine
A powerful, stateful interactive fiction (choose-your-own-adventure) engine built with LangGraph and Llama 3.1 (via Groq). This system generates dynamic, branching narratives that adapt to user choices while maintaining deep story consistency and coherence.

## 🌟 Features:
- Core Capabilities
- Dynamic Story Generation: Creates engaging narratives from high-level prompts
- Stateful Management: Tracks story progression, choices, characters, and inventory
- Branching Narratives: Generates 3-4 meaningful choices per scene that logically branch the plot.
- Memory System: Uses a "Key Facts" tracking system to ensure the AI remembers past events.

- 🖥️ Visual Dashboard 
- MCPF Neural Link UI: A high-tech, cyber-themed web interface for a cinematic experience.
- Real-Time API: A Flask-based backend that handles asynchronous communication between the UI and the engine.
- Responsive Design: Optimized for a "detective terminal" feel with neon aesthetics.
- One-Click Interactions: Play the entire game via mouse clicks rather than terminal inputs.

## Advanced Features
- Quit & Resume Logic: Graceful exit handling in both terminal and web versions.
- Story Persistence: Infrastructure ready for saving/loading story states.
- Multiple Genres: Seamlessly switch between sci-fi, fantasy, noir, and horror.

## 🏗️ Architecture
- The engine uses a directed acyclic graph (via LangGraph) to manage the narrative lifecycle.
```
graph TD
    A[Start] --> B{New Story?}
    B -- Yes --> C[Initialize Story]
    B -- No --> D[Process User Choice]
    C --> E[Generate Choices]
    D --> F[Check for Ending]
    F -- Continue --> G[Generate Next Scene]
    G --> E
    E --> H[Wait for User Input]
    F -- Finish --> I[End Story]
```
## State Structure
- The StoryState tracks:
- Metadata: Initial prompt, genre, and scene counter.
- Narrative: Current scene text and active choices.
- History: Full log of scenes and choices for context window management.
- World State: Inventory items, characters encountered, and discovered facts.

## 🚀 Installation
1. Clone the Repository:
- `git clone https://github.com/your-username/LangGraph-Interactive-Fiction.git`
- `cd LangGraph-Interactive-Fiction`

2. Install Dependencies:
- `pip install -r requirements.txt`

3. Setup Environment Variables: Create a .env file in the root directory and add your Groq API Key:
- `GROQ_API_KEY=your_groq_api_key_here`

## 🎮 How to Play
- Option 1: The Visual Dashboard (Recommended)
- Launch the Flask server to play in your browser:
- `python flask_api.py`
- Open your browser to: http://localhost:5000
- Option 2: Command Line Interface
- Run the classic terminal-based version:
- `python example_usage.py`

## Advanced Usage
- ### Using Story Templates
```
from advanced_features import create_story_from_template
# Get a predefined story
prompt, genre = create_story_from_template("mars_detective")
# Start the story
result = engine.start_story(prompt, genre)
```
### Available templates:
- mars_detective - Sci-fi noir on Mars
- fantasy_apprentice - Wizard's apprentice discovers dark secrets
- cyberpunk_hacker - Corporate espionage thriller
- horror_mansion - Gothic horror mystery
- space_explorer - First contact adventure
- time_traveler - Temporal paradox mystery
- post_apocalyptic - Survival story
- superhero_origin - Superpowers origin story

- ### Saving and Loading Stories
```
from advanced_features import StoryManager
manager = StoryManager()
# Save a story in progress
save_path = manager.save_story(current_state, "my_adventure")
print(f"Story saved to: {save_path}")
# Load a saved story
loaded_state = manager.load_story(save_path)
# List all saved stories
saved_stories = manager.list_saved_stories()
for story in saved_stories:
    print(f"{story['filename']}: Scene {story['scene']}")
```
- ### Exporting Stories
```
# Export to Markdown
md_path = manager.export_to_markdown(current_state)
print(f"Story exported to: {md_path}")
# Get story graph structure
graph_data = manager.export_story_graph(current_state)
``` 
- ### Story Analysis
```
from advanced_features import StoryAnalyzer
analyzer = StoryAnalyzer()
# Get statistics
stats = analyzer.get_statistics(current_state)
print(f"Total scenes: {stats['total_scenes']}")
print(f"Total words: {stats['total_words']}")
print(f"Characters met: {stats['characters_met']}")
# Get choice summary
choices = analyzer.generate_choice_summary(current_state)
for choice in choices:
    print(choice)
```
- ### Customization
- Adjusting Creativity
```
# More creative/varied stories
engine = InteractiveFictionEngine(temperature=0.9)
# More consistent/focused stories
engine = InteractiveFictionEngine(temperature=0.5)
```
  ## 📁 Project Structure:

```
  interactive-fiction-engine/
├── interactive_fiction_engine.py  # Core LangGraph logic & prompt engineering
├── flask_api.py                   # Flask REST API for the dashboard
├── example_usage.py               # Terminal-based gameplay script
├── advanced_features.py           # Story management and utilities
├── index.html                     # The MCPF Neural Link dashboard
├── .env                           # Classified API Keys (Local only)
├── .env.example                   # Public template for environment variables
├── .gitignore                     # Prevents sensitive data leaks
├── requirements.txt               # Required Python packages
└── README.md                      # You are here
  
```

## Contributing
- To extend the engine:
- Add new story templates in advanced_features.py
- Customize generation prompts in interactive_fiction_engine.py
- Add new state fields to StoryState for tracking additional elements
- Create new export formats in StoryManager

## ⚖️ License
- This project is provided as-is for educational and personal use.

## 🙏 Acknowledgments
- LangGraph: For the stateful orchestration logic.
- Groq: For providing the lightning-fast inference engine.
- Llama 3.1: For the creative narrative generation.

- Happy storytelling! 📚✨
