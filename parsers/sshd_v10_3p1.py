import re
from datetime import datetime, timezone

def parse(raw_log_text: str, imported_by_username: str) -> list[dict]:
    """
    Parses raw sshd syslog text and returns a list of dictionaries 
    mapped to the SQLAlchemy Log schema.
    """
    
    # Regex to match standard syslog format: Month Day Time Hostname Service[PID]: Message
    syslog_pattern = re.compile(
        r'^(?:\\s*)?'                         # Ignore source tags if present
        r'(?P<month>[A-Z][a-z]{2})\s+(?P<day>\d+)\s+(?P<time>\d{2}:\d{2}:\d{2})\s+'
        r'(?P<hostname>\S+)\s+(?P<service>[^\[:]+)(?:\[(?P<pid>\d+)\])?:\s+(?P<message>.*)$'
    )
    
    # Regex to extract SSH authentication details for metadata
    auth_pattern = re.compile(r'Accepted \w+ for (?P<user>\S+) from (?P<ip>\S+) port (?P<port>\d+)')
    
    parsed_logs = []
    
    # Syslog doesn't include the year, so we default to the current year
    current_year = datetime.now(timezone.utc).year
    
    for line in raw_log_text.strip().split('\n'):
        line = line.strip()
        
        # Skip empty lines or system boot boundary markers
        if not line or '-- Boot' in line:
            continue
            
        match = syslog_pattern.match(line)
        if match:
            data = match.groupdict()
            
            # 1. Parse Datetime (created_at)
            date_str = f"{current_year} {data['month']} {data['day']} {data['time']}"
            created_at = datetime.strptime(date_str, "%Y %b %d %H:%M:%S").replace(tzinfo=timezone.utc)
            
            # 2. Determine Log Level (level)
            # Since standard syslog doesn't explicitly state INFO/ERROR, we infer it from the message
            level = "INFO"
            lower_msg = data['message'].lower()
            if "failed" in lower_msg or "error" in lower_msg:
                level = "ERROR"
            elif "terminating" in lower_msg:
                level = "WARNING"
            
            # 3. Extract Metadata (log_metadata)
            metadata = {}
            if data['pid']:
                metadata['pid'] = int(data['pid'])
            metadata['hostname'] = data['hostname']
            
            # Check if it's a login event to grab extra metadata
            auth_match = auth_pattern.search(data['message'])
            if auth_match:
                # Adds user, ip, and port to metadata
                metadata.update(auth_match.groupdict())
            
            # 4. Map to Schema Dictionary
            log_entry = {
                "created_at": created_at,
                "level": level,
                "service_name": data['service'],
                "message": data['message'],
                "log_metadata": metadata,
                "imported_by": imported_by_username
            }
            
            parsed_logs.append(log_entry)

        else:
            # Handle the malformed line
            print(f"[WARNING] Could not parse line: {line}")
            
    return parsed_logs