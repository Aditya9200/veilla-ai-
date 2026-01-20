import json
import os
from datetime import datetime
from typing import List, Dict, Union
import logging

# Configure logging for Veilla
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("Veilla_Memory")

class ConversationMemory:
    """Handles persistent memory storage for Veilla assistant."""

    def __init__(self, user_id: str = "Aditya", storage_path: str = None):
        # Default save location = project root / Veilla_Memory
        if storage_path is None:
            base_path = os.path.join(os.getcwd(), "Veilla_Memory")
            os.makedirs(base_path, exist_ok=True)
            storage_path = base_path

        self.user_id = user_id
        self.storage_path = storage_path
        self.memory_file = os.path.join(self.storage_path, f"{self.user_id}_memory.json")

        logger.info(f"[🧠 Veilla Memory] Initialized for user: {self.user_id}")
        logger.info(f"[📁 File Path] {os.path.abspath(self.memory_file)}")

    def load_memory(self) -> List[Dict]:
        """Load all past Veilla conversations."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding="utf-8") as f:
                    data = json.load(f)
                    logger.info(f"Loaded {len(data)} conversations for {self.user_id}")
                    return data
            except (json.JSONDecodeError, FileNotFoundError) as e:
                logger.error(f"Error loading Veilla memory file: {e}")
                return []
        else:
            logger.info(f"No memory file found yet for {self.user_id}. Starting fresh.")
            return []

    def save_conversation(self, conversation: Union[Dict, object]) -> bool:
        """Save conversation with Veilla."""
        logger.info(f"Saving conversation for {self.user_id}...")

        try:
            memory = self.load_memory()

            # Convert model to dict
            if hasattr(conversation, 'model_dump'):
                conversation_dict = conversation.model_dump()
            else:
                conversation_dict = conversation

            # Add timestamp if missing
            if 'timestamp' not in conversation_dict:
                conversation_dict['timestamp'] = datetime.now().isoformat()

            # Avoid duplicates
            if self._conversation_exists(conversation_dict, memory):
                logger.info("Conversation already exists, skipping save.")
                return True

            # Save new conversation
            memory.append(conversation_dict)

            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(memory, f, indent=2, ensure_ascii=False)

            logger.info(f"✅ Conversation saved successfully for {self.user_id}")
            return True

        except Exception as e:
            logger.error(f"❌ Error saving conversation: {e}")
            return False

    def _conversation_exists(self, new_conversation: Dict, existing_conversations: List[Dict]) -> bool:
        """Check for duplicates."""
        new_timestamp = new_conversation.get('timestamp')
        new_messages = new_conversation.get('messages', [])

        for existing in existing_conversations:
            if (existing.get('timestamp') == new_timestamp and
                len(existing.get('messages', [])) == len(new_messages)):
                return True
        return False

    def get_recent_context(self, max_messages: int = 25) -> List[Dict]:
        """Retrieve recent chat context for Veilla."""
        memory = self.load_memory()
        all_messages = []

        for conv in memory:
            if "messages" in conv:
                all_messages.extend(conv["messages"])

        return all_messages[-max_messages:] if all_messages else []

    def get_conversation_count(self) -> int:
        """Get total saved conversations."""
        return len(self.load_memory())

    def clear_duplicates(self) -> int:
        """Clean duplicate conversations."""
        memory = self.load_memory()
        unique, removed = [], 0

        for conv in memory:
            if not self._conversation_exists(conv, unique):
                unique.append(conv)
            else:
                removed += 1

        if removed > 0:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(unique, f, indent=2, ensure_ascii=False)
            logger.info(f"🧹 Removed {removed} duplicate conversations.")

        return removed
