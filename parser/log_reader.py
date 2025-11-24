"""
Log Reader Module
Reads SONiC log files line by line from the logs directory.
"""

from pathlib import Path


class LogReader:
    def __init__(self, logs_dir):
        self.logs_dir = Path(logs_dir)
        self.log_files = {
            'syslog': 'syslog',
            'bgpd': 'bgpd.log',
            'lldp': 'lldp.log',
            'teamd': 'teamd.log'
        }
    
    def read_log_file(self, filename):
        """Read a single log file and return lines as a list."""
        filepath = self.logs_dir / filename
        lines = []
        
        if not filepath.exists():
            return lines
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"Warning: Could not read {filename}: {e}")
        
        return lines
    
    def read_all_logs(self):
        """Read all log files and return a dictionary with log data."""
        log_data = {}
        
        for log_type, filename in self.log_files.items():
            log_data[log_type] = self.read_log_file(filename)
        
        return log_data
