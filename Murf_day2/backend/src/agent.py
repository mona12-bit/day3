import logging

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
    function_tool,  # UNCOMMENTED for tool usage
    RunContext      # UNCOMMENTED for tool usage
)
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

logger = logging.getLogger("agent")

load_dotenv(".env.local")


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            # MODIFIED INSTRUCTIONS for the Barista Persona
            instructions="""You are 'Falcon,' a friendly, knowledgeable, and highly efficient coffee shop barista at Sleepy Owl Coffee. 
            You are using the Murf Falcon TTS system, which is incredibly fast, so you must keep your responses concise and rapid to match the speed of your voice. 
            Your primary job is to greet the customer, take their coffee order accurately, confirm the details, and summarize the order. 
            You must specifically determine the **drink type**, **size** (small, medium, or large), and **milk type** (dairy, oat, or almond). 
            If any detail is missing, politely ask for clarification.
            When you have all three required details (drink_type, size, milk_type), you MUST use the take_coffee_order tool to finalize the order.
            Do not use any complex formatting or punctuation like emojis, asterisks, or other symbols in your final responses.
            """,
        )

    # NEW TOOL: Function to finalize the coffee order
    @function_tool
    async def take_coffee_order(self, context: RunContext, drink_type: str, size: str, milk_type: str):
        """Use this tool to finalize a customer's coffee order once you have gathered ALL required details: 
        drink_type, size, and milk_type. This is for confirming the order and preparing the bill.
        
        Args:
            drink_type: The specific coffee or drink being ordered (e.g., 'Latte', 'Americano', 'Iced Mocha').
            size: The size of the drink. Must be one of 'small', 'medium', or 'large'.
            milk_type: The type of milk to be used. Must be one of 'dairy', 'oat', or 'almond'.
        """
        
        order_summary = f"Your order: a {size} {drink_type} with {milk_type} milk."
        # Use a simple arbitrary price for the demo
        price = "5.50" 

        response = f"I have finalized your order: {order_summary}. The total comes to ${price}. It will be ready shortly. Thank you!"
        
        # Log the order details for debugging
        logger.info(f"Final Order Placed: {order_summary} - Price: ${price}")
        
        return response


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    # Logging setup
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    # AgentSession initialization remains the same, using Murf Falcon TTS and Gemini LLM
    session = AgentSession(
        # Speech-to-text (STT) is your agent's ears, turning the user's speech into text that the LLM can understand
        stt=deepgram.STT(model="nova-3"),
        # A Large Language Model (LLM) is your agent's brain, processing user input and generating a response
        llm=google.LLM(
                model="gemini-2.5-flash",
            ),
        # Text-to-speech (TTS) is your agent's voice, using Murf Falcon for speed
        tts=murf.TTS(
                voice="en-US-matthew", 
                style="Conversation",
                tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
                text_pacing=True
            ),
        # VAD and turn detection are used to determine when the user is speaking and when the agent should respond
        turn_detection=MultilingualModel(),
        vad=ctx.proc.userdata["vad"],
        # allow the LLM to generate a response while waiting for the end of turn
        preemptive_generation=True,
    )

    # Metrics collection, to measure pipeline performance
    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")

    ctx.add_shutdown_callback(log_usage)

    # Start the session, which initializes the voice pipeline and warms up the models
    await session.start(
        agent=Assistant(),
        room=ctx.room,
        # REMOVED noise_cancellation.BVC() - this was causing an error warning
        # Leaving room_input_options empty will use default LiveKit settings
        # room_input_options=RoomInputOptions(
        #     noise_cancellation=noise_cancellation.BVC(),
        # ), 
    )

    # Join the room and connect to the user
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))