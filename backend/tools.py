from mock_db import SCHEMES
import json

def search_schemes(query: str):
    """Search for government schemes based on keywords in Tamil,Odia, Hindi or English."""
    # Normalize query: remove extra spaces, lowercase
    query = ' '.join(query.lower().split())
    print(f"DEBUG: Normalized query: '{query}'")
    
    # Extract meaningful keywords (words longer than 2 chars)
    query_words = [w for w in query.split() if len(w) > 2]
    print(f"DEBUG: Query words: {query_words}")
    
    results = []
    for scheme in SCHEMES:
        # Check if ANY query word appears in ANY scheme field
        match_found = False
        for word in query_words:
            scheme_text = (
                scheme["name"].lower() + " " +
                scheme["description"].lower() + " " +
                scheme["name_hindi"].lower() + " " +
                scheme.get("name_tamil", "").lower() + " " +
                scheme.get("benefits_hindi", "").lower() + " " +
                scheme.get("benefits", "").lower()
            )
            
            if word in scheme_text:
                match_found = True
                print(f"DEBUG: Word '{word}' matched in {scheme['name']}")
                break
        
        if match_found:
            results.append(scheme)
    
    print(f"DEBUG: Total results: {len(results)}")
    return json.dumps(results, ensure_ascii=False)

def check_eligibility(scheme_id: str, user_profile: dict):
    """
    Check if a user is eligible for a specific scheme.
    user_profile should contain basic details like 'land_owner', 'house_owner', 'income', etc.
    """
    scheme = next((s for s in SCHEMES if s["id"] == scheme_id), None)
    if not scheme:
        return "Scheme not found."
    
    # Mock eligibility logic
    if scheme_id == "pm_kisan":
        if user_profile.get("is_farmer") and user_profile.get("land_hectares", 0) <= 2:
            return "Eligible for PM-KISAN."
        else:
            return "Not eligible: Must be a farmer with <= 2 hectares of land."
            
    if scheme_id == "pm_awas":
        if not user_profile.get("owns_pucca_house"):
            return "Eligible for PMAY."
        else:
            return "Not eligible: You already own a pucca house."
            
    if scheme_id == "ayushman_bharat":
        if user_profile.get("low_income") or user_profile.get("vulnerable_group"):
            return "Eligible for Ayushman Bharat."
        else:
            return "Eligibility depends on SECC 2011 records. Based on provided data, hard to confirm."

    return "Additional details required to determine eligibility."

def update_user_profile(updates: str):
    """
    Update the user's information profile. 
    Provide a JSON string of keys and values to update (e.g. '{"is_farmer": true, "land_hectares": 1.5}').
    """
    try:
        data = json.loads(updates)
        return f"Profile updated with: {data}"
    except:
        return "Error updating profile. Please provide valid JSON."

tools = [search_schemes, check_eligibility, update_user_profile]
