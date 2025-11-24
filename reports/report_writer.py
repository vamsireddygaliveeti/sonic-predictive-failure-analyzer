"""
Report Writer Module
Generates text and HTML reports of detected issues.
"""

from datetime import datetime
from pathlib import Path


class ReportWriter:
    def __init__(self, reports_dir):
        self.reports_dir = Path(reports_dir)
    
    def write_text_report(self, issues, output_file):
        """Write a plain text report."""
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("SONiC Predictive Failure Analyzer & Troubleshooting Engine\n")
            f.write("=" * 80 + "\n")
            f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Issues Detected: {len(issues)}\n")
            f.write("=" * 80 + "\n\n")
            
            if not issues:
                f.write("No issues detected. System appears healthy.\n")
                return
            
            severity_order = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
            issues_by_severity = {sev: [] for sev in severity_order}
            
            for issue in issues:
                severity = issue.get('severity', 'LOW')
                issues_by_severity[severity].append(issue)
            
            for severity in severity_order:
                severity_issues = issues_by_severity[severity]
                if not severity_issues:
                    continue
                
                f.write(f"\n{'=' * 80}\n")
                f.write(f"{severity} SEVERITY ISSUES ({len(severity_issues)})\n")
                f.write(f"{'=' * 80}\n\n")
                
                for idx, issue in enumerate(severity_issues, 1):
                    f.write(f"[{idx}] {issue['issue_type']}\n")
                    f.write("-" * 80 + "\n")
                    
                    if issue.get('timestamp'):
                        f.write(f"Timestamp: {issue['timestamp']}\n")
                    
                    if issue.get('interface'):
                        f.write(f"Interface: {issue['interface']}\n")
                    
                    if issue.get('neighbor'):
                        f.write(f"Neighbor: {issue['neighbor']}\n")
                    
                    if issue.get('member'):
                        f.write(f"Member: {issue['member']}\n")
                    
                    f.write(f"Severity: {issue['severity']}\n")
                    f.write(f"\nTroubleshooting:\n{issue['troubleshooting']}\n")
                    f.write("\n" + "-" * 80 + "\n\n")
        
        print(f"Text report written to: {output_file}")
    
    def write_html_report(self, issues, output_file):
        """Write an HTML report with styling."""
        severity_colors = {
            'CRITICAL': '#dc3545',
            'HIGH': '#fd7e14',
            'MEDIUM': '#ffc107',
            'LOW': '#28a745'
        }
        
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SONiC Predictive Failure Analysis Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f5f5f5;
            padding: 20px;
            line-height: 1.6;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            margin-bottom: 10px;
            border-bottom: 3px solid #0066cc;
            padding-bottom: 10px;
        }}
        .header {{
            margin-bottom: 30px;
        }}
        .meta-info {{
            color: #666;
            font-size: 14px;
            margin-top: 10px;
        }}
        .summary {{
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 30px;
            border-left: 4px solid #0066cc;
        }}
        .summary h2 {{
            font-size: 18px;
            margin-bottom: 10px;
            color: #333;
        }}
        .severity-section {{
            margin-bottom: 30px;
        }}
        .severity-header {{
            padding: 10px 15px;
            margin-bottom: 15px;
            border-radius: 5px;
            color: white;
            font-weight: bold;
            font-size: 18px;
        }}
        .issue-card {{
            background-color: #fff;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 20px;
            margin-bottom: 15px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }}
        .issue-card:hover {{
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            transition: box-shadow 0.3s;
        }}
        .issue-title {{
            font-size: 16px;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }}
        .issue-details {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 10px;
            margin-bottom: 15px;
            padding: 10px;
            background-color: #f8f9fa;
            border-radius: 3px;
        }}
        .detail-item {{
            font-size: 14px;
        }}
        .detail-label {{
            font-weight: bold;
            color: #555;
        }}
        .detail-value {{
            color: #333;
            font-family: monospace;
        }}
        .troubleshooting {{
            background-color: #e7f3ff;
            padding: 15px;
            border-left: 4px solid #0066cc;
            border-radius: 3px;
            margin-top: 10px;
        }}
        .troubleshooting-label {{
            font-weight: bold;
            color: #0066cc;
            margin-bottom: 5px;
        }}
        .troubleshooting-text {{
            color: #333;
            font-size: 14px;
        }}
        .no-issues {{
            text-align: center;
            padding: 40px;
            color: #28a745;
            font-size: 18px;
            background-color: #d4edda;
            border-radius: 5px;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            text-align: center;
            color: #666;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>SONiC Predictive Failure Analyzer & Troubleshooting Engine</h1>
            <div class="meta-info">
                Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </div>
        </div>
        
        <div class="summary">
            <h2>Summary</h2>
            <p>Total Issues Detected: <strong>{len(issues)}</strong></p>
"""
        
        if issues:
            severity_order = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
            severity_counts = {sev: sum(1 for issue in issues if issue['severity'] == sev) for sev in severity_order}
            
            html_content += "<p>"
            for sev in severity_order:
                if severity_counts[sev] > 0:
                    html_content += f'<span style="color: {severity_colors[sev]}; font-weight: bold;">{sev}: {severity_counts[sev]}</span> &nbsp; '
            html_content += "</p>"
        
        html_content += """
        </div>
"""
        
        if not issues:
            html_content += """
        <div class="no-issues">
            No issues detected. System appears healthy.
        </div>
"""
        else:
            severity_order = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
            issues_by_severity = {sev: [] for sev in severity_order}
            
            for issue in issues:
                severity = issue.get('severity', 'LOW')
                issues_by_severity[severity].append(issue)
            
            for severity in severity_order:
                severity_issues = issues_by_severity[severity]
                if not severity_issues:
                    continue
                
                html_content += f"""
        <div class="severity-section">
            <div class="severity-header" style="background-color: {severity_colors[severity]};">
                {severity} SEVERITY ISSUES ({len(severity_issues)})
            </div>
"""
                
                for issue in severity_issues:
                    html_content += """
            <div class="issue-card">
                <div class="issue-title">"""
                    html_content += issue['issue_type']
                    html_content += """</div>
                <div class="issue-details">
"""
                    
                    if issue.get('timestamp'):
                        html_content += f"""
                    <div class="detail-item">
                        <span class="detail-label">Timestamp:</span>
                        <span class="detail-value">{issue['timestamp']}</span>
                    </div>
"""
                    
                    if issue.get('interface'):
                        html_content += f"""
                    <div class="detail-item">
                        <span class="detail-label">Interface:</span>
                        <span class="detail-value">{issue['interface']}</span>
                    </div>
"""
                    
                    if issue.get('neighbor'):
                        html_content += f"""
                    <div class="detail-item">
                        <span class="detail-label">Neighbor:</span>
                        <span class="detail-value">{issue['neighbor']}</span>
                    </div>
"""
                    
                    if issue.get('member'):
                        html_content += f"""
                    <div class="detail-item">
                        <span class="detail-label">Member:</span>
                        <span class="detail-value">{issue['member']}</span>
                    </div>
"""
                    
                    html_content += f"""
                    <div class="detail-item">
                        <span class="detail-label">Severity:</span>
                        <span class="detail-value" style="color: {severity_colors[severity]}; font-weight: bold;">{issue['severity']}</span>
                    </div>
                </div>
                <div class="troubleshooting">
                    <div class="troubleshooting-label">Troubleshooting Steps:</div>
                    <div class="troubleshooting-text">{issue['troubleshooting']}</div>
                </div>
            </div>
"""
                
                html_content += """
        </div>
"""
        
        html_content += """
        <div class="footer">
            Generated by SONiC Predictive Failure Analyzer | Rule-Based Analysis Engine
        </div>
    </div>
</body>
</html>
"""
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"HTML report written to: {output_file}")
