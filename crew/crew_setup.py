from crewai import Crew

def setup_crew(agents, tasks):
    return Crew(agents=agents, tasks=tasks)
