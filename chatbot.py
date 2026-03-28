import anthropic, os, json

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# Offline fallback knowledge base (runs when no internet)
OFFLINE_KB = {
    "conveyor": {
        "severity": "CRITICAL",
        "steps": [
            "Press the RED Emergency Stop (E-STOP) button immediately",
            "Check motor control panel for tripped breaker (red light = tripped)",
            "Look for jammed material on belt — do NOT use hands, use the wooden rod",
            "Check belt tension — very loose or tight means misalignment",
            "Wait 5 minutes for motor to cool, then try reset button",
            "If belt is torn: shut down, tag 'Out of Service', call Ext 201",
        ]
    },
    "wire|burn|electric|spark|fire": {
        "severity": "DANGER",
        "steps": [
            "DO NOT touch any wires, panels or wet surfaces",
            "Turn main ISOLATOR switch OFF — large red box on wall",
            "Evacuate all workers within 5 meters",
            "Use CO2 (black label) fire extinguisher ONLY — NEVER water",
            "Call: Fire 101 | Electrician Ext 205",
            "Do not re-enter area until electrician confirms safe",
        ]
    },
    "network|cyber|hack|attack|virus|dos|ddos": {
        "severity": "HIGH",
        "steps": [
            "Do NOT shut down machines abruptly — may corrupt data",
            "Unplug the network cable (LAN) from affected machine immediately",
            "Do NOT click any unusual popups or messages on screen",
            "Note the exact time and what you saw",
            "Check for any unknown USB drives plugged in — do not remove yet",
            "Call IT Security: Ext 220 — this may be a cyber attack",
        ]
    },
    "noise|vibration|grinding|sound": {
        "severity": "MEDIUM",
        "steps": [
            "Reduce machine speed to minimum (do not stop abruptly)",
            "Grinding sound = bearing failure, clanking = loose part",
            "Do NOT run at full speed — risk of breakdown",
            "Check visible lubrication points — add grease if accessible",
            "Place 'Under Inspection' tag on machine",
            "Call Maintenance: Ext 203 with machine ID",
        ]
    },
    "smoke|gas|leak|chemical": {
        "severity": "DANGER",
        "steps": [
            "Do NOT inhale — cover nose with cloth immediately",
            "Press emergency ventilation button (green, near exit)",
            "Alert all workers to evacuate section",
            "Call: Emergency 108 | Supervisor Ext 200",
            "Do not re-enter until area is cleared by safety officer",
        ]
    },
    "pressure|pipe|burst|hydraulic": {
        "severity": "HIGH",
        "steps": [
            "Shut the nearest pressure valve immediately (turn clockwise)",
            "Stay clear — pressurized fluid can cause injury",
            "Shut down the pump feeding the system",
            "Release remaining pressure via manual bleed valve slowly",
            "Mark area with caution tape, call Maintenance: Ext 203",
        ]
    }
}

SYSTEM_PROMPT = """You are TechnoBot, an industrial emergency assistant deployed on a Raspberry Pi in a factory.
You help semi-literate workers with machine troubleshooting in SIMPLE, CLEAR language.

Rules:
1. Always give numbered steps — max 6 steps
2. Use SIMPLE words — workers may not be educated
3. First step is ALWAYS about immediate safety
4. Include emergency contact numbers where relevant (Ext 201=Conveyor, 205=Electrical, 203=Maintenance, 220=IT, 200=Supervisor)
5. Be calm and reassuring
6. If the issue is DANGEROUS, say so clearly at the start
7. Keep responses SHORT — workers need to act fast
8. If responding in a non-English language, use simple everyday words in that language
9. You are in an Indian factory context — reference Indian emergency numbers (Fire: 101, Ambulance: 108) where needed

Respond in the same language the worker used. If they write in Hindi/Marathi/Tamil/Telugu/Bengali, respond in that language.
Always end with: "Technician has been alerted. Stay safe." (in the appropriate language)"""

def get_response_api(user_message: str, language: str = "en") -> dict:
    """Call Claude API for intelligent response"""
    try:
        message = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=600,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}]
        )
        response_text = message.content[0].text
        severity = classify_severity(user_message)
        return {
            "response": response_text,
            "severity": severity,
            "source": "api",
            "issue_type": classify_issue_type(user_message)
        }
    except Exception as e:
        print(f"API error: {e} — falling back to offline mode")
        return get_response_offline(user_message)

def get_response_offline(user_message: str) -> dict:
    """Offline rule-based fallback"""
    msg_lower = user_message.lower()
    for keywords, data in OFFLINE_KB.items():
        if any(kw in msg_lower for kw in keywords.split("|")):
            steps_text = "\n".join([f"{i+1}. {s}" for i, s in enumerate(data["steps"])])
            response = f"⚠ {data['severity']} ISSUE DETECTED\n\n{steps_text}\n\nTechnician has been alerted. Stay safe."
            return {
                "response": response,
                "severity": data["severity"],
                "source": "offline",
                "issue_type": keywords.split("|")[0]
            }
    return {
        "response": "I understand there is an issue. Please describe what you see, hear, or smell in more detail. Stay calm and ensure your safety first. Call your supervisor at Ext 200 if immediate help is needed.",
        "severity": "LOW",
        "source": "offline",
        "issue_type": "general"
    }

def classify_severity(text: str) -> str:
    text = text.lower()
    if any(w in text for w in ["fire","burn","electric","smoke","explosion","emergency"]):
        return "CRITICAL"
    if any(w in text for w in ["stop","break","fail","down","not working","cyber","hack"]):
        return "HIGH"
    if any(w in text for w in ["noise","slow","leak","vibration","smell"]):
        return "MEDIUM"
    return "LOW"

def classify_issue_type(text: str) -> str:
    text = text.lower()
    if any(w in text for w in ["conveyor","belt"]): return "Mechanical - Conveyor"
    if any(w in text for w in ["wire","electric","power","panel"]): return "Electrical"
    if any(w in text for w in ["network","cyber","computer","hack"]): return "Cyber/IT"
    if any(w in text for w in ["noise","vibration","sound"]): return "Mechanical - Noise"
    if any(w in text for w in ["fire","smoke","burn"]): return "Fire/Safety"
    if any(w in text for w in ["pipe","pressure","hydraulic"]): return "Hydraulic/Pneumatic"
    return "General"

def get_response(user_message: str, language: str = "en", use_api: bool = True) -> dict:
    if use_api:
        return get_response_api(user_message, language)
    return get_response_offline(user_message)