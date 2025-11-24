#!/usr/bin/env python3
"""
SONiC Predictive Failure Analyzer & Troubleshooting Engine
Main orchestrator that coordinates log parsing, rule analysis, and report generation.
"""

import os
from pathlib import Path
from datetime import datetime
from parser.log_reader import LogReader
from rules.bgp_rules import BGPRules
from rules.interface_rules import InterfaceRules
from rules.lldp_rules import LLDPRules
from rules.teamd_rules import TeamdRules
from reports.report_writer import ReportWriter


def main():
    print("SONiC Predictive Failure Analyzer & Troubleshooting Engine")
    print("=" * 60)
    
    logs_dir = Path("logs")
    reports_dir = Path("reports")
    
    if not logs_dir.exists():
        print(f"Error: {logs_dir} directory not found. Creating it...")
        logs_dir.mkdir(parents=True, exist_ok=True)
        print("Please place your SONiC log files in the 'logs' directory.")
        return
    
    reports_dir.mkdir(parents=True, exist_ok=True)
    
    log_reader = LogReader(logs_dir)
    
    print("\n[1/4] Reading log files...")
    log_data = log_reader.read_all_logs()
    
    if not any(log_data.values()):
        print("No log data found. Please add log files to the 'logs' directory.")
        return
    
    print(f"  - syslog: {len(log_data.get('syslog', []))} lines")
    print(f"  - bgpd.log: {len(log_data.get('bgpd', []))} lines")
    print(f"  - lldp.log: {len(log_data.get('lldp', []))} lines")
    print(f"  - teamd.log: {len(log_data.get('teamd', []))} lines")
    
    print("\n[2/4] Analyzing logs with rule engine...")
    all_issues = []
    
    bgp_analyzer = BGPRules()
    bgp_issues = bgp_analyzer.analyze(log_data.get('bgpd', []))
    all_issues.extend(bgp_issues)
    print(f"  - BGP issues found: {len(bgp_issues)}")
    
    interface_analyzer = InterfaceRules()
    interface_issues = interface_analyzer.analyze(log_data.get('syslog', []))
    all_issues.extend(interface_issues)
    print(f"  - Interface issues found: {len(interface_issues)}")
    
    lldp_analyzer = LLDPRules()
    lldp_issues = lldp_analyzer.analyze(log_data.get('lldp', []))
    all_issues.extend(lldp_issues)
    print(f"  - LLDP issues found: {len(lldp_issues)}")
    
    teamd_analyzer = TeamdRules()
    teamd_issues = teamd_analyzer.analyze(log_data.get('teamd', []))
    all_issues.extend(teamd_issues)
    print(f"  - LAG/Teamd issues found: {len(teamd_issues)}")
    
    print(f"\n[3/4] Total issues detected: {len(all_issues)}")
    
    print("\n[4/4] Generating reports...")
    report_writer = ReportWriter(reports_dir)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    html_report = reports_dir / f"report_{timestamp}.html"
    txt_report = reports_dir / f"report_{timestamp}.txt"
    
    report_writer.write_html_report(all_issues, html_report)
    report_writer.write_text_report(all_issues, txt_report)
    
    print(f"  - HTML report: {html_report}")
    print(f"  - Text report: {txt_report}")
    
    print("\n" + "=" * 60)
    print("Analysis complete!")
    
    if all_issues:
        critical_count = sum(1 for issue in all_issues if issue['severity'] == 'CRITICAL')
        high_count = sum(1 for issue in all_issues if issue['severity'] == 'HIGH')
        print(f"\nSummary: {critical_count} CRITICAL, {high_count} HIGH priority issues detected.")
    else:
        print("\nNo issues detected. System appears healthy.")


if __name__ == "__main__":
    main()
