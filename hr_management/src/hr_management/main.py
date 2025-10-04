from .crew import resume_onboarding_crew

if __name__ == "__main__":
    result = resume_onboarding_crew.kickoff(inputs={
        "job_description": "Backend Engineer with Python & SQL",
        "resumes": ["resume1.pdf", "resume2.pdf"]
    })

    print("\n=== Final Output ===\n")
    print(result)