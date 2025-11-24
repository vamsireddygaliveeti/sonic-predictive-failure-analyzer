"""
Teamd Rules Module
Detects LAG (Link Aggregation Group) port mismatch and member down issues.
"""

import re


class TeamdRules:
    def __init__(self):
        self.patterns = {
            'member_down': re.compile(r'(PortChannel\d+).*member.*(Ethernet\d+).*down|port.*removed', re.IGNORECASE),
            'member_added': re.compile(r'(PortChannel\d+).*member.*(Ethernet\d+).*added|port.*added', re.IGNORECASE),
            'lacp_timeout': re.compile(r'LACP.*timeout|LACP.*expired', re.IGNORECASE),
            'port_mismatch': re.compile(r'LAG.*mismatch|member.*configuration.*mismatch|speed.*mismatch', re.IGNORECASE),
            'insufficient_members': re.compile(r'minimum.*links|insufficient.*members', re.IGNORECASE),
            'portchannel_down': re.compile(r'(PortChannel\d+).*down|LAG.*down', re.IGNORECASE)
        }
        self.lag_tracker = {}
    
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
    
    def extract_portchannel(self, line):
        """Extract PortChannel name from log line."""
        match = re.search(r'(PortChannel\d+)', line, re.IGNORECASE)
        if match:
            return match.group(1)
        return 'unknown'
    
    def extract_member_interface(self, line):
        """Extract member interface from log line."""
        match = re.search(r'member.*(Ethernet\d+)', line, re.IGNORECASE)
        if match:
            return match.group(1)
        return 'unknown'
    
    def analyze(self, log_lines):
        """Analyze teamd logs and return list of issues."""
        issues = []
        
        for line in log_lines:
            line = line.strip()
            if not line:
                continue
            
            timestamp = self.extract_timestamp(line)
            portchannel = self.extract_portchannel(line)
            member_interface = self.extract_member_interface(line)
            
            if self.patterns['member_down'].search(line):
                issues.append({
                    'issue_type': 'LAG Member Port Down',
                    'timestamp': timestamp,
                    'interface': portchannel,
                    'member': member_interface,
                    'severity': 'HIGH',
                    'troubleshooting': f'Member port {member_interface} is down in {portchannel}. Check physical connection, verify member interface status, review LACP configuration'
                })
            
            elif self.patterns['lacp_timeout'].search(line):
                issues.append({
                    'issue_type': 'LACP Timeout',
                    'timestamp': timestamp,
                    'interface': portchannel,
                    'member': member_interface,
                    'severity': 'HIGH',
                    'troubleshooting': 'LACP packets not received from peer. Verify LACP is enabled on both sides, check network connectivity, review LACP timeout settings'
                })
            
            elif self.patterns['port_mismatch'].search(line):
                issues.append({
                    'issue_type': 'LAG Port Configuration Mismatch',
                    'timestamp': timestamp,
                    'interface': portchannel,
                    'severity': 'CRITICAL',
                    'troubleshooting': 'LAG member ports have mismatched configuration. Ensure all members have same speed, duplex, MTU, and VLAN settings'
                })
            
            elif self.patterns['insufficient_members'].search(line):
                issues.append({
                    'issue_type': 'LAG Insufficient Active Members',
                    'timestamp': timestamp,
                    'interface': portchannel,
                    'severity': 'CRITICAL',
                    'troubleshooting': 'Number of active LAG members below minimum threshold. Check member interface status, verify LACP negotiation, review minimum-links configuration'
                })
            
            elif self.patterns['portchannel_down'].search(line):
                issues.append({
                    'issue_type': 'PortChannel Down',
                    'timestamp': timestamp,
                    'interface': portchannel,
                    'severity': 'CRITICAL',
                    'troubleshooting': f'{portchannel} is operationally down. Verify at least one member port is up and active, check LACP status, review configuration'
                })
        
        return issues
