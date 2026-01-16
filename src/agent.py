from typing import Any
import json
import os
from pydantic import BaseModel, ValidationError
from a2a.server.tasks import TaskUpdater
from a2a.types import Message, TaskState, Part, TextPart, DataPart
from a2a.utils import get_message_text, new_agent_text_message
from litellm import completion
from messenger import Messenger
from schemas import QuestionPair, DeduplicationResponse

class Agent:
    def __init__(self):
        self.base_url = os.getenv("BASE_URL", "http://localhost:11434/v1")
        self.api_key = os.getenv("API_KEY", "ollama_doesnt_need_it")
        self.model = os.getenv("MODEL", "openai/gpt-oss:20b")
        
        # Prompt placeholder - fill this in later
        self.system_prompt = """You are an expert at identifying duplicate questions. Given two questions, 
determine if they are semantically equivalent (asking the same thing) or different.
Respond with a JSON object containing:
- "justification": first reason about why questions can be duplicate or not, and give brief explanation of your decision
- "prediction": 1 if duplicate, 0 if not duplicate
"""
    async def run(self, message: Message, updater: TaskUpdater) -> None:
        """Process question pair and return duplicate prediction.
        
        Args:
            message: The incoming message containing a question pair
            updater: Report progress and results
        """
        input_text = get_message_text(message)
        
        try:
            question_pair = QuestionPair.model_validate_json(input_text)
        except ValidationError as e:
            await updater.reject(new_agent_text_message(f"Invalid question pair format: {e}"))
            return
        
        await updater.update_status(
            TaskState.working, 
            new_agent_text_message("Analyzing question pair...")
        )
        
        # Prepare the user message
        user_message = f"""Question 1: {question_pair.question1}
Question 2: {question_pair.question2}
Are these questions duplicates? Respond with JSON containing "justification" and "prediction" (0 or 1)."""
        
        try:
            # Call LLM using litellm
            response = completion(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_message}
                ],
                api_key=self.api_key,
                base_url=self.base_url,
                temperature=0.0,  # Deterministic for evaluation
                response_format={"type": "json_object"}  # Request JSON response
            )
            
            response_text = response.choices[0].message.content
            
            # Parse and validate response
            try:
                response_data = json.loads(response_text)
                result = DeduplicationResponse.model_validate(response_data)
            except (json.JSONDecodeError, ValidationError) as e:
                await updater.reject(
                    new_agent_text_message(f"LLM returned invalid format: {e}\nResponse: {response_text}")
                )
                return
            
            # Return the prediction
            await updater.add_artifact(
                parts=[
                    Part(root=DataPart(data={
                        "prediction": result.prediction,
                        "justification": result.justification
                    }))
                ],
                name="Prediction"
            )
            
        except Exception as e:
            await updater.reject(
                new_agent_text_message(f"Error calling LLM: {str(e)}")
            )