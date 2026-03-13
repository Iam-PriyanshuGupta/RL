def calculate_reward(glucose, insulin_dose, consecutive_lows=0, last_glucose=None):
    glucose_reward = 0.0
    trend_bonus = 0.0
    trend_penalty = 0.0
    insulin_penalty = 0.0
    """Enhanced reward function with strong hypoglycemia prevention"""
    target_min, target_max = 80, 180  # Slightly higher minimum to prevent lows
    warning_threshold = 70  # Mild hypoglycemia warning
    danger_threshold = 54  # Severe hypoglycemia danger
    
    # 1. Glucose level component (asymmetric rewards)
    if target_min <= glucose <= target_max:
        glucose_reward = 1.0  # Strong reward for target range
        consecutive_lows = 0
    elif warning_threshold <= glucose < target_min:
        glucose_reward = -1.0  # Mild penalty for approaching hypo
        consecutive_lows += 1
    elif danger_threshold <= glucose < warning_threshold:
        glucose_reward = -5.0  # Strong penalty for hypo
        consecutive_lows += 1
    elif glucose < danger_threshold:
        glucose_reward = -20.0  # Very strong penalty for severe hypo
        consecutive_lows += 1
    else:  # Hyperglycemia
        glucose_reward = -0.5 * (glucose - target_max) / 50  # Increasing penalty with higher glucose
        consecutive_lows = 0
        
    # # 2. Hypoglycemia risk penalty (increases with consecutive lows)
    if consecutive_lows > 0:
        glucose_reward -= 2 * consecutive_lows  # Compounding penalty
        
    # # 3. Insulin penalty (more severe when glucose is low or dropping)
    if glucose < target_min:
        insulin_penalty = -0.7 * insulin_dose  # Stronger penalty when low
    else:
        insulin_penalty = -0.1 * insulin_dose  # Normal penalty
        
    # 4. Trend bonus/penalty
    if last_glucose is not None:
        trend = glucose - last_glucose
        if glucose < target_min and trend < 0:  # Dropping while low
            trend_penalty = -2.0
        elif glucose < target_min and trend > 0:  # Improving while low
            trend_bonus = 1.0
        else:
            trend_penalty = 0
            trend_bonus = 0
    else:
        trend_penalty = 0
        trend_bonus = 0
        
    last_glucose = glucose
    
    return glucose_reward + insulin_penalty 
