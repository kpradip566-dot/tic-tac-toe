"""Entry point: load .env and run the agent."""
from dotenv import load_dotenv

load_dotenv()

from email_agent.agent import run

run()
