from google.adk.agents.llm_agent import Agent
from google.genai import types
# from google.adk.models.lite_llm import LiteLlm


root_agent = Agent(
    # model=LiteLlm(model="openai/gpt-4o"),
    model = 'gemini-3.5-flash',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge',
    generate_content_config=types.GenerateContentConfig(
        temperature=0.3,  # Lower values make answers more consistent.
        max_output_tokens=800,
    ),
)

