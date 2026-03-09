import re
from typing import List, Tuple

def parse_time_string(time_str: str) -> Tuple[bool, List[str], str]:
    """
    Parses a string like "07:00 am ; 01:00 pm ; 09:00 pm"
    Returns (success, list_of_24h_times, error_message)
    """
    times = [t.strip().lower() for t in time_str.split(";")]
    parsed_times = []
    
    # Regex to match formats like "07:00 am", "7:00 am", "13:00"
    pattern = re.compile(r"^(\d{1,2}):(\d{2})\s*(am|pm)?$")
    
    for t in times:
        if not t:
            continue
        
        match = pattern.match(t)
        if not match:
            return False, [], f"Invalid time format: '{t}'. Please use 'hh:mm am/pm' format."
            
        hour_str, minute_str, am_pm = match.groups()
        hour = int(hour_str)
        minute = int(minute_str)
        
        if hour < 0 or hour > 23 or minute < 0 or minute > 59:
            return False, [], f"Invalid time values in '{t}'."
            
        if am_pm:
            if hour > 12:
                return False, [], f"Hour cannot be > 12 when using AM/PM in '{t}'."
            if am_pm == "pm" and hour != 12:
                hour += 12
            elif am_pm == "am" and hour == 12:
                hour = 0
                
        # Format as HH:MM 24hr string for internal storage
        parsed_times.append(f"{hour:02d}:{minute:02d}")
        
    if not parsed_times:
         return False, [], "No valid times provided."
         
    return True, parsed_times, ""
