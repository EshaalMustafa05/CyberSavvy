from crewai import Crew
from agents import agent1, agent2, agent3, agent4
from tasks import real_scan_task, malware_analysis_task, threat_feed_task, vulnerability_task
from dotenv import load_dotenv

load_dotenv()

print("✅ Agents and tasks loaded.")

crew = Crew(
    agents=[agent1, agent2, agent3, agent4],
    tasks=[real_scan_task, malware_analysis_task, threat_feed_task, vulnerability_task],
    verbose=True
)

result = crew.kickoff()

print("\n🎯 Crew Task Results:\n")
print(result)
