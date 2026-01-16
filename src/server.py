import argparse
import uvicorn

from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)

from executor import Executor


def main():
    parser = argparse.ArgumentParser(description="Run the A2A agent.")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host to bind the server")
    parser.add_argument("--port", type=int, default=9010, help="Port to bind the server")
    parser.add_argument("--card-url", type=str, help="URL to advertise in the agent card")
    args = parser.parse_args()
    
    skill = AgentSkill(
        id="quora_deduplication_pred",
        name="Quora Question Pair Deduplication Prediction",
        description="An Agent that predicts whether a pair of user submitted questions are duplicates (semantically the same)",
        tags=["classification", "nlp", "duplicate-detection", "llm"],
        examples=[
            'Input: {"question1": "What is the weather today?", "question2": "How\'s the weather?"} → Output: {"justification": "Different formulations of asking about weather prognosis for today.", "prediction": 1}',
            'Input: {"question1": "What is the weather today?", "question2": "What time is it?"} → Output: {"justification": "One is about the weather, the other question is about time.", "prediction": 0}'
        ]
    )

    agent_card = AgentCard(
        name="Quora Question Pair Deduplication Predictor",
        description="Agent that receives pairs of questions and predicts whether they are semantically same or not, outputs textual justification and binary prediction.",
        url=args.card_url or f"http://{args.host}:{args.port}/",
        version='1.0.0',
        default_input_modes=['text'],
        default_output_modes=['text'],
        capabilities=AgentCapabilities(streaming=True),
        skills=[skill]
    )

    request_handler = DefaultRequestHandler(
        agent_executor=Executor(),
        task_store=InMemoryTaskStore(),
    )
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    )
    uvicorn.run(server.build(), host=args.host, port=args.port)


if __name__ == '__main__':
    main()
