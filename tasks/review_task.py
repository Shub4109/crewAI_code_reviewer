from crewai import Task

def get_review_task(agent, code_snippet: str):
    return Task(
        description=f"Review the following code and provide improvements:\n\n{code_snippet}",
        agent=agent,
        expected_output="Detailed review with improvements, bug fixes, and optimization suggestions."
    )
