import asyncio
import os
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.base import Response
from autogen_agentchat.messages import (
    TextMessage,
    ToolCallExecutionEvent,
    ToolCallRequestEvent,
)
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient
from autogen_core.models import ModelInfo
from autogen_core.tools import FunctionTool
from autogen_core import CancellationToken
from tools import requirement_parser, test_case_generator, formatter
# Load environment variables
load_dotenv()


def _required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value.strip()


azure_endpoint = _required_env("AZURE_OPENAI_ENDPOINT").rstrip("/") + "/"
api_version = _required_env("AZURE_OPENAI_API_VERSION")
deployment_name = _required_env("AZURE_OPENAI_DEPLOYMENT")
api_key = _required_env("AZURE_OPENAI_API_KEY")
model_name = os.getenv("AZURE_OPENAI_MODEL", deployment_name).strip()

print("ENDPOINT:", azure_endpoint)
print("DEPLOYMENT:", deployment_name)

model_client = AzureOpenAIChatCompletionClient(
   azure_endpoint=azure_endpoint,
   api_version=api_version,
   azure_deployment=deployment_name,
   api_key=api_key,
   model=model_name,
    model_info=ModelInfo(
         vision=False,
         function_calling=True,
         json_output=True,
         family="gpt-4o",
         structured_output=True,
    ),
)

tools = [
    FunctionTool(
        requirement_parser,
        description="Parses requirement text into structured requirement analysis."
    ),
    FunctionTool(
        test_case_generator,
        description="Generates test case content from parsed requirement analysis."
    ),
    FunctionTool(
        formatter,
        description="Formats parsed requirement and test case into final structured output."
    ),
]
assistant = AssistantAgent(
    name="TestCase_Agent",
    model_client=model_client,
    tools=tools,
    max_tool_iterations=3,
    system_message="""
You must call all 3 tools exactly once, in this order, and do not answer before finishing all calls:
1) requirement_parser(requirement)
2) test_case_generator(parsed_requirement)
3) formatter(parsed_requirement, test_case)

If you skip any tool, your answer is invalid.
Return only the exact formatter output.
"""
)

async def main():
    user_input = "User should be able to login with valid credentials."
    try:
        print("\n========== AGENT INTERACTION TRACE ==========")
        print(f"[USER] {user_input}")

        final_response = None
        async for event in assistant.on_messages_stream(
            [TextMessage(content=user_input, source="user")],
            cancellation_token=CancellationToken(),
        ):
            if isinstance(event, ToolCallRequestEvent):
                print(f"[AGENT] Tool request: {event.content}")
            elif isinstance(event, ToolCallExecutionEvent):
                print(f"[TOOL RESULT] {event.content}")
            elif isinstance(event, Response):
                final_response = event

        print("========== FINAL OUTPUT ==========")
        if final_response is not None:
            print(final_response.chat_message.content)
        else:
            print("No final response received from agent.")
    except Exception as error:
        message = str(error)
        if "404" in message or "Resource not found" in message:
            raise RuntimeError(
                "Azure returned 404 Resource not found. Verify AZURE_OPENAI_ENDPOINT, "
                "AZURE_OPENAI_DEPLOYMENT, and AZURE_OPENAI_API_VERSION match an existing "
                "chat model deployment in your Azure OpenAI resource."
            ) from error
        raise

if __name__ == "__main__":
    asyncio.run(main())
 