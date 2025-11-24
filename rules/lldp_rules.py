"""
LLDP Rules Module
Detects missing LLDP neighbors and timeout issues.
"""

import re


class LLDPRules:
    def __init__(self):
        self.patterns = {
            'neighbor_timeout': re.compile(r'LLDP.*neighbor.*timeout|LLDP.*neighbor.*removed|neighbor.*aged out', re.IGNORECASE),
            'neighbor_lost': re.compile(r'LLDP.*neighbor.*lost|neighbor.*disappeared', re.IGNORECASE),
            'tlv_error': re.compile(r'LLDP.*TLV.*error|malformed.*LLDP', re.IGNORECASE),
            'disabled': re.compile(r'LLDP.*disabled|LLDP.*shutdown', re.IGNORECASE)
        }
        self.neighbor_tracker = {}
    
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
    
    def extract_interface(self, line):
        """Extract interface name from log line."""
        match = re.search(r'(Ethernet\d+|PortChannel\d+|eth\d+)', line, re.IGNORECASE)
        if match:
            return match.group(1)
        return 'unknown'
    
    def extract_neighbor(self, line):
        """Extract neighbor device name or identifier from log line."""
        match = re.search(r'neighbor.*[:\s]([A-Za-z0-9\-._]+)', line, re.IGNORECASE)
        if match:
            return match.group(1)
        return 'unknown'
    
    def analyze(self, log_lines):
        """Analyze LLDP logs and return list of issues."""
        issues = []
        
        for line in log_lines:
            line = line.strip()
            if not line:
                continue
            
            timestamp = self.extract_timestamp(line)
            interface = self.extract_interface(line)
            neighbor = self.extract_neighbor(line)
            
            if self.patterns['neighbor_timeout'].search(line):
                key = f"{interface}:{neighbor}"
                if key not in self.neighbor_tracker:
                    self.neighbor_tracker[key] = 0
                self.neighbor_tracker[key] += 1
                
                if self.neighbor_tracker[key] >= 2:
                    severity = 'HIGH'
                    troubleshooting = 'Repeated LLDP neighbor loss detected. Check physical connection, verify LLDP is enabled on neighbor device, investigate network instability'
                else:
                    severity = 'MEDIUM'
                    troubleshooting = 'LLDP neighbor not responding. Verify neighbor device is operational, check if LLDP is enabled on remote interface, inspect physical connectivity'
                
                issues.append({
                    'issue_type': 'LLDP Neighbor Timeout',
                    'timestamp': timestamp,
                    'interface': interface,
                    'neighbor': neighbor,
                    'severity': severity,
                    'troubleshooting': troubleshooting
                })
            
            elif self.patterns['neighbor_lost'].search(line):
                issues.append({
                    'issue_type': 'LLDP Neighbor Lost',
                    'timestamp': timestamp,
                    'interface': interface,
                    'neighbor': neighbor,
                    'severity': 'HIGH',
                    'troubleshooting': 'LLDP neighbor has disappeared. Check if neighbor device is powered on, verify physical cable connection, check for interface shutdown'
                })
            
            elif self.patterns['tlv_error'].search(line):
                issues.append({
                    'issue_type': 'LLDP TLV Error',
                    'timestamp': timestamp,
                    'interface': interface,
                    'severity': 'LOW',
                    'troubleshooting': 'LLDP packet format error detected. May indicate version mismatch or non-standard LLDP implementation on neighbor device'
                })
            
            elif self.patterns['disabled'].search(line):
                issues.append({
                    'issue_type': 'LLDP Disabled',
                    'timestamp': timestamp,
                    'interface': interface,
                    'severity': 'LOW',
                    'troubleshooting': 'LLDP is disabled on interface. Enable using "config lldp enable" if neighbor discovery is required'
                })
        
        return issues
