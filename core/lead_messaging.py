"""Expert messaging helpers for WhatsApp leads.

Rule-based, human-reviewed templates: a varied day 2/5/10 follow-up
sequence, reply drafts in the lead's language/tone, objection handling
(price/trust/timing), qualify questions, and status suggestions. Nothing
here sends anything; drafts always need human approval first.
"""

from core.models import Lead

SERVICE_LABELS = {
    "whatsapp_automation": "WhatsApp automation",
    "website": "a proper website",
    "online_store": "an online store",
    "booking": "an online booking system",
    "social_media": "social media content",
    "crm_follow_up": "a CRM and follow-up system",
    "custom_software": "custom software",
    "tax_accountancy": "tax and accountancy support",
    "other": "a better online system",
}

STOP_PHRASES = [
    "stop", "unsubscribe", "opt out", "opt-out", "remove me", "don't message",
    "do not message", "band karo", "mat bhejo", "nahi chahiye", "no thanks",
    "not interested", "interested nahi", "nhi chahiye",
]
PRICE_PHRASES = ["price", "cost", "kitna", "charges", "rate", "expensive", "mehnga", "budget"]
TIMING_PHRASES = ["later", "busy", "baad", "next month", "agle", "time nahi", "abhi nahi"]
TRUST_PHRASES = ["proof", "trust", "scam", "fraud", "example", "sample", "previous work", "portfolio"]
INTEREST_PHRASES = ["details", "detail", "batao", "send", "interested", "yes", "haan", "ok", "theek", "call"]


def _is_roman_urdu(lead: Lead) -> bool:
    language = (lead.language or "").strip().lower()
    if language in {"roman urdu", "urdu", "hinglish", "roman-urdu"}:
        return True
    if language:
        return False
    return (lead.country or "").strip().lower() == "pakistan"


def default_followup_sequence(lead: Lead) -> dict:
    """Varied, non-spammy day 2/5/10 follow-ups personalized per lead."""
    business = lead.business_name.strip() or "your business"
    service = SERVICE_LABELS.get(lead.service_needed, "a better online system")
    problem = lead.problem.strip().rstrip(".")
    if _is_roman_urdu(lead):
        day2 = (
            f"Assalam o Alaikum, main ne {business} ke liye {service} ke baray mein "
            "message kiya tha. Kya aap 2 minute mein is ki details dekhna chahenge? "
            "Main ek chhota sa sample bana kar bhej sakta hoon, koi charges nahi."
        )
        day5 = (
            f"Ek quick baat: {business} ke customers aksar WhatsApp par hi sawal karte hain. "
            + (f"Abhi masla ye hai ke {problem[0].lower() + problem[1:]}. " if problem else "")
            + f"{service.capitalize()} se ye kaam automatic ho jata hai aur koi customer miss nahi hota. "
            "Agar chahein to main ek free demo dikha deta hoon."
        )
        day10 = (
            "Ye mera aakhri follow-up hai, main aap ko bar bar tang nahi karna chahta. "
            f"Agar kabhi {business} ke liye {service} ki zaroorat ho to bas is number par "
            "message kar dein. Shukriya aur best wishes."
        )
    else:
        day2 = (
            f"Hello, just following up on my note about {service} for {business}. "
            "Would a short 2-minute look at how it would work for you be useful? "
            "I can share a small free sample first, no commitment."
        )
        day5 = (
            f"One quick thought for {business}: "
            + (f"right now {problem[0].lower() + problem[1:]}. " if problem else "customers who message after hours often never get a reply. ")
            + f"With {service}, those enquiries get answered and followed up automatically, "
            "so fewer customers are lost. Happy to show a free demo if helpful."
        )
        day10 = (
            "This is my last follow-up, I do not want to keep bothering you. "
            f"If {business} ever needs {service}, just reply on this number and I will "
            "help. Thank you, and best wishes for the business."
        )
    return {
        "followup_day2_message": day2,
        "followup_day5_message": day5,
        "followup_day10_message": day10,
    }


def fill_default_followups(lead: Lead) -> None:
    defaults = default_followup_sequence(lead)
    for field, text in defaults.items():
        if not getattr(lead, field).strip():
            setattr(lead, field, text)


def suggest_status(incoming: str) -> str:
    """Suggest the next lead status from a reply. Human confirms it."""
    text = f" {(incoming or '').strip().lower()} "
    if any(phrase in text for phrase in STOP_PHRASES):
        return Lead.Status.OPTED_OUT
    if any(phrase in text for phrase in PRICE_PHRASES + TRUST_PHRASES):
        return Lead.Status.INTERESTED
    if any(phrase in text for phrase in TIMING_PHRASES):
        return Lead.Status.REPLIED
    if any(phrase in text for phrase in INTEREST_PHRASES):
        return Lead.Status.INTERESTED
    return Lead.Status.REPLIED


def detect_objection(incoming: str) -> str:
    text = (incoming or "").strip().lower()
    if any(phrase in text for phrase in PRICE_PHRASES):
        return "objection_price"
    if any(phrase in text for phrase in TRUST_PHRASES):
        return "objection_trust"
    if any(phrase in text for phrase in TIMING_PHRASES):
        return "objection_timing"
    return "reply"


def generate_reply_draft(lead: Lead, incoming: str, kind: str = "reply") -> dict:
    """Draft a reply in the lead's language/tone. Never sent automatically."""
    business = lead.business_name.strip() or "your business"
    service = SERVICE_LABELS.get(lead.service_needed, "a better online system")
    urdu = _is_roman_urdu(lead)
    suggested = suggest_status(incoming)

    if suggested == Lead.Status.OPTED_OUT:
        text = (
            "Bilkul theek hai, maazrat agar message se takleef hui. Main aap ko dobara "
            "message nahi karoon ga. Shukriya."
            if urdu else
            "Understood, sorry for the disturbance. I will not message you again. Thank you."
        )
        return {"draft_text": text, "suggested_status": suggested, "kind": kind}

    if urdu:
        templates = {
            "reply": (
                f"Shukriya reply ke liye. {business} ke liye {service} ka matlab hai ke "
                "customers ko foran jawab mile, bookings/orders miss na hon, aur aap ko har "
                "cheez ek jagah nazar aye. Kya main aap ko ek chhota sa free sample bana kar "
                "bhej doon taake aap khud dekh lein?"
            ),
            "objection_price": (
                "Price samajhna bilkul aap ka haq hai. Cost is par depend karti hai ke aap ko "
                "exactly kya chahiye, is liye main pehle free sample bana kar dikhata hoon, "
                "phir ek saaf si fixed price deta hoon, koi hidden charges nahi. Agar sample "
                "pasand na aye to koi payment nahi. Theek hai?"
            ),
            "objection_trust": (
                "Aap ka sawal bilkul jaiz hai. Main pehle free sample bana kar deta hoon, aap "
                "khud check kar lein, phir hi aage barhte hain. Mera kaam aur details aap "
                "muhammadabrar.com par bhi dekh sakte hain. Sample bana doon?"
            ),
            "objection_timing": (
                "Koi masla nahi, bilkul apne time par. Main bas ye note kar leta hoon. "
                "Kya main kuch din baad ek dafa yaad dila doon, ya aap khud message kar dein ge "
                "jab time ho?"
            ),
            "qualify": (
                "Behtar samajhne ke liye 2 sawal: pehla, abhi customers aap se sab se zyada "
                "kis cheez ke liye rabta karte hain aur kahan masla ata hai? Dusra, is kaam "
                "ke liye aap ka takreeban budget range kya hai taake main usi hisab se sahi "
                "option bata sakoon?"
            ),
        }
    else:
        templates = {
            "reply": (
                f"Thank you for replying. For {business}, {service} means customers get an "
                "instant reply, bookings and orders are not missed, and everything is visible "
                "in one place. Shall I make a small free sample so you can see exactly how "
                "it would look for you?"
            ),
            "objection_price": (
                "Fair question on price. The cost depends on exactly what you need, so I "
                "first build a free sample, then give one clear fixed price with no hidden "
                "charges. If you do not like the sample, you pay nothing. Shall I start "
                "with the sample?"
            ),
            "objection_trust": (
                "That is a fair concern. I build a free sample first so you can check the "
                "quality yourself before deciding anything. You can also see my work at "
                "muhammadabrar.com. Shall I prepare the sample?"
            ),
            "objection_timing": (
                "No problem at all, entirely at your pace. Shall I check back once in a few "
                "days, or would you prefer to message me when the time is right?"
            ),
            "qualify": (
                "Two quick questions so I suggest the right thing: first, what do customers "
                "contact you about most, and where does it break down today? Second, what "
                "budget range did you have in mind, so I match the option to it?"
            ),
        }
    return {
        "draft_text": templates.get(kind, templates["reply"]),
        "suggested_status": suggested,
        "kind": kind,
    }
