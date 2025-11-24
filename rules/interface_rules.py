"""
Interface Rules Module
Detects interface down events and link flaps.
"""

import re


class InterfaceRules:
    def __init__(self):
        self.patterns = {
            'link_down': re.compile(r'(Ethernet\d+|PortChannel\d+|eth\d+).*link.*down|operationally down', re.IGNORECASE),
            'link_up': re.compile(r'(Ethernet\d+|PortChannel\d+|eth\d+).*link.*up|operationally up', re.IGNORECASE),
            'admin_down': re.compile(r'(Ethernet\d+|PortChannel\d+).*administratively down', re.IGNORECASE),
            'error_disabled': re.compile(r'(Ethernet\d+).*error.*disabled|err-disabled', re.IGNORECASE),
            'crc_error': re.compile(r'(Ethernet\d+).*CRC.*error|FCS.*error', re.IGNORECASE),
            'speed_duplex': re.compile(r'(Ethernet\d+).*speed.*duplex.*mismatch', re.IGNORECASE)
        }
        self.flap_tracker = {}
    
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
    
    def detect_flaps(self, interface):
        """Track interface state changes to detect flapping."""
        if interface not in self.flap_tracker:
            self.flap_tracker[interface] = 0
        
        self.flap_tracker[interface] += 1
        
        if self.flap_tracker[interface] >= 3:
            return True
        return False
    
    def analyze(self, log_lines):
        """Analyze interface logs and return list of issues."""
        issues = []
        
        for line in log_lines:
            line = line.strip()
            if not line:
                continue
            
            timestamp = self.extract_timestamp(line)
            interface = self.extract_interface(line)
            
            if self.patterns['link_down'].search(line):
                if self.detect_flaps(interface):
                    issues.append({
                        'issue_type': 'Interface Link Flapping',
                        'timestamp': timestamp,
                        'interface': interface,
                        'severity': 'HIGH',
                        'troubleshooting': 'Check physical cable connection, verify SFP/transceiver compatibility, inspect for electromagnetic interference, check interface error counters'
                    })
                else:
                    issues.append({
                        'issue_type': 'Interface Link Down',
                        'timestamp': timestamp,
                        'interface': interface,
                        'severity': 'CRITICAL',
                        'troubleshooting': 'Verify physical cable connection, check remote device status, inspect SFP/transceiver module, review interface configuration'
                    })
            
            elif self.patterns['admin_down'].search(line):
                issues.append({
                    'issue_type': 'Interface Administratively Down',
                    'timestamp': timestamp,
                    'interface': interface,
                    'severity': 'MEDIUM',
                    'troubleshooting': 'Interface is manually disabled. Use "config interface startup <interface>" to enable if needed'
                })
            
            elif self.patterns['error_disabled'].search(line):
                issues.append({
                    'issue_type': 'Interface Error Disabled',
                    'timestamp': timestamp,
                    'interface': interface,
                    'severity': 'CRITICAL',
                    'troubleshooting': 'Check for port security violation, BPDU guard trigger, or UDLD failure. Review error cause and resolve before re-enabling interface'
                })
            
            elif self.patterns['crc_error'].search(line):
                issues.append({
                    'issue_type': 'Interface CRC/FCS Errors',
                    'timestamp': timestamp,
                    'interface': interface,
                    'severity': 'HIGH',
                    'troubleshooting': 'Replace faulty cable or SFP module, check for duplex mismatch, verify cable length is within spec, inspect for physical damage'
                })
            
            elif self.patterns['speed_duplex'].search(line):
                issues.append({
                    'issue_type': 'Speed/Duplex Mismatch',
                    'timestamp': timestamp,
                    'interface': interface,
                    'severity': 'MEDIUM',
                    'troubleshooting': 'Configure matching speed and duplex on both ends, or set both to auto-negotiation. Mismatches cause packet loss and errors'
                })
        
        return issues
