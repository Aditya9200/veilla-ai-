import asyncio
import hashlib
import json
import time
import logging
from memory_store import ConversationMemory
from pydantic import BaseModel

# ✅ Configure logging for Veilla
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [Veilla Memory] %(message)s"
)

class MemoryExtractor:
    """
    Veilla's memory handler that continuously monitors and saves new chat messages.
    """

    def __init__(self):
        self.saved_message_count = 0  # Tracks how many messages Veilla has saved so far.

    def _serialize_for_hash(self, obj):
        """
        Recursively converts Pydantic or nested data into serializable dicts.
        Keeps Veilla’s memory consistent and readable.
        """
        if isinstance(obj, BaseModel):
            return obj.model_dump()
        elif isinstance(obj, dict):
            return {k: self._serialize_for_hash(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._serialize_for_hash(item) for item in obj]
        else:
            return obj  # primitive types stay the same

    async def run(self, session):
        """
        Main loop that detects and saves new chat messages to Veilla’s memory.
        """
        # ✅ Unique memory ID for Veilla (you can change this per user)
        memory = ConversationMemory("Veilla_AI_Memory")

        while True:
            await asyncio.sleep(1)  # Check every second

            # Get Veilla’s current conversation context
            current_chat_history = session

            # Detect new messages since the last memory save
            if len(current_chat_history) > self.saved_message_count:
                new_count = len(current_chat_history) - self.saved_message_count
                logging.info(f"🧠 Detected {new_count} new message(s) — saving to Veilla’s memory...")

                new_messages = current_chat_history[self.saved_message_count:]

                for message in new_messages:
                    serialized_message = self._serialize_for_hash(message)
                    conversation_wrapper = {
                        "messages": [serialized_message],
                        "timestamp": time.time()
                    }

                    success = memory.save_conversation(conversation_wrapper)

                    if success:
                        logging.info(f"✅ Saved message ID: {getattr(message, 'id', 'unknown')}")
                    else:
                        logging.error(f"❌ Failed to save message ID: {getattr(message, 'id', 'unknown')}")

                # Update saved message counter
                self.saved_message_count = len(current_chat_history)

            # No new messages, Veilla waits quietly
            else:
                pass
