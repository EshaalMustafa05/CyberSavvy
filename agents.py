from crewai import Agent

agent1 = Agent(
    name="Port Scanner",
    role="Scans for open ports",
    goal="Map attack surface",
    backstory="An expert in port scanning using tools like Nmap to map exposed services."
)

agent2 = Agent(
    name="Malware Analyst",
    role="Analyzes suspicious files and logs",
    goal="Detect malware traces in system logs",
    backstory="A digital forensics specialist skilled in spotting malware behaviors."
)

agent3 = Agent(
    name="Threat Intel",
    role="Fetches real-time threat feeds",
    goal="Identify latest cyber threats from external sources",
    backstory="A vigilant watcher of external threat feeds, tracking zero-day vulnerabilities."
)

agent4 = Agent(
    name="Vulnerability Scanner",
    role="Finds software or configuration weaknesses",
    goal="Scan systems for known vulnerabilities",
    backstory="A cyber defender using Nmap to find system vulnerabilities."
)
