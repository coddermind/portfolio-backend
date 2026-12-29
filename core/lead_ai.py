"""AI writing agent for WhatsApp leads.

Provider and model are configured in the admin dashboard (key encrypted,
masked). Environment variables are bootstrap fallback. If no provider is
available the honest template fallback is used and labelled as fallback in
the approval queue and audit record. Nothing here sends a message.
"""

import json
import os
import urllib.error
import urllib.request

from core.lead_messaging import SERVICE_LABELS, default_followup_sequence, detect_objection, generate_reply_draft
from core.models import Lead, LeadAIMessage, LeadSettings

DEFAULT_MODELS = {
    "openai": "gpt-4.1-mini",
    "gemini": "gemini-2.5-flash",
    "openai_compatible": "",
    "template": "",
}


def ai_config() -> dict:
    try:
        saved = LeadSettings.load()
        provider = (saved.ai_provider or "").strip().lower()
        model = (saved.ai_model or "").strip()
        base_url = (saved.ai_base_url or "").strip().rstrip("/")
        key = saved.get_ai_api_key()
        source = "dashboard" if key else "none"
    except Exception:
        provider = model = base_url = key = ""
        source = "none"
    provider = provider or os.getenv("AI_PROVIDER", "").strip().lower()
    if not key:
        if provider == "gemini":
            key = os.getenv("GEMINI_API_KEY", "") or os.getenv("GOOGLE_API_KEY", "")
        elif provider in {"openai", "openai_compatible", ""}:
            key = os.getenv("OPENAI_API_KEY", "")
            provider = provider or "openai"
        if key:
            source = "environment"
    provider = provider or "openai"
    model = model or os.getenv("AI_MODEL", "").strip() or DEFAULT_MODELS.get(provider, "")
    base_url = base_url or os.getenv("AI_BASE_URL", "").strip().rstrip("/")
    return {
        "provider": provider, "model": model, "base_url": base_url,
        "api_key": key, "key_source": source,
        "configured": bool(key and model and provider != "template"),
    }


def ai_summary() -> dict:
    cfg = ai_config()
    return {
        "provider": cfg["provider"], "model": cfg["model"], "base_url": cfg["base_url"],
        "configured": cfg["configured"], "api_key_set": bool(cfg["api_key"]),
        "api_key_masked": "********" if cfg["api_key"] else "",
        "key_source": cfg["key_source"],
        "fallback_active": not cfg["configured"],
    }


def build_prompt(lead: Lead, kind: str, incoming: str = "") -> str:
    service = SERVICE_LABELS.get(lead.service_needed, "a better online system")
    facts = {
        "business": lead.business_name, "country": lead.country, "city": lead.city,
        "industry": lead.niche, "website": lead.website, "rating": str(lead.rating or ""),
        "reviews": lead.reviews, "problem_found": lead.problem,
        "service_needed": service, "service_tags": lead.service_tags,
        "service_angle": lead.service_angle, "pay_potential": lead.pay_potential,
        "language": lead.language or "English", "campaign": lead.campaign,
        "notes": lead.notes, "prior_system_message": lead.last_outbound_message or lead.first_message,
        "followup_step_already_sent": lead.followup_step,
        "incoming_reply": incoming,
    }
    if kind == "first":
        task = (
            "Write the first WhatsApp outreach message. Think from the owner side: name the exact "
            "problem found, the loss it causes, the fix we provide, and one easy next step. Offer a "
            "small free sample or short demo, mention reasonable price without inventing a number, "
            "put muhammadabrar.com on its own line, end with one question and a short STOP opt-out line."
        )
    elif kind.startswith("followup"):
        day = kind.replace("followup_day", "")
        task = (
            f"Write follow-up day {day}. They received our prior system message and did not reply. "
            "Do not repeat it. Add one new useful angle about their problem, keep it shorter than the "
            "first message, one question, no pressure. Day 10 must clearly be the last follow-up."
        )
    else:
        task = (
            "Write a reply to the incoming message in the client language and tone. Answer their point, "
            "handle price, trust or timing concerns honestly, and move to one clear next step. Never "
            "invent prices, results, clients or guarantees."
        )
    return (
        "You are Muhammad Abrar's WhatsApp client-hunting agent. Write like a real human, simplest "
        "English unless the lead language says Roman Urdu. Short paragraphs. No em dashes. No fake "
        "claims. No generic copy-paste. 70 to 130 words for first message, shorter for follow-up/reply. "
        "Return only the WhatsApp message text.\n\n"
        f"Task: {task}\n\nLead facts (JSON):\n{json.dumps(facts, ensure_ascii=False, indent=2)}"
    )


def _fallback_output(lead: Lead, kind: str, incoming: str = "") -> str:
    service = SERVICE_LABELS.get(lead.service_needed, "a better online system")
    if kind == "first":
        problem = (lead.problem or "customers can be missed when replies are slow").strip().rstrip(".")
        place = ", ".join(x for x in [lead.city, lead.country] if x)
        return (
            f"Hello {lead.business_name}, I looked at your business"
            f"{' in ' + place if place else ''} and noticed this: {problem}. "
            f"That can quietly lose customers who were ready to buy. We can set up {service} "
            "for you end to end, so enquiries get answered fast and followed up properly. "
            "I can first make a small free sample for your business at a reasonable price if you like it.\n"
            "muhammadabrar.com\n"
            "Shall I make the sample for you? Reply STOP if you do not want messages."
        )
    if kind.startswith("followup"):
        sequence = default_followup_sequence(lead)
        field = {
            "followup_day2": "followup_day2_message",
            "followup_day5": "followup_day5_message",
            "followup_day10": "followup_day10_message",
        }[kind]
        return sequence[field]
    return generate_reply_draft(lead, incoming, detect_objection(incoming))["draft_text"]


def _post_json(url, payload, headers, timeout=30):
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json", **headers},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"AI provider returned HTTP {exc.code}: {body}") from exc
    except Exception as exc:
        raise RuntimeError(f"Could not reach AI provider: {exc}") from exc


def _call_provider(cfg: dict, prompt: str) -> str:
    provider, model, key = cfg["provider"], cfg["model"], cfg["api_key"]
    if provider == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        data = _post_json(url, {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.7, "maxOutputTokens": 500},
        }, {"x-goog-api-key": key})
        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        return "".join(str(part.get("text") or "") for part in parts)
    base = cfg["base_url"] or "https://api.openai.com/v1"
    if not base.endswith("/v1") and provider == "openai_compatible" and "/chat/completions" not in base:
        # Accept either a host root or a full OpenAI-style base URL.
        pass
    url = base if base.endswith("/chat/completions") else base + "/chat/completions"
    data = _post_json(url, {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7, "max_tokens": 500,
    }, {"Authorization": f"Bearer {key}"})
    return str(data.get("choices", [{}])[0].get("message", {}).get("content") or "")


def _clean_output(text: str) -> str:
    text = str(text or "").strip().strip("`").strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in {'"', "'"}:
        text = text[1:-1].strip()
    return text.replace("—", "-").replace("–", "-")[:1600].strip()


def generate_ai_message(lead: Lead, kind: str, user=None, incoming: str = "") -> LeadAIMessage:
    prompt = build_prompt(lead, kind, incoming)
    cfg = ai_config()
    output, source, error = "", LeadAIMessage.Source.FALLBACK, ""
    if cfg["configured"]:
        try:
            output = _clean_output(_call_provider(cfg, prompt))
            if len(output) < 30:
                raise RuntimeError("AI provider returned an empty or too short message.")
            source = LeadAIMessage.Source.AI
        except Exception as exc:
            error = str(exc)[:1000]
            output = ""
    else:
        error = "AI provider is not configured in the dashboard. Template fallback used."
    if not output:
        output = _clean_output(_fallback_output(lead, kind, incoming))
        source = LeadAIMessage.Source.FALLBACK
    return LeadAIMessage.objects.create(
        lead=lead, kind=kind, provider=cfg["provider"] if source == "ai" else "template",
        model=cfg["model"] if source == "ai" else "", source=source,
        prompt=prompt, output=output, error=error, created_by=user,
    )
