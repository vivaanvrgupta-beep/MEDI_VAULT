import jellyfish

def calculate_match_score(record_a, record_b):
    """
    Blueprint logic: 
    - Phonetic Name (0.4)
    - Phonetic Surname (0.3)
    - Exact DOB (0.3)
    """
    score = 0.0
    
    # 1. Phonetic First Name (Soundex)
    if jellyfish.soundex(record_a['first_name']) == jellyfish.soundex(record_b['first_name']):
        score += 0.4
    
    # 2. Phonetic Last Name (NYSIIS)
    if jellyfish.nysiis(record_a['last_name']) == jellyfish.nysiis(record_b['last_name']):
        score += 0.3
        
    # 3. Exact DOB Match
    if record_a.get('dob') == record_b.get('dob'):
        score += 0.3
        
    return round(score, 2)

def run_entity_resolution(new_record, existing_db):
    """
    Filters database for matches. 
    Implements the Blueprint Decision Gate:
    > 0.85: Auto-merge
    0.60 - 0.85: Human-in-the-Loop
    """
    results = {"auto_merge": [], "human_review": [], "new_patient": True}
    
    for existing in existing_db:
        score = calculate_match_score(new_record, existing)
        
        if score >= 0.85:
            results["auto_merge"].append(existing)
            results["new_patient"] = False
        elif score >= 0.60:
            results["human_review"].append({"record": existing, "confidence": score})
            results["new_patient"] = False
            
    return results