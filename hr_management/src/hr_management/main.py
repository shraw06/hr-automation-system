from .crew import resume_onboarding_crew
from crew import policy_qa_crew


def main():
    print("Starting Policy QA Crew Orchestrator...")
    policy_qa_crew.run()


if __name__ == "__main__":
    main()