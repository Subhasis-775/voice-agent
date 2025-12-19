# Evaluation Transcript

Example interactions demonstrating voice-based scheme assistance in **Tamil** and **Hindi**.

## Tamil Examples

### Case 1: Successful Scheme Search (Tamil)
**User (Voice):** "அரசு திட்டங்கள் பற்றி சொல்லுங்கள்"
**Agent (Thinking):** Calls `search_schemes(query="அரசु திட்டங்கள்")`
**Agent (Voice):** Returns 3 schemes: PM-KISAN, PMAY, Ayushman Bharat with Tamil descriptions

### Case 2: Eligibility Check with Memory (Tamil)
**User (Voice):** "பிஎம் கிசான் திட்டம் பற்றி சொல்லுங்கள்"
**Agent (Thinking):** `search_schemes("கிசான்")` → Found PM-KISAN
**Agent (Voice):** Explains benefits in Tamil, asks about farmer status

**User (Voice):** "ஆம், நான் விவசாயி. 1 ஹெக்டேர் நிலம் உள்ளது"
**Agent (Thinking):** 
1. `update_user_profile('{"is_farmer": true, "land_hectares": 1.0}')`
2. `check_eligibility("pm_kisan", {...})`
**Agent (Voice):** "தகுதியானவர்! ஆதார், நில பதிவுகள் தேவை"

### Case 3: Failure Recovery (Tamil)
**User (Voice):** "தங்க திட்டம்?"
**Agent (Thinking):** `search_schemes("தங்கம்")` → No results
**Agent (Voice):** "மன்னிக்கவும், தங்கம் திட்டங்கள் இல்லை. வேறு உதவி?"

---

## Hindi Examples

### Case 4: Scheme Search (Hindi)
**User (Voice):** "आयुष्मान भारत के बारे में बताओ"
**Agent (Thinking):** `search_schemes("आयुष्मान भारत")`
**Agent (Voice):** "मैंने 3 योजनाएं पाईं:
1. आयुष्मान भारत - प्रधानमंत्री जन आरोग्य योजना
   विवरण: The world's largest health assurance scheme.
   लाभ: ₹5 लakh health cover per family..."

### Case 5: Multiple Schemes (Hindi)  
**User (Voice):** "भारत सरकार की योजनाओं के बारे में बताओ"
**Agent (Thinking):** `search_schemes("भारत सरकार योजनाओं")` → Matches all schemes
**Agent (Voice):** Lists PM-KISAN, PMAY, Ayushman Bharat with Hindi names and benefits

### Case 6: Language Switching
**User:** Switches language selector from Tamil → Hindi
**User (Voice):** "प्रधानमंत्री किसान योजना"
**Agent (Voice):** Responds in Hindi with scheme details
**Memory:** Previous Tamil conversation retained, language preference updated
