"""
ELA Memory System
Saves and loads conversation history so ELA remembers everything
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from rich.console import Console

console = Console()

class Memory:
    def __init__(self, memory_dir: Path, max_entries: int = 50):
        self.memory_dir = memory_dir
        self.max_entries = max_entries
        self.memory_file = memory_dir / "conversation.json"
        self.facts_file = memory_dir / "learned_facts.json"
        self.history: List[Dict] = []
        self.learned_facts: List[str] = []
        self._load()

    def _load(self):
        """Load memory from disk"""
        if self.memory_file.exists():
            try:
                with open(self.memory_file, "r") as f:
                    data = json.load(f)
                    self.history = data.get("history", [])
                    console.print(f"[dim cyan]  ↳ Loaded {len(self.history)} memories[/dim cyan]")
            except Exception:
                self.history = []

        if self.facts_file.exists():
            try:
                with open(self.facts_file, "r") as f:
                    self.learned_facts = json.load(f)
            except Exception:
                self.learned_facts = []

    def save(self):
        """Save memory to disk"""
        try:
            with open(self.memory_file, "w") as f:
                json.dump({
                    "history": self.history,
                    "last_updated": datetime.now().isoformat()
                }, f, indent=2)
        except Exception as e:
            console.print(f"[dim red]Memory save error: {e}[/dim red]")

    def add(self, role: str, content: str):
        """Add a message to memory"""
        self.history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        # Keep memory within limit
        if len(self.history) > self.max_entries:
            # Keep system context but trim old messages
            self.history = self.history[-self.max_entries:]
        self.save()

    def learn_fact(self, fact: str):
        """Store a learned fact about the user"""
        if fact not in self.learned_facts:
            self.learned_facts.append(fact)
            try:
                with open(self.facts_file, "w") as f:
                    json.dump(self.learned_facts, f, indent=2)
            except Exception:
                pass

    def get_messages(self) -> List[Dict]:
        """Get messages formatted for Claude API (no timestamps)"""
        return [
            {"role": m["role"], "content": m["content"]}
            for m in self.history
        ]

    def clear(self):
        """Clear all memory"""
        self.history = []
        self.learned_facts = []
        if self.memory_file.exists():
            os.remove(self.memory_file)
        console.print("[yellow]  Memory cleared.[/yellow]")

    def summary(self) -> str:
        return f"{len(self.history)} messages stored"
