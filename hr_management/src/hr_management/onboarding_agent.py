from crewai import Agent, Task

# Use Gemini LLM instead of OpenAI, loading API key from .env
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

onboarding_llm = ChatGoogleGenerativeAI(
    model="gemini-pro",
    google_api_key=GEMINI_API_KEY,
    temperature=0.6
)

onboarding_planner = Agent(
    role="Onboarding Planner",
    goal="Create onboarding plans for new employees.",
    backstory="You design structured onboarding programs for smooth integration.",
    llm=onboarding_llm,
    memory=True
)


import pymongo
from pymongo import MongoClient
from typing import Dict

def generate_onboarding_plan_llm(candidate: Dict) -> str:
    # Compose candidate info for prompt
    candidate_info = (
        f"Name: {candidate.get('name', 'Candidate')}\n"
        f"College: {candidate.get('College', 'Unknown College')}\n"
        f"Age: {candidate.get('Age', 'Unknown Age')}\n"
        f"Tech Skills: {', '.join(candidate.get('Tech skills', []))}\n"
        f"Soft Skills: {', '.join(candidate.get('Soft skills', []))}\n"
    )
    job_description = candidate.get('job description', 'No job description provided')
    # Create a CrewAI Task for this candidate
    onboarding_task = Task(
        description=(
            "Take the candidate qualities extracted from resumes and generate a personalized 2-week onboarding plan. "
            f"This onboarding plan should be tailored for the following job description: {job_description}\n"
            f"Candidate details:\n{candidate_info}"
        ),
        expected_output="A structured onboarding plan tailored to candidate strengths and role.",
        agent=onboarding_planner
    )
    # Run the agent to get the onboarding plan
    plan = onboarding_task.execute()
    return plan

def process_hired_candidates(mongo_uri: str, db_name: str, collection_name: str):
    client = MongoClient(mongo_uri)
    db = client[db_name]
    collection = db[collection_name]
    
    hired_candidates = collection.find({"hired": True})
    for candidate in hired_candidates:
        onboarding_plan = generate_onboarding_plan_llm(candidate)
        collection.update_one(
            {"_id": candidate["_id"]},
            {"$set": {"onboarding_plan": onboarding_plan}}
        )
    client.close()

if __name__ == "__main__":
    # Example usage
    mongo_uri = "mongodb://localhost:27017/"
    db_name = "hr_db"
    collection_name = "resumes"
    process_hired_candidates(mongo_uri, db_name, collection_name)