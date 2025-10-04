from crewai import Crew, Task
from policy_agent import policy_agent

policy_qa_task = Task(
    description="Answer employee questions about HR policies using company documentation.",
    expected_output="A clear, accurate answer to each policy question.",
    agent=policy_agent
)

policy_qa_crew = Crew(
    name="Policy QA Crew",
    tasks=[policy_qa_task]
)