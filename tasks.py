from crewai import Task
from real_scan import run_nmap_scan
from malware_analysis import detect_system_malware
from threat_feed import get_threat_intel
from vulnerability import check_vulnerabilities
from agents import agent1, agent2, agent3, agent4

real_scan_task = Task(
    description="Run a local port scan using Nmap.",
    expected_output="List of open ports and services on 127.0.0.1.",
    agent=agent1,  # ✅ assign agent
    func=run_nmap_scan
)

malware_analysis_task = Task(
    description="Analyze a sample log file for malware indicators.",
    expected_output="Suspicious patterns or malware signatures.",
    agent=agent2,
    func=detect_system_malware

)

threat_feed_task = Task(
    description="Fetch the latest threat intelligence from API.",
    expected_output="List of recent threats (malware, exploits, CVEs).",
    agent=agent3,
    func=get_threat_intel
)

vulnerability_task = Task(
    description="Run vulnerability check.",
    expected_output="Vulnerable services identified.",
    func=check_vulnerabilities
)