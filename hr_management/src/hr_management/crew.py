from crewai import Crew, Process
from .resume_agent import talent_scout, resume_task
from .onboarding_agent import onboarding_planner, onboarding_task

# Crew integrates resume screening + onboarding
resume_onboarding_crew = Crew(
    agents=[talent_scout, onboarding_planner],
    tasks=[resume_task, onboarding_task],
    process=Process.sequential,   # resume feeds into onboarding
    memory=True                   # shared memory across both agents
)