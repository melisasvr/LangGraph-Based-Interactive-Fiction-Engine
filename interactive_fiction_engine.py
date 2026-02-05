"""
LangGraph-Based Interactive Fiction Engine

This module creates dynamic, branching narratives based on user inputs,
managing state and story progression through LangGraph.
"""

from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from dotenv import load_dotenv
import json
import os

# Load environment variables from .env file
load_dotenv()

# State definition for the interactive fiction
class StoryState(TypedDict):
    """State tracking for the interactive fiction engine."""
    
    # Story metadata
    story_prompt: str
    genre: str
    
    # Current state
    current_scene: str
    scene_number: int
    
    # User interaction
    user_choice: Optional[str]
    available_choices: List[str]
    
    # Story memory and context
    story_history: List[str]
    choices_made: List[str]
    key_facts: List[str]
    
    # Characters and world state
    characters_met: List[str]
    inventory: List[str]
    
    # Control flow
    story_complete: bool


class InteractiveFictionEngine:
    """
    LangGraph-based engine for creating and managing interactive fiction.
    """
    
    def __init__(self, model_name: str = "llama-3.1-8b-instant", temperature: float = 0.7):
        self.llm = ChatGroq(model=model_name, temperature=temperature)
        self.graph = self._build_graph()
        
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine for the interactive fiction."""
        
        workflow = StateGraph(StoryState)
        
        # Add nodes
        workflow.add_node("initialize_story", self._initialize_story)
        workflow.add_node("generate_scene", self._generate_scene)
        workflow.add_node("generate_choices", self._generate_choices)
        workflow.add_node("process_choice", self._process_choice)
        workflow.add_node("check_ending", self._check_ending)
        
        # --- ROUTING LOGIC ---
        # Determines if we are starting new (Scene 0) or continuing (Processing a choice)
        def route_start(state: StoryState):
            if state.get("scene_number", 0) == 0:
                return "initialize_story"
            return "process_choice"

        workflow.set_conditional_entry_point(
            route_start,
            {
                "initialize_story": "initialize_story",
                "process_choice": "process_choice"
            }
        )
        
        workflow.add_edge("initialize_story", "generate_choices")
        workflow.add_edge("process_choice", "check_ending")
        
        workflow.add_conditional_edges(
            "check_ending",
            self._should_continue,
            {
                "continue": "generate_scene",
                "end": END
            }
        )
        
        workflow.add_edge("generate_scene", "generate_choices")
        
        # STOP the graph after generating choices so the engine waits for user input
        workflow.add_edge("generate_choices", END)
        
        return workflow.compile()
    
    def _initialize_story(self, state: StoryState) -> dict:
        """Initialize the story with the given prompt."""
        print("   > Generating opening scene...") 
        system_prompt = f"""You are a creative interactive fiction writer specializing in {state.get('genre', 'adventure')} stories.
        
Your task is to create an engaging, immersive narrative based on the story prompt.

Story Prompt: {state['story_prompt']}

Write an opening scene that:
1. Sets the atmosphere and tone
2. Introduces the protagonist and their situation
3. Establishes the initial conflict or mystery
4. Ends at a natural decision point

IMPORTANT: Write ONLY the narrative story text. Do not include labels like 'Key Facts' or metadata.
Keep the scene concise but vivid (2-3 paragraphs)."""
        
        response = self.llm.invoke([SystemMessage(content=system_prompt)])
        
        return {
            "current_scene": response.content,
            "scene_number": 1,
            "story_history": [response.content],
            "story_complete": False
        }
    
    def _generate_scene(self, state: StoryState) -> dict:
        """Generate the next scene based on the user's choice."""
        print(f"   > Generating scene {state['scene_number'] + 1}...") 
        
        recent_history = "\n\n".join(state["story_history"][-3:])
        key_facts_str = "\n".join(f"- {fact}" for fact in state.get("key_facts", []))
        
        system_prompt = f"""You are continuing an interactive {state.get('genre', 'adventure')} story.

Story Premise: {state['story_prompt']}

Recent Story Context:
{recent_history}

Key Facts: {key_facts_str if key_facts_str else "None yet"}
Inventory: {", ".join(state.get("inventory", [])) or "Empty"}

The user chose: "{state.get('user_choice', 'continue')}"

Write the next scene that follows logically from this choice.

IMPORTANT RULES:
1. Write ONLY the narrative prose of the story.
2. DO NOT include headers or labels like 'Key Facts', 'Inventory', or 'The user chose'.
3. DO NOT repeat the user's choice back to them.
4. Advance the plot meaningfully and end at a natural decision point.

Keep the scene concise but engaging (2-3 paragraphs)."""
        
        response = self.llm.invoke([SystemMessage(content=system_prompt)])
        new_history = state["story_history"] + [response.content]
        
        return {
            "current_scene": response.content,
            "scene_number": state["scene_number"] + 1,
            "story_history": new_history
        }
    
    def _generate_choices(self, state: StoryState) -> dict:
        """Generate meaningful choices for the current scene."""
        print("   > Generating choices...") 
        
        system_prompt = f"""Based on the current scene, generate 3-4 compelling choices.

Current Scene:
{state['current_scene']}

Generate a JSON array of strings only, like:
["Choice 1", "Choice 2", "Choice 3"]"""
        
        response = self.llm.invoke([SystemMessage(content=system_prompt)])
        
        try:
            content = response.content.strip()
            start = content.find('[')
            end = content.rfind(']') + 1
            if start != -1 and end > start:
                choices = json.loads(content[start:end])
            else:
                raise ValueError
        except:
            choices = ["Proceed cautiously", "Look around", "Check inventory", "Wait"]
        
        return {"available_choices": choices}
    
    def _process_choice(self, state: StoryState) -> dict:
        """Process the user's choice and update the history of choices."""
        if not state.get("user_choice"):
            return {}

        new_choices = state.get("choices_made", []) + [state["user_choice"]]
        return {"choices_made": new_choices}
    
    def _check_ending(self, state: StoryState) -> dict:
        """Check if story should end."""
        if state["scene_number"] >= 15: 
            return {"story_complete": True}
        return {"story_complete": False}
    
    def _should_continue(self, state: StoryState) -> str:
        return "end" if state.get("story_complete", False) else "continue"
    
    def start_story(self, story_prompt: str, genre: str = "adventure") -> dict:
        initial_state = {
            "story_prompt": story_prompt,
            "genre": genre,
            "current_scene": "",
            "scene_number": 0,
            "user_choice": None,
            "available_choices": [],
            "story_history": [],
            "choices_made": [],
            "key_facts": [],
            "characters_met": [],
            "inventory": [],
            "story_complete": False
        }
        
        result = self.graph.invoke(initial_state)
        
        return {
            "scene": result["current_scene"],
            "choices": result["available_choices"],
            "scene_number": result["scene_number"],
            "complete": result["story_complete"],
            "state": result
        }
    
    def make_choice(self, state: StoryState, choice_index: int) -> dict:
        if choice_index < 0 or choice_index >= len(state["available_choices"]):
            raise ValueError("Invalid choice index")
        
        state["user_choice"] = state["available_choices"][choice_index]
        result = self.graph.invoke(state)
        
        return {
            "scene": result.get("current_scene", "The End."),
            "choices": result.get("available_choices", []),
            "scene_number": result["scene_number"],
            "complete": result.get("story_complete", False),
            "state": result
        }
        
    def get_story_summary(self, state: StoryState) -> str:
        """Generate a proper summary using the LLM."""
        system_prompt = f"Summarize this interactive fiction story based on these scenes and choices made: {state['choices_made']}"
        response = self.llm.invoke([SystemMessage(content=system_prompt)])
        return response.content