DEFAULT_SKILLS = [
    {
        "skill_id": "ai-automation",
        "title": "AI Automation",
        "subtitle": "Agentic Systems & LLM Orchestration",
        "icon": "smart_toy",
        "tags": ["LANGCHAIN", "GEMINI API"],
        "details": "Autonomous multi-agent loops, tool calling, intent classification, and structured schema generation.",
        "order": 0,
    },
    {
        "skill_id": "backend-eng",
        "title": "Backend Eng.",
        "subtitle": "Full-Stack Development",
        "icon": "dns",
        "tags": ["DJANGO", "NEXT.JS"],
        "details": "High-throughput async APIs, WebSocket concurrency, database architecture, and microservice orchestration.",
        "order": 1,
    },
    {
        "skill_id": "rag-vector",
        "title": "RAG & Vector",
        "subtitle": "Retrieval Systems & Embeddings",
        "icon": "manage_search",
        "tags": ["FAISS", "EMBEDDINGS"],
        "details": "Hybrid vector search, chunking strategies, metadata filtering, and re-ranking pipelines.",
        "order": 2,
    },
    {
        "skill_id": "api-llm",
        "title": "API & LLM",
        "subtitle": "Third-Party & Model APIs",
        "icon": "api",
        "tags": ["REST APIS", "OAUTH"],
        "details": "Secure OAuth2 integrations, rate-limiting handlers, token management, and multimodal streaming.",
        "order": 3,
    },
]

DEFAULT_EDUCATION = [
    {
        "period": "2022-2026",
        "institution": "Superior University Lahore",
        "degree": "BS Artificial Intelligence",
        "specialization": "Artificial Intelligence",
        "tags": ["Agentic AI", "Neural Networks", "ML Pipelines", "Deep Learning"],
        "description": "My degree focused on artificial intelligence. Machine learning, neural networks, and how AI agents are built and put to work in real systems.",
        "order": 0,
    },
]

# Honest counts only: projects and services actually shown on the site.
DEFAULT_HERO_METRICS = [
    {"value": "10", "label": "Projects on this site", "color": "", "order": 0},
    {"value": "8", "label": "Service areas", "color": "#4cd7f6", "order": 1},
]

DEFAULT_SOCIAL_LINKS = [
    {
        "platform": "email",
        "url": "mailto:contact@muhammadabrar.com",
        "label": "contact@muhammadabrar.com",
        "description": "Best for project details and anything you want in writing.",
        "order": 0,
    },
    {
        "platform": "linkedin",
        "url": "https://www.linkedin.com/in/muhammad-abrar-ai-dev",
        "label": "linkedin.com/in/muhammad-abrar-ai-dev",
        "description": "Connect with me on LinkedIn.",
        "order": 1,
    },
    {
        "platform": "github",
        "url": "https://github.com/coddermind",
        "label": "github.com/coddermind",
        "description": "Some of my code and the work behind this site.",
        "order": 2,
    },
]

DEFAULT_PROJECTS = [
    {
        "slug": "dental-billing-ai-agent",
        "title": "Dental Billing AI Agent",
        "year": 2026,
        "category": "AI Agents",
        "short_description": "A Django-based document intelligence system that reads dental billing documents, detects denied procedures automatically, and drafts professional appeal letters.",
        "full_description": "A Django-based document intelligence system that reads dental billing documents, EOPs, EOBs, pre-treatments, detects denied procedures automatically, and drafts professional appeal letters without human intervention.",
        "tags": ["DJANGO", "GEMINI API", "DOCUMENT AI"],
        "goal": "Dental offices spend countless manual hours reading dense, unstructured EOB and EOP documents. Identifying specific denied procedure codes, cross-referencing patient data, and manually writing customized appeal letters creates a massive administrative bottleneck.",
        "result": "I engineered a specialized AI pipeline that ingests raw documents, uses vision-language models to extract structured tabular data from messy PDFs, flags denials against a rules engine, and instructs an LLM to draft context-aware, medically relevant appeal letters.",
        "architecture": [],
        "pipeline_steps": [],
        "metrics": [],
        "order": 0,
    },
    {
        "slug": "voice-enabled-event-booking",
        "title": "Voice-Enabled Event Booking",
        "year": 2026,
        "category": "AI Agents",
        "short_description": "A Next.js and Django application that lets customers book events entirely through natural voice conversation, powered by the Gemini Live API.",
        "full_description": "Lets customers book events entirely through natural voice conversation, powered by the Gemini Live API with real-time bidirectional audio streaming over low-latency WebSockets.",
        "tags": ["NEXT.JS", "DJANGO", "WEBSOCKETS"],
        "goal": "Traditional event booking funnels suffer from high drop-off rates on mobile due to tedious multi-step form fields.",
        "result": "Created a fluid voice-first booking interface that streams audio packets directly to a backend orchestrator, dynamically resolves calendar availability via function calling.",
        "architecture": [],
        "pipeline_steps": [],
        "metrics": [],
        "order": 1,
    },
    {
        "slug": "ai-knowledge-base",
        "title": "AI Knowledge Base & Chatbot Platform",
        "year": 2026,
        "category": "AI Agents",
        "short_description": "A Django + Next.js platform that turns unstructured sources into a searchable knowledge base powering custom chatbots with FAISS-backed embeddings.",
        "full_description": "A platform that turns unstructured sources into a searchable knowledge base powering custom chatbots with FAISS-backed embeddings, hybrid vector search, and strict citation grounding.",
        "tags": ["DJANGO", "NEXT.JS", "LANGCHAIN", "FAISS"],
        "goal": "Enterprise documents remain siloed and difficult to query accurately without hallucinations or stale data leakage.",
        "result": "Architected an end-to-end RAG ecosystem featuring recursive chunking, dense vector indexing with FAISS, and an interactive web playground for custom multi-tenant chatbots.",
        "architecture": [],
        "pipeline_steps": [],
        "metrics": [],
        "order": 2,
    },
    {
        "slug": "wordpress-seo-content-automation",
        "title": "WordPress SEO & Content Automation",
        "year": 2025,
        "category": "Automation",
        "short_description": "Connects Google Keyword Planner API and WordPress REST API to identify gaps, rewrite content with AI, and sync it live.",
        "full_description": "An automated content intelligence engine connecting Google Keyword Planner API and WordPress REST API to identify search intent gaps, rewrite posts with AI, and sync them live.",
        "tags": ["DJANGO", "WORDPRESS API", "PYTHON"],
        "goal": "Maintaining thousands of SEO articles across multiple WordPress sites requires continuous keyword monitoring.",
        "result": "Built a scheduled Django worker that queries Search Console and Keyword Planner, detects decaying pages, generates structured schema & enriched content.",
        "architecture": [],
        "pipeline_steps": [],
        "metrics": [],
        "order": 3,
    },
    {
        "slug": "web-scraper-social-media-automation",
        "title": "Web Scraper & Social Media Automation",
        "year": 2025,
        "category": "Automation",
        "short_description": "A platform combining scraping, generative AI, and Graph API to turn raw search data into scheduled social content.",
        "full_description": "A high-performance pipeline combining Selenium headless scraping, generative AI multi-tone rewriting, and Meta Graph API to transform industry search data into scheduled multi-platform social campaigns.",
        "tags": ["SELENIUM", "GEMINI API", "FACEBOOK API"],
        "goal": "Brand managers struggle to stay on top of daily trending industry news and formulate timely, engaging posts.",
        "result": "Engineered an autonomous agent that monitors competitor sources, aggregates high-resonance topics, generates hook-driven social copy.",
        "architecture": [],
        "pipeline_steps": [],
        "metrics": [],
        "order": 4,
    },
    {
        "slug": "ai-operations-copilot",
        "title": "AI Operations Copilot",
        "year": 2026,
        "category": "Backend",
        "short_description": "A role-aware operations copilot embedded directly into a real oilfield fluid-hauling platform with multi-modal intent routing.",
        "full_description": "A role-aware operations copilot embedded directly into a real oilfield fluid-hauling platform with multi-modal intent routing, dispatch optimization, and safety compliance checks.",
        "tags": ["DJANGO", "OPENAI", "TOOL CALLING"],
        "goal": "Dispatchers and field operators handle high-pressure logistics with dozens of trucks and dynamic route changes.",
        "result": "Implemented an intelligent copilot that understands role permissions, queries live telemetry, and coordinates work orders via structured tool calls.",
        "architecture": [],
        "pipeline_steps": [],
        "metrics": [],
        "order": 5,
    },
    {
        "slug": "ai-seo-platform",
        "title": "AI SEO Platform",
        "year": 2026,
        "category": "Backend",
        "short_description": "A multi-tenant AI SEO operations platform unifying crawl, AI analysis, human review, and automated fix application.",
        "full_description": "A multi-tenant AI SEO operations platform unifying site crawl, AI analysis, human review, and automated fix application for high-volume Shopify e-commerce catalogs.",
        "tags": ["NUXT 4", "SHOPIFY API", "MULTI LLM"],
        "goal": "Large Shopify stores with 50,000+ SKU variants encounter frequent 404 links and duplicate meta descriptions.",
        "result": "Engineered an enterprise SEO co-pilot that continuously crawls catalogs, prioritizes high-revenue pages, generates fixes via multi-model ensemble.",
        "architecture": [],
        "pipeline_steps": [],
        "metrics": [],
        "order": 6,
    },
]


# Human-written copy overrides, shared with migration 0012.
from core.humanized_copy import EDUCATION_DESCRIPTION as _EDU_DESC
from core.humanized_copy import PROJECTS as _HUMANIZED_PROJECTS

for _item in DEFAULT_EDUCATION:
    _item["period"] = _item["period"].replace("\u2014", "-").replace("\u2013", "-")
    _item["description"] = _EDU_DESC

_SLUG_ALIASES = {
    "voice-enabled-event-booking": "voice-enabled-event-booking-system",
    "ai-knowledge-base": "ai-knowledge-base-chatbot-platform",
}

for _project in DEFAULT_PROJECTS:
    _copy = _HUMANIZED_PROJECTS.get(_SLUG_ALIASES.get(_project["slug"], _project["slug"]))
    if _copy:
        _project.update(_copy)
