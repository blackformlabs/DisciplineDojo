from typing import Tuple

JJ_RANKS = [
    (0, "Beginner Sorcerer"),
    (20, "Grade 4 Sorcerer"),
    (40, "Grade 3 Sorcerer"),
    (80, "Grade 2 Sorcerer"),
    (150, "Grade 1 Sorcerer"),
    (300, "Special Grade Sorcerer"),
    (500, "Domain Master")
]

def calculate_level_and_progress(credits: int) -> Tuple[str, str, bool, str]:
    """
    Calculates the current rank, progress bar, whether a level up occurred, 
    and the rank name, based on total credits.
    Returns: (current_rank_name, progress_bar_str, is_level_up, previous_rank)
    """
    current_rank = JJ_RANKS[0][1]
    next_threshold = JJ_RANKS[1][0]
    prev_threshold = JJ_RANKS[0][0]
    
    for i in range(len(JJ_RANKS)):
        threshold, rank_name = JJ_RANKS[i]
        if credits >= threshold:
            current_rank = rank_name
            prev_threshold = threshold
            if i + 1 < len(JJ_RANKS):
                next_threshold = JJ_RANKS[i+1][0]
            else:
                next_threshold = None # Max level
        else:
            break
            
    # Calculate Progress bar
    if next_threshold:
        progress_range = next_threshold - prev_threshold
        current_progress = credits - prev_threshold
        percentage = min(100, max(0, int((current_progress / progress_range) * 100)))
        
        filled_blocks = int(percentage / 10)
        empty_blocks = 10 - filled_blocks
        
        progress_bar = f"{'█' * filled_blocks}{'░' * empty_blocks} {percentage}%"
    else:
        progress_bar = "██████████ 100% (MAX)"
        
    return current_rank, progress_bar
