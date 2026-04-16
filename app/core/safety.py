CRISIS_KEYWORDS = [
    "kill myself",
    "end my life",
    "no reason to live",
    "i want to die",
    "i don't want to wake up",
    "overdose",
    "take everything",
    "life no get meaning",
    "i tire of life",
    "make i just die"
]

def detect_crisis(text: str) -> bool:
    text_lower = text.lower()
    return any(kw in text_lower for kw in CRISIS_KEYWORDS)


def crisis_response(language="english") -> str:
    if language == "pidgin":
        return (
            "Dis na emergency o!!!"
            "\n"
            "Abeg, call our local BraveHeart emergency line now for dis number +234-704-291-4820 or di national number wey be 0800 800 2000.\n"
            "You no dey alone."
        )

    return (
        "This is an emergency!!! "
        "Please, call our local BraveHeart emergency line immediately at +234-704-291-4820 or the national number 0800 800 2000.\n"
        "You are not alone."
    )
