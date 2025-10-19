import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
from datetime import datetime, timedelta
import json
import threading
import queue
import sqlite3
import os
import subprocess
import requests
import psutil
import traceback
from pathlib import Path

st.markdown(
    """
    <div style='text-align: center;'>
        <h1 style='
            font-size: 100px;
            background: linear-gradient(to right, red, blue);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            display: inline-block;
        '>
            CyberSavvy
        </h1>
    </div>
    """,
    unsafe_allow_html=True
)

# Import your agent modules with better error handling
AGENTS_IMPORTED = False
imported_functions = {}

def safe_import():
    global AGENTS_IMPORTED, imported_functions
    
    try:
        # Try to import malware analysis
        try:
            from malware_analysis import detect_system_malware
            imported_functions['malware'] = detect_system_malware
            st.sidebar.success("✅ Malware Analysis Agent loaded")
        except ImportError as e:
            st.sidebar.error(f"❌ Malware Analysis: {e}")
            
        # Try to import network scanner
        try:
            from real_scan import run_nmap_scan
            imported_functions['nmap'] = run_nmap_scan
            st.sidebar.success("✅ Network Scanner Agent loaded")
        except ImportError as e:
            st.sidebar.error(f"❌ Network Scanner: {e}")
            
        # Try to import threat feed
        try:
            from threat_feed import get_threat_intel
            imported_functions['threat'] = get_threat_intel
            st.sidebar.success("✅ Threat Intelligence Agent loaded")
        except ImportError as e:
            st.sidebar.error(f"❌ Threat Intelligence: {e}")
            
        # Try to import vulnerability scanner
        try:
            from vulnerability import check_vulnerabilities
            imported_functions['vuln'] = check_vulnerabilities
            st.sidebar.success("✅ Vulnerability Scanner Agent loaded")
        except ImportError as e:
            st.sidebar.error(f"❌ Vulnerability Scanner: {e}")
            
        if imported_functions:
            AGENTS_IMPORTED = True
            st.sidebar.info(f"🔌 {len(imported_functions)}/4 agents connected")
        else:
            st.sidebar.warning("⚠️ No agents could be imported. Using demo mode.")
            
    except Exception as e:
        st.sidebar.error(f"🚨 Critical import error: {e}")

# Call the safe import function
safe_import()

# Page configuration
st.set_page_config(
    page_title="Cybersecurity Multi-Agent Dashboard",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for cybersecurity theme
st.markdown("""
<style>
    .main > div {
        padding-top: 2rem;
    }
    
    .cyber-header {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%);
        padding: 2rem;
        border-radius: 15px;
        color: #00ff41;
        text-align: center;
        margin-bottom: 2rem;
        border: 2px solid #00ff41;
        box-shadow: 0 0 20px rgba(0, 255, 65, 0.3);
    }
    
    .agent-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 2px solid #00ff41;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        color: #00ff41;
        box-shadow: 0 0 15px rgba(0, 255, 65, 0.2);
    }
    
    .agent-card h4 {
        color: #00ff41;
        text-shadow: 0 0 10px rgba(0, 255, 65, 0.5);
    }
    
    .status-active {
        color: #00ff41;
        font-weight: bold;
        text-shadow: 0 0 5px rgba(0, 255, 65, 0.8);
    }
    
    .status-scanning {
        color: #ffa500;
        font-weight: bold;
        text-shadow: 0 0 5px rgba(255, 165, 0, 0.8);
    }
    
    .status-idle {
        color: #666;
        font-weight: bold;
    }
    
    .threat-alert {
        background: linear-gradient(135deg, #8b0000 0%, #ff0000 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border: 2px solid #ff0000;
        animation: pulse 2s infinite;
    }
    
    .safe-status {
        background: linear-gradient(135deg, #006400 0%, #00ff41 100%);
        color: #000;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border: 2px solid #00ff41;
    }
    
    .activity-log {
        background-color: #0f0f23;
        color: #00ff41;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #00ff41;
        margin: 0.5rem 0;
        font-family: 'Courier New', monospace;
        font-size: 0.9rem;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.7; }
        100% { opacity: 1; }
    }
    
    .metric-cyber {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 100%);
        color: #00ff41;
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #00ff41;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Agent wrapper class for monitoring
class AgentMonitor:
    def __init__(self):
        self.agents = {
            'malware_analyzer': {
                'name': 'Malware Analysis Agent',
                'status': 'idle',
                'last_activity': None,
                'tasks_completed': 0,
                'threats_found': 0,
                'current_task': 'Standby',
                'cpu_usage': 0,
                'memory_usage': 0
            },
            'network_scanner': {
                'name': 'Network Scanning Agent', 
                'status': 'idle',
                'last_activity': None,
                'tasks_completed': 0,
                'ports_scanned': 0,
                'current_task': 'Standby',
                'cpu_usage': 0,
                'memory_usage': 0
            },
            'threat_intel': {
                'name': 'Threat Intelligence Agent',
                'status': 'idle', 
                'last_activity': None,
                'tasks_completed': 0,
                'threats_collected': 0,
                'current_task': 'Standby',
                'cpu_usage': 0,
                'memory_usage': 0
            },
            'vuln_scanner': {
                'name': 'Vulnerability Scanner Agent',
                'status': 'idle',
                'last_activity': None, 
                'tasks_completed': 0,
                'vulns_found': 0,
                'current_task': 'Standby',
                'cpu_usage': 0,
                'memory_usage': 0
            }
        }
        self.activity_log = []
        self.system_alerts = []
    
    def log_activity(self, agent_id, activity, status='success'):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.activity_log.insert(0, {
            'timestamp': timestamp,
            'agent': agent_id,
            'activity': activity,
            'status': status
        })
        # Keep only last 50 activities
        if len(self.activity_log) > 50:
            self.activity_log = self.activity_log[:50]
    
    def execute_malware_analysis(self, log_file="sample_log.txt"):
        if 'malware' not in imported_functions:
            return ["Error: Malware analysis agent not available"]
            
        self.agents['malware_analyzer']['status'] = 'scanning'
        self.agents['malware_analyzer']['current_task'] = f'Analyzing {log_file}'
        self.log_activity('malware_analyzer', f'Starting malware analysis on {log_file}')
        
        try:
            # Create sample log if it doesn't exist
            if not os.path.exists(log_file):
                with open(log_file, 'w') as f:
                    f.write("INFO: System startup\n")
                    f.write("ERROR: Unauthorized access attempt detected from IP 192.168.1.100\n") 
                    f.write("WARNING: Suspicious file behavior - potential malware activity\n")
                    f.write("ALERT: Trojan.Win32.Generic detected in system32\n")
                    f.write("ERROR: Exploit attempt blocked\n")
                    f.write("INFO: Malware scan completed\n")
            
            result = imported_functions['malware'](log_file)
            threats_found = len([r for r in result if "No malware" not in r])
            
            self.agents['malware_analyzer']['tasks_completed'] += 1
            self.agents['malware_analyzer']['threats_found'] += threats_found
            self.agents['malware_analyzer']['status'] = 'idle'
            self.agents['malware_analyzer']['current_task'] = 'Analysis complete'
            self.agents['malware_analyzer']['last_activity'] = datetime.now()
            
            if threats_found > 0:
                self.system_alerts.append(f"🚨 THREAT DETECTED: {threats_found} malware indicators found!")
                self.log_activity('malware_analyzer', f'Found {threats_found} threats', 'alert')
            else:
                self.log_activity('malware_analyzer', 'No threats detected', 'success')
                
            return result
            
        except Exception as e:
            self.log_activity('malware_analyzer', f'Error: {str(e)}', 'error')
            self.agents['malware_analyzer']['status'] = 'error'
            return [f"Error during analysis: {str(e)}"]
    
    def execute_network_scan(self, target="127.0.0.1"):
        if 'nmap' not in imported_functions:
            return "Error: Network scanner agent not available"
            
        self.agents['network_scanner']['status'] = 'scanning'
        self.agents['network_scanner']['current_task'] = f'Scanning {target}'
        self.log_activity('network_scanner', f'Starting network scan on {target}')
        
        try:
            result = imported_functions['nmap'](target)
            
            # Count open ports from result
            open_ports = result.count("open")
            
            self.agents['network_scanner']['tasks_completed'] += 1
            self.agents['network_scanner']['ports_scanned'] += open_ports
            self.agents['network_scanner']['status'] = 'idle'
            self.agents['network_scanner']['current_task'] = 'Scan complete'
            self.agents['network_scanner']['last_activity'] = datetime.now()
            
            if open_ports > 0:
                self.log_activity('network_scanner', f'Found {open_ports} open ports', 'success')
            else:
                self.log_activity('network_scanner', 'No open ports detected', 'success')
                
            return result
            
        except Exception as e:
            self.log_activity('network_scanner', f'Error: {str(e)}', 'error')
            self.agents['network_scanner']['status'] = 'error'
            return f"Error during scan: {str(e)}"
    
    def execute_threat_intel(self):
        if 'threat' not in imported_functions:
            return "Error: Threat intelligence agent not available"
            
        self.agents['threat_intel']['status'] = 'scanning'
        self.agents['threat_intel']['current_task'] = 'Fetching threat intelligence'
        self.log_activity('threat_intel', 'Fetching latest threat intelligence')
        
        try:
            result = imported_functions['threat']()
            
            if isinstance(result, dict) and 'threats' in result:
                threat_count = len(result['threats'])
                self.agents['threat_intel']['threats_collected'] += threat_count
                if threat_count > 0:
                    self.system_alerts.append(f"⚠️ NEW THREATS: {threat_count} new threats in feed!")
            
            self.agents['threat_intel']['tasks_completed'] += 1
            self.agents['threat_intel']['status'] = 'idle'
            self.agents['threat_intel']['current_task'] = 'Intelligence updated'
            self.agents['threat_intel']['last_activity'] = datetime.now()
            
            self.log_activity('threat_intel', 'Threat intelligence updated', 'success')
            return result
            
        except Exception as e:
            self.log_activity('threat_intel', f'Error: {str(e)}', 'error')
            self.agents['threat_intel']['status'] = 'error'
            return f"Error fetching threat intel: {str(e)}"
    
    def execute_vuln_scan(self):
        if 'vuln' not in imported_functions:
            return "Error: Vulnerability scanner agent not available"
            
        self.agents['vuln_scanner']['status'] = 'scanning'
        self.agents['vuln_scanner']['current_task'] = 'Scanning for vulnerabilities'
        self.log_activity('vuln_scanner', 'Starting vulnerability scan')
        
        try:
            result = imported_functions['vuln']()
            
            # Count vulnerabilities in result
            vuln_count = result.count("VULNERABLE") if isinstance(result, str) else 0
            
            self.agents['vuln_scanner']['tasks_completed'] += 1
            self.agents['vuln_scanner']['vulns_found'] += vuln_count
            self.agents['vuln_scanner']['status'] = 'idle'
            self.agents['vuln_scanner']['current_task'] = 'Scan complete'
            self.agents['vuln_scanner']['last_activity'] = datetime.now()
            
            if vuln_count > 0:
                self.system_alerts.append(f"🔓 VULNERABILITIES: {vuln_count} vulnerabilities detected!")
                self.log_activity('vuln_scanner', f'Found {vuln_count} vulnerabilities', 'alert')
            else:
                self.log_activity('vuln_scanner', 'No vulnerabilities found', 'success')
                
            return result
            
        except Exception as e:
            self.log_activity('vuln_scanner', f'Error: {str(e)}', 'error')
            self.agents['vuln_scanner']['status'] = 'error'
            return f"Error during vulnerability scan: {str(e)}"
    
    def update_system_metrics(self):
        """Update CPU and memory usage for agents"""
        for agent_id in self.agents:
            if self.agents[agent_id]['status'] == 'scanning':
                self.agents[agent_id]['cpu_usage'] = np.random.uniform(60, 90)
                self.agents[agent_id]['memory_usage'] = np.random.uniform(40, 70)
            else:
                self.agents[agent_id]['cpu_usage'] = np.random.uniform(5, 25)
                self.agents[agent_id]['memory_usage'] = np.random.uniform(10, 30)

# Initialize session state
if 'agent_monitor' not in st.session_state:
    st.session_state.agent_monitor = AgentMonitor()

monitor = st.session_state.agent_monitor

# Header
st.markdown("""
<div class="cyber-header">
    <h1>🔒 CYBERSECURITY MULTI-AGENT COMMAND CENTER</h1>
    <h3>Real-time Security Operations Dashboard</h3>
    <p>🕒 SYSTEM TIME: {} | 🛡️ THREAT LEVEL: ELEVATED</p>
</div>
""".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")), unsafe_allow_html=True)

# Sidebar controls
st.sidebar.header("🎛️ AGENT CONTROL PANEL")

# Show connection status for each agent
st.sidebar.subheader("🔌 Agent Connection Status")

if st.sidebar.button("🔍 Execute Malware Analysis", type="primary", disabled=('malware' not in imported_functions)):
    with st.spinner("Analyzing logs for malware..."):
        result = monitor.execute_malware_analysis()
        st.session_state.malware_result = result

if st.sidebar.button("🌐 Execute Network Scan", type="primary", disabled=('nmap' not in imported_functions)):
    with st.spinner("Scanning network..."):
        result = monitor.execute_network_scan()
        st.session_state.scan_result = result

if st.sidebar.button("📡 Fetch Threat Intelligence", type="primary", disabled=('threat' not in imported_functions)):
    with st.spinner("Fetching threat intelligence..."):
        result = monitor.execute_threat_intel()
        st.session_state.threat_result = result

if st.sidebar.button("🔓 Execute Vulnerability Scan", type="primary", disabled=('vuln' not in imported_functions)):
    with st.spinner("Scanning for vulnerabilities..."):
        result = monitor.execute_vuln_scan()
        st.session_state.vuln_result = result

st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ Dashboard Settings")
auto_refresh = st.sidebar.checkbox("🔄 Auto Refresh", value=True)
if auto_refresh:
    st.sidebar.info("Dashboard refreshing every 5 seconds")

# Manual agent testing section
st.sidebar.subheader("🧪 Manual Testing")
if st.sidebar.button("📝 Create Sample Log File"):
    with open("sample_log.txt", "w") as f:
        f.write("INFO: System startup at 2024-01-15 10:00:00\n")
        f.write("ERROR: Unauthorized access attempt from IP 192.168.1.100\n")
        f.write("WARNING: Suspicious executable detected: malware.exe\n")
        f.write("ALERT: Trojan.Win32.Generic found in C:/temp/\n")
        f.write("ERROR: SQL injection exploit attempt blocked\n")
        f.write("INFO: System scan completed successfully\n")
    st.sidebar.success("✅ Sample log file created!")

if st.sidebar.button("🔧 Test All Available Agents"):
    st.sidebar.info("Running all available agent tests...")
    if 'malware' in imported_functions:
        monitor.execute_malware_analysis()
    if 'nmap' in imported_functions:
        monitor.execute_network_scan()
    if 'threat' in imported_functions:
        monitor.execute_threat_intel()
    if 'vuln' in imported_functions:
        monitor.execute_vuln_scan()
    st.sidebar.success("✅ Agent tests completed!")

# Update system metrics
monitor.update_system_metrics()

# Key Metrics Row
st.subheader("📊 SECURITY OPERATIONS METRICS")
col1, col2, col3, col4 = st.columns(4)

total_tasks = sum(agent['tasks_completed'] for agent in monitor.agents.values())
total_threats = sum(agent.get('threats_found', 0) + agent.get('vulns_found', 0) + agent.get('threats_collected', 0) for agent in monitor.agents.values())
active_agents = sum(1 for agent in monitor.agents.values() if agent['status'] in ['scanning', 'active'])
avg_cpu = np.mean([agent['cpu_usage'] for agent in monitor.agents.values()])

with col1:
    st.markdown("""
    <div class="metric-cyber">
        <h3>🤖 ACTIVE AGENTS</h3>
        <h2>{}/{}</h2>
    </div>
    """.format(active_agents, len(monitor.agents)), unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="metric-cyber">
        <h3>📋 TASKS COMPLETED</h3>
        <h2>{}</h2>
    </div>
    """.format(total_tasks), unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="metric-cyber">
        <h3>🚨 THREATS DETECTED</h3>
        <h2>{}</h2>
    </div>
    """.format(total_threats), unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="metric-cyber">
        <h3>⚡ SYSTEM LOAD</h3>
        <h2>{:.1f}%</h2>
    </div>
    """.format(avg_cpu), unsafe_allow_html=True)

# System Alerts
if monitor.system_alerts:
    st.subheader("🚨 ACTIVE SECURITY ALERTS")
    for alert in monitor.system_alerts[-5:]:  # Show last 5 alerts
        st.markdown(f'<div class="threat-alert">{alert}</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="safe-status">✅ NO ACTIVE THREATS - SYSTEM SECURE</div>', unsafe_allow_html=True)

# Agent Status Cards
st.subheader("🤖 AGENT STATUS OVERVIEW")
cols = st.columns(2)

for idx, (agent_id, agent_data) in enumerate(monitor.agents.items()):
    with cols[idx % 2]:
        status_emoji = "🟢" if agent_data['status'] == 'scanning' else "🟡" if agent_data['status'] == 'idle' else "🔴"
        
        st.markdown(f"""
        <div class="agent-card">
            <h4>{status_emoji} {agent_data['name']}</h4>
            <p><strong>STATUS:</strong> <span class="status-{agent_data['status']}">{agent_data['status'].upper()}</span></p>
            <p><strong>CURRENT TASK:</strong> {agent_data['current_task']}</p>
            <p><strong>CPU:</strong> {agent_data['cpu_usage']:.1f}% | <strong>MEMORY:</strong> {agent_data['memory_usage']:.1f}%</p>
            <p><strong>TASKS COMPLETED:</strong> {agent_data['tasks_completed']}</p>
            <p><strong>LAST ACTIVITY:</strong> {agent_data['last_activity'].strftime('%H:%M:%S') if agent_data['last_activity'] else 'Never'}</p>
        </div>
        """, unsafe_allow_html=True)

# Performance Visualizations
st.subheader("📈 AGENT PERFORMANCE ANALYTICS")
col1, col2, col3 = st.columns(3)

with col1:
    # Agent CPU Usage
    agent_names = [agent['name'] for agent in monitor.agents.values()]
    cpu_values = [agent['cpu_usage'] for agent in monitor.agents.values()]
    
    fig_cpu = go.Figure(data=[
        go.Bar(x=agent_names, y=cpu_values, 
               marker_color=['#ff4444' if x > 70 else '#ffaa00' if x > 50 else '#00ff41' for x in cpu_values])
    ])
    fig_cpu.update_layout(
        title="Agent CPU Usage (%)",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='#00ff41',
        height=300
    )
    st.plotly_chart(fig_cpu, use_container_width=True)

with col2:
    # Tasks Distribution
    task_counts = [agent['tasks_completed'] for agent in monitor.agents.values()]
    
    fig_pie = px.pie(values=task_counts, names=agent_names, title="Task Distribution")
    fig_pie.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#00ff41',
        height=300
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with col3:
    # System Status Gauge
    system_health = 100 - (avg_cpu * 0.5 + total_threats * 10)
    system_health = max(0, min(100, system_health))
    
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = system_health,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "System Health Score"},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "#00ff41"},
            'steps': [
                {'range': [0, 50], 'color': "red"},
                {'range': [50, 80], 'color': "orange"},
                {'range': [80, 100], 'color': "green"}
            ]
        }
    ))
    fig_gauge.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#00ff41',
        height=300
    )
    st.plotly_chart(fig_gauge, use_container_width=True)

# Results Display
if 'malware_result' in st.session_state:
    st.subheader("🦠 Malware Analysis Results")
    for result in st.session_state.malware_result:
        if "No malware" in result:
            st.success(f"✅ {result}")
        else:
            st.error(f"🚨 {result}")

if 'scan_result' in st.session_state:
    st.subheader("🌐 Network Scan Results")
    st.code(st.session_state.scan_result, language="text")

if 'threat_result' in st.session_state:
    st.subheader("📡 Threat Intelligence Results")
    st.json(st.session_state.threat_result)

if 'vuln_result' in st.session_state:
    st.subheader("🔓 Vulnerability Scan Results")
    st.code(st.session_state.vuln_result, language="text")

# Activity Log
st.subheader("📋 REAL-TIME ACTIVITY LOG")
if monitor.activity_log:
    for activity in monitor.activity_log[:10]:  # Show last 10 activities
        status_emoji = "✅" if activity['status'] == 'success' else "🚨" if activity['status'] == 'alert' else "❌"
        st.markdown(f"""
        <div class="activity-log">
            {status_emoji} <strong>[{activity['timestamp']}]</strong> {activity['agent']}: {activity['activity']}
        </div>
        """, unsafe_allow_html=True)

# Auto-refresh
if auto_refresh:
    time.sleep(5)
    st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #00ff41; padding: 20px; font-family: monospace;'>
    <p>🔒 CYBERSECURITY COMMAND CENTER | AGENTS: {}/4 ONLINE | STATUS: {} | LAST UPDATE: {}</p>
</div>
""".format(
    sum(1 for agent in monitor.agents.values() if agent['status'] != 'error'),
    "🟢 OPERATIONAL" if total_threats == 0 else "🔴 THREATS DETECTED",
    datetime.now().strftime("%H:%M:%S")
), unsafe_allow_html=True)