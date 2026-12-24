import os

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()


def connect_to_foundry():
    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    agent_name = os.getenv("FOUNDRY_AGENT_NAME")

    if not endpoint:
        raise ValueError("Foundry endpoint is missing.")

    if not agent_name:
        raise ValueError("Foundry agent name is missing.")

    credential = DefaultAzureCredential()

    project = AIProjectClient(
        endpoint=endpoint,
        credential=credential
    )

    # Bind the client directly to your existing agent
    openai_client = project.get_openai_client(
        agent_name=agent_name
    )

    return project, openai_client, credential, agent_name
