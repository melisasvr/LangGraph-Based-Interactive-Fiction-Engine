"""
Advanced utilities for the Interactive Fiction Engine

Includes story persistence, visualization, and export features.
"""

import json
import pickle
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from interactive_fiction_engine import StoryState


class StoryManager:
    """Manage story saving, loading, and export."""
    
    def __init__(self, save_directory: str = "./saved_stories"):
        """Initialize the story manager."""
        self.save_dir = Path(save_directory)
        self.save_dir.mkdir(exist_ok=True)
    
    def save_story(self, state: StoryState, story_name: str = None) -> str:
        """
        Save a story state to disk.
        
        Args:
            state: Current story state
            story_name: Optional name for the story
            
        Returns:
            Path to saved file
        """
        if story_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            story_name = f"story_{timestamp}"
        
        # Sanitize filename
        safe_name = "".join(c for c in story_name if c.isalnum() or c in "_ -")
        filepath = self.save_dir / f"{safe_name}.json"
        
        # Convert state to JSON-serializable format
        save_data = {
            "metadata": {
                "saved_at": datetime.now().isoformat(),
                "scene_number": state["scene_number"],
                "story_prompt": state["story_prompt"],
                "genre": state.get("genre", "adventure")
            },
            "state": {
                k: v for k, v in state.items() 
                if k not in ["story_complete"]  # Skip non-serializable items if any
            }
        }
        
        with open(filepath, 'w') as f:
            json.dump(save_data, f, indent=2)
        
        return str(filepath)
    
    def load_story(self, filepath: str) -> StoryState:
        """
        Load a story state from disk.
        
        Args:
            filepath: Path to saved story file
            
        Returns:
            Loaded story state
        """
        with open(filepath, 'r') as f:
            save_data = json.load(f)
        
        return save_data["state"]
    
    def list_saved_stories(self) -> List[Dict[str, str]]:
        """
        List all saved stories.
        
        Returns:
            List of story metadata
        """
        stories = []
        
        for filepath in self.save_dir.glob("*.json"):
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    stories.append({
                        "filename": filepath.name,
                        "path": str(filepath),
                        "prompt": data["metadata"]["story_prompt"],
                        "scene": data["metadata"]["scene_number"],
                        "saved_at": data["metadata"]["saved_at"]
                    })
            except Exception as e:
                print(f"Error reading {filepath}: {e}")
        
        return sorted(stories, key=lambda x: x["saved_at"], reverse=True)
    
    def export_to_markdown(self, state: StoryState, output_path: str = None) -> str:
        """
        Export the story to a readable Markdown format.
        
        Args:
            state: Story state to export
            output_path: Optional output path
            
        Returns:
            Path to exported file
        """
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = self.save_dir / f"story_export_{timestamp}.md"
        
        markdown_content = f"""# {state.get('genre', 'Adventure').title()} Story

**Premise:** {state['story_prompt']}

**Scenes Completed:** {state['scene_number']}

---

## Your Journey

"""
        
        # Add story progression
        for i, (scene, choice) in enumerate(zip(
            state.get('story_history', []),
            state.get('choices_made', []) + [None]
        ), 1):
            markdown_content += f"### Scene {i}\n\n"
            markdown_content += f"{scene}\n\n"
            
            if choice:
                markdown_content += f"**Your choice:** {choice}\n\n"
            
            markdown_content += "---\n\n"
        
        # Add story elements
        if state.get('characters_met'):
            markdown_content += "## Characters Met\n\n"
            for char in state['characters_met']:
                markdown_content += f"- {char}\n"
            markdown_content += "\n"
        
        if state.get('key_facts'):
            markdown_content += "## Key Story Elements\n\n"
            for fact in state['key_facts']:
                markdown_content += f"- {fact}\n"
            markdown_content += "\n"
        
        if state.get('inventory'):
            markdown_content += "## Inventory\n\n"
            for item in state['inventory']:
                markdown_content += f"- {item}\n"
            markdown_content += "\n"
        
        with open(output_path, 'w') as f:
            f.write(markdown_content)
        
        return str(output_path)
    
    def export_story_graph(self, state: StoryState) -> Dict:
        """
        Export story as a graph structure showing decision points.
        
        Returns:
            Graph data structure
        """
        nodes = []
        edges = []
        
        for i, scene in enumerate(state.get('story_history', [])):
            nodes.append({
                "id": f"scene_{i}",
                "label": f"Scene {i+1}",
                "description": scene[:100] + "..." if len(scene) > 100 else scene
            })
            
            if i > 0 and i-1 < len(state.get('choices_made', [])):
                edges.append({
                    "from": f"scene_{i-1}",
                    "to": f"scene_{i}",
                    "label": state['choices_made'][i-1][:50] + "..."
                })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "metadata": {
                "story_prompt": state['story_prompt'],
                "total_scenes": len(nodes)
            }
        }


class StoryAnalyzer:
    """Analyze story patterns and statistics."""
    
    @staticmethod
    def get_statistics(state: StoryState) -> Dict:
        """
        Get statistics about the story.
        
        Returns:
            Dictionary of statistics
        """
        total_words = sum(len(scene.split()) for scene in state.get('story_history', []))
        avg_scene_length = total_words / max(len(state.get('story_history', [])), 1)
        
        return {
            "total_scenes": state['scene_number'],
            "total_words": total_words,
            "average_scene_length": round(avg_scene_length, 1),
            "choices_made": len(state.get('choices_made', [])),
            "characters_met": len(state.get('characters_met', [])),
            "items_collected": len(state.get('inventory', [])),
            "key_events": len(state.get('key_facts', []))
        }
    
    @staticmethod
    def generate_choice_summary(state: StoryState) -> List[str]:
        """
        Generate a summary of choices made.
        
        Returns:
            List of choice summaries
        """
        summaries = []
        
        for i, choice in enumerate(state.get('choices_made', []), 1):
            summaries.append(f"Decision {i}: {choice}")
        
        return summaries


def create_story_from_template(template_name: str) -> tuple:
    """
    Create a story from a predefined template.
    
    Args:
        template_name: Name of the template to use
        
    Returns:
        Tuple of (story_prompt, genre)
    """
    templates = {
        "mars_detective": (
            "A hard-boiled detective on Mars investigates impossible thefts from sealed habitats while uncovering a conspiracy that threatens the entire colony",
            "sci-fi noir mystery"
        ),
        "fantasy_apprentice": (
            "A young wizard's apprentice discovers a forbidden spellbook that reveals a terrible secret about their master",
            "fantasy mystery"
        ),
        "cyberpunk_hacker": (
            "An elite hacker is hired to infiltrate a megacorporation's servers but discovers they're not the only one inside",
            "cyberpunk thriller"
        ),
        "horror_mansion": (
            "You inherit a Victorian mansion from a distant relative, but the house has memories it doesn't want to forget",
            "gothic horror"
        ),
        "space_explorer": (
            "As a deep space explorer, you discover an ancient alien artifact that begins transmitting a message in perfect English",
            "science fiction adventure"
        ),
        "time_traveler": (
            "A time traveler gets stuck in a temporal loop, but each iteration reveals they're changing the past in unexpected ways",
            "time travel mystery"
        ),
        "post_apocalyptic": (
            "Years after the fall of civilization, you discover a radio signal from someone claiming to be from before the apocalypse",
            "post-apocalyptic survival"
        ),
        "superhero_origin": (
            "You wake up with strange powers after a mysterious accident, but your abilities attract the attention of those who caused it",
            "superhero origin story"
        )
    }
    
    return templates.get(template_name, templates["mars_detective"])


if __name__ == "__main__":
    # Demo the advanced features
    print("Interactive Fiction Engine - Advanced Features Demo")
    print("=" * 60)
    
    # Show available templates
    print("\nAvailable story templates:")
    templates = [
        "mars_detective", "fantasy_apprentice", "cyberpunk_hacker",
        "horror_mansion", "space_explorer", "time_traveler",
        "post_apocalyptic", "superhero_origin"
    ]
    
    for template in templates:
        prompt, genre = create_story_from_template(template)
        print(f"\n  {template}:")
        print(f"    {prompt}")
        print(f"    Genre: {genre}")
    
    print("\n" + "=" * 60)
    print("Use StoryManager to save/load stories")
    print("Use StoryAnalyzer to get statistics and insights")