"""
BGP Rules Module
Detects BGP neighbor down, flaps, and reset issues.
"""

import re
from datetime import datetime


class BGPRules:
    def __init__(self):
        self.patterns = {
            'neighbor_down': re.compile(r'BGP.*neighbor.*(\d+\.\d+\.\d+\.\d+).*down|state changed.*Established.*Idle', re.IGNORECASE),
            'neighbor_reset': re.compile(r'BGP.*neighbor.*(\d+\.\d+\.\d+\.\d+).*reset|connection reset', re.IGNORECASE),
            'flap': re.compile(r'BGP.*flap|neighbor.*flapping', re.IGNORECASE),
            'hold_timer': re.compile(r'hold.*timer.*expired|holdtime.*expired', re.IGNORECASE),
            'prefix_limit': re.compile(r'prefix.*limit.*exceeded|maximum.*prefix', re.IGNORECASE)
        }
    
    def extract_timestamp(self, line):
        """Extract timestamp from log line."""
        timestamp_patterns = [
            r'(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})',
            r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})',
            r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})'
        ]
        
        for pattern in timestamp_patterns:
            match = re.search(pattern, line)
            if match:
                return match.group(1)
        
        return None
    
    def extract_ip_address(self, line):
        """Extract IP address from log line."""
        match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
        if match:
            return match.group(1)
        return 'unknown'
    
    def analyze(self, log_lines):
        """Analyze BGP logs and return list of issues."""
        issues = []
        
        for line in log_lines:
            line = line.strip()
            if not line:
                continue
            
            timestamp = self.extract_timestamp(line)
            
            if self.patterns['neighbor_down'].search(line):
                issues.append({
                    'issue_type': 'BGP Neighbor Down',
                    'timestamp': timestamp,
                    'neighbor': self.extract_ip_address(line),
                    'severity': 'CRITICAL',
                    'troubleshooting': 'Check BGP neighbor connectivity, verify routing configuration, check interface status, review firewall rules for TCP port 179'
                })
            
            elif self.patterns['neighbor_reset'].search(line):
                issues.append({
                    'issue_type': 'BGP Connection Reset',
                    'timestamp': timestamp,
                    'neighbor': self.extract_ip_address(line),
                    'severity': 'HIGH',
                    'troubleshooting': 'Investigate network instability, check for interface flaps, verify MTU settings, review BGP timers configuration'
                })
            
            elif self.patterns['flap'].search(line):
                issues.append({
                    'issue_type': 'BGP Neighbor Flapping',
                    'timestamp': timestamp,
                    'neighbor': self.extract_ip_address(line),
                    'severity': 'HIGH',
                    'troubleshooting': 'Check physical link stability, verify BGP keepalive/holdtime timers, investigate route-flap dampening, check CPU utilization'
                })
            
            elif self.patterns['hold_timer'].search(line):
                issues.append({
                    'issue_type': 'BGP Hold Timer Expired',
                    'timestamp': timestamp,
                    'neighbor': self.extract_ip_address(line),
                    'severity': 'HIGH',
                    'troubleshooting': 'Verify network latency, check for packet loss, review keepalive/holdtime configuration, investigate CPU or memory issues'
                })
            
            elif self.patterns['prefix_limit'].search(line):
                issues.append({
                    'issue_type': 'BGP Prefix Limit Exceeded',
                    'timestamp': timestamp,
                    'neighbor': self.extract_ip_address(line),
                    'severity': 'MEDIUM',
                    'troubleshooting': 'Review BGP prefix limit configuration, verify expected route count from peer, check for route leaks, adjust maximum-prefix limit if needed'
                })
        
        return issues
