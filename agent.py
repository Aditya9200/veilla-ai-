from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, ChatContext, ChatMessage
from livekit.plugins import google, noise_cancellation

# === Import custom modules ===
from Veilla_prompts import instructions_prompt, Reply_prompts
from veilla import speak, listen, perform_task, rag_response
from memory_loop import MemoryExtractor
from Veilla_reasoning import thinking_capability
from veilla_google_search import google_search, get_current_datetime
from veilla_get_weather import get_weather

# === NEW FEATURE ENGINE IMPORT ===
from veilla_features import handle_feature


# ===================================================
# CUSTOM AGENT WITH COMMAND HANDLER
# ===================================================
class Assistant(Agent):
    def __init__(self, chat_ctx) -> None:
        super().__init__(
            chat_ctx=chat_ctx,
            instructions=instructions_prompt,
            llm=google.beta.realtime.RealtimeModel(voice="Charon"),
            tools=[thinking_capability]
        )

    async def on_message(self, msg: ChatMessage):
        text = msg.text.lower().strip()

        # ================================================
        #  FEATURE TRIGGER HANDLER
        # ================================================
        if text.startswith("scan object"):
            result = handle_feature("scan_object", "object.jpg")
            await self.send_message(str(result))
            return

        if text.startswith("scan face"):
            result = handle_feature("scan_face", "face.jpg")
            await self.send_message(str(result))
            return

        if text.startswith("auto reply"):
            data = text.replace("auto reply", "").strip()
            result = handle_feature("auto_reply", data)
            await self.send_message(str(result))
            return

        if text.startswith("knowledge"):
            q = text.replace("knowledge", "").strip()
            result = handle_feature("knowledge", q)
            await self.send_message(str(result))
            return

        if text.startswith("daily update"):
            result = handle_feature("daily_update")
            await self.send_message(str(result))
            return

        if text.startswith("add schedule"):
            task = text.replace("add schedule", "").strip()
            result = handle_feature("add_schedule", task)
            await self.send_message(str(result))
            return

        if text.startswith("self update"):
            permission = text.replace("self update", "").strip()
            result = handle_feature("self_update", permission)
            await self.send_message(str(result))
            return

        # Default behavior for normal messages
        await super().on_message(msg)



# ===================================================
#  ENTRYPOINT
# ===================================================
async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(preemptive_generation=True)

    current_ctx = session.history.items

    await session.start(
        room=ctx.room,
        agent=Assistant(chat_ctx=current_ctx),
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC()
        ),
    )

    await session.generate_reply(instructions=Reply_prompts)

    conv_ctx = MemoryExtractor()
    await conv_ctx.run(current_ctx)


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
