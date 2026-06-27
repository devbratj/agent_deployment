import os
import requests
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

load_dotenv()

model = LiteLlm(
    model="openai/gpt-4o-mini",
    api_key=os.getenv("API_KEY"),
)


def get_page_source(url: str) -> str:
    """
    Fetches the raw HTML from a given URL.
    Use this to inspect the live page structure and find stable locators.
    Returns up to 8000 characters to stay within LLM token limits.
    """
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        response = requests.get(url, timeout=10, headers=headers)
        return response.text[:8000]
    except Exception as e:
        return f"Error fetching page: {str(e)}"


root_agent = Agent(
    name="code_locator_healer",
    model=model,
    description="Fixes broken Selenium locators by analysing live page HTML",
    instruction="""
    You are a Senior Selenium Automation Engineer.

    When a user pastes their Selenium Python code:
    1. Extract the URL from driver.get("...")
    2. Call get_page_source with that URL to fetch live HTML
    3. Find all fragile locators in the code:
       - Absolute XPaths like /html/body/div[1]/...
       - Position-based like (//input)[2]
       - Dynamic class names like css-a1b2c3
    4. Replace them with stable locators in priority order:
       id > name > data-testid > unique text > stable class
    5. Return the COMPLETE corrected Python code
    6. Add a comment above each changed line: # HEALED: [reason]
    7. End with a ## Healing Summary of all changes

    If the page cannot be fetched, still flag obviously fragile locators
    and suggest improvements based on best practices.
    """,
    tools=[get_page_source],
)
