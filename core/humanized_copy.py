"""Humanized public copy. Single source for seed defaults and the
0012 data migration, so fresh installs and the live database match."""


SERVICES = {
    "social-media-marketing-automation": {
        "title": "Social Media Marketing, Automated",
        "tagline": "Your pages keep posting, replying and reporting, even when nobody on your team has time for marketing.",
        "description": (
            "Most businesses know they should post regularly. Then a busy week happens, the page goes quiet, "
            "and comments sit unanswered. Hiring someone just for social media is expensive, and doing it yourself "
            "usually means it happens last, if it happens at all.\n\n"
            "I build a marketing system around your business. You give it your website, it learns what you sell, "
            "who you sell to and how you talk, and you confirm what it understood. From there it plans content around "
            "your goal, whether that is leads, bookings or sales, writes the posts, and lines them up for Facebook, "
            "Instagram and LinkedIn. You approve before anything goes out. One click, or you tweak the wording first.\n\n"
            "After publishing, common comments and messages get answered for you. Price, timings, how to book, that "
            "sort of thing. Anything tricky gets flagged for a person instead of guessed at. And once a week you get "
            "a simple report: what people reacted to, what brought enquiries, and what the system will do more of next.\n\n"
            "I have already built this for international clients, so this is not an experiment. It is a working system "
            "I can set up around your business, your pages and your tone."
        ),
        "cta_text": "Tell me about your pages and what you sell",
        "deliverables": [
            ("A system that knows your business", "It reads your website and builds a knowledge base about your services, prices and customers. You check it and correct anything before it writes a word."),
            ("A content plan with a point", "Posts planned around what you actually want. More bookings, more enquiries, more sales. Not random quotes to fill the feed."),
            ("Posts written and ready to approve", "Captions and creatives prepared for each platform. You approve, edit or reject. Nothing publishes behind your back."),
            ("Publishing and replies handled", "Posts go out on schedule to Facebook, Instagram and LinkedIn. Common questions get auto replies, and anything sensitive waits for you."),
            ("A weekly report you can read", "Reactions, comments, reach and enquiries in one place, plus what the system learned and will change next week."),
        ],
        "process_steps": [
            ("Give it your website", "The system reads your site and drafts what it learned about your business. You confirm or fix it."),
            ("Set the goal and the tone", "Leads, bookings or sales, and how formal or friendly your posts should sound."),
            ("Approve the first batch", "You see the plan and the first posts before anything is scheduled. We adjust until it sounds like you."),
            ("Let it run, check the report", "Publishing and replies happen on their own. You review the weekly report and approve the next batch in minutes."),
        ],
        "use_cases": [
            ("A page that went quiet months ago", "Regular posting again, without adding marketing to anyone's job description."),
            ("Enquiries sitting in comments", "Price and booking questions answered quickly, day or night, with a human stepping in when it matters."),
            ("More than one business or brand", "Each business gets its own agent, knowledge and campaigns. Nothing gets mixed up between them."),
        ],
        "faqs": [
            ("Will it post without asking me?", "Not unless you want it to. The default is that you approve posts before they go out. Once you trust the output, you can loosen that. Your call, not mine."),
            ("What if it replies to a customer wrongly?", "Auto replies only cover the common, safe questions, using information you confirmed. Anything unusual, negative or sensitive gets flagged for a person. It does not guess with your customers."),
            ("Which platforms does it cover?", "Facebook, Instagram and LinkedIn are the usual ones, including scheduled publishing and engagement tracking. If your customers are somewhere else, tell me and I will check what their API allows."),
            ("Do I need a marketing team as well?", "No. That is rather the point. You approve posts and read a short weekly report. The planning, writing, scheduling and routine replies are handled by the system."),
        ],
        "media": [
            ("A short animated walkthrough of the marketing system. Your website goes in, posts get planned and approved, publishing and replies run on their own, and a weekly report shows what is working.", "Animated demo of a social media marketing automation system"),
        ],
    },
    "ai-automation": {
        "title": "Workflow Automation",
        "tagline": "The copy-paste work your team does every day, done by a system instead.",
        "description": (
            "A lot of teams lose hours moving data between tools by hand. Exporting a CSV here, "
            "updating a spreadsheet there, checking three dashboards to find out where something stands. "
            "It works, until someone is on leave or a file changes shape.\n\n"
            "I build automations on top of the tools you already use. Scheduled jobs, webhook flows, "
            "document intake. Where a person should still approve something before it goes out, "
            "that step stays in. You just stop doing the boring parts around it.\n\n"
            "What you get is a pipeline you can actually run and watch. If an API is down or an input "
            "comes in messy, it tells you instead of failing quietly overnight."
        ),
        "cta_text": "Tell me which workflow you want off your plate",
        "deliverables": [
            ("A map of the current process", "How the work happens today, which tools are involved, and where a person still needs to sign off."),
            ("The automation itself", "A scheduled or event-driven pipeline that moves the data and kicks off the next step."),
            ("Retries and error alerts", "When a job fails, you see it clearly. Nothing dies silently at 2am."),
            ("Handover notes", "How to run it, what to keep an eye on, and how to change a template or a destination later."),
        ],
        "process_steps": [
            ("Walk through the real process", "We start with how your team does it today. The tools, the odd edge cases, who owns each step."),
            ("Agree what done looks like", "And what should happen when an input is incomplete, because that will happen."),
            ("Build it against the live APIs", "The real systems, with logging, so you can see every run."),
            ("Run it together first", "You watch it work on real data before I hand it over with notes."),
        ],
        "use_cases": [
            ("Intake that used to sit in an inbox", "Forms, documents and leads land in a proper queue instead of someone's email."),
            ("Status updates without the spreadsheet", "Changes flow from the source into Slack, email or a dashboard on their own."),
            ("Publishing without copy-paste", "Approved content goes to WordPress, your CMS or social accounts without a manual hop in between."),
        ],
        "faqs": [
            ("Which tools do you build automations in?", "Whatever fits the job and what you already run. Simple visual flows are fine in a workflow tool like n8n. If it needs a real data model, permissions or a long-running worker, custom code is the better home, in your stack or one we pick together. I don't push a favourite tool."),
            ("What if one of our tools has a flaky API?", "Then we build expecting that. Retries, safe re-runs that don't create duplicates, and somewhere to inspect the runs that failed. I won't pretend every vendor API is reliable."),
            ("Will this replace my team?", "No. The point is taking the repetitive steps off people so they can handle exceptions and make decisions. Fully unattended sending only happens if you explicitly ask for it."),
        ],
        "media": [
            ("A trigger starts an AI agent, it calls your tools and APIs, and the result lands in your CRM. A person can approve before anything goes out.", "Explainer video of an automation running from a trigger through an AI agent into a CRM"),
            ("PDFs and scans go in, clean fields come out. Anything that looks off gets flagged, then the data exports to CSV, Excel, a database or an API.", "Explainer video of documents being read and checked automatically"),
        ],
    },
    "ai-agents": {
        "title": "AI Agents for Daily Operations",
        "tagline": "Agents that use your APIs, respect who is asking, and check with you before creating anything.",
        "description": (
            "A chatbot that only talks is a demo. It gets useful when it can actually do things: "
            "book something, draft a record, update a status. Using the same APIs your staff already use.\n\n"
            "That's how I build them. The model picks an action, your backend runs it, and anything "
            "hard to undo waits for a person to confirm first. The conversation keeps its place too, "
            "so a booking that takes five messages doesn't reset halfway through.\n\n"
            "Most of my portfolio is this kind of work. Operations copilots, document agents, that sort of thing. "
            "Permissions are checked in the backend, so a driver or a customer can never trigger an admin action "
            "just by asking nicely."
        ),
        "cta_text": "Tell me the job you want an agent to do",
        "deliverables": [
            ("A fixed set of actions", "Everything the agent can do is a real API call with inputs you can audit afterwards."),
            ("Permissions tied to the user", "What the agent can see and do depends on who is signed in. Not on what the prompt says."),
            ("Confirm before it writes", "Creates and updates show you a draft first when the action is hard to undo."),
            ("A chat window where it fits", "Inside your admin, on a customer page, or as a small embed. Whatever suits your product."),
        ],
        "process_steps": [
            ("List the actions that matter", "Look up, draft, create, assign. We write down the verbs and who is allowed to use each one."),
            ("Connect it to your backend", "Each action hits a real endpoint with the user's own credentials where we can manage it."),
            ("Tune how it routes requests", "Common jobs take a fast, predictable path. The messy ones get the slower, smarter route."),
            ("Test it as every role", "We log in as admin, staff and a restricted user, and try to break the boundaries on purpose."),
        ],
        "use_cases": [
            ("An assistant for your own team", "Staff ask what's open for a customer and get an answer from live data, not from a wiki page."),
            ("Bookings drafted in chat", "The agent fills in the details, a person confirms, then it hits the database."),
            ("Documents turned into actions", "A PDF or email comes in. A structured record, a draft letter or a task list comes out."),
        ],
        "faqs": [
            ("Can the agent send email or WhatsApp on its own?", "It can if you want that. By default a person approves before anything leaves the building. Auto-sending without a check is your call to make, not a default I'd ship."),
            ("Which model do you use?", "Whatever fits the job and your budget. OpenAI, Gemini or another provider, all behind one interface so you're not locked to a single vendor."),
            ("Will it invent a booking that doesn't exist?", "The model can still make things up in words. But writes go through your API and your validation, and the confirm step means a bad draft never becomes a real record."),
        ],
        "media": [
            ("PDFs and scans go in, clean fields come out. Anything that looks off gets flagged, then the data exports to CSV, Excel, a database or an API.", "Explainer video of documents being read and checked automatically"),
        ],
    },
    "rag-ai-chatbots": {
        "title": "Chatbots That Answer From Your Documents",
        "tagline": "Answers pulled from your own files and pages, with the source shown.",
        "description": (
            "Generic chatbots guess, and they guess confidently. A retrieval setup works differently. "
            "It looks up the passages from your own material first, then writes the answer from those.\n\n"
            "I build these around your existing site or tools, with embeddings doing the lookup. "
            "Files, web pages and transcripts go in, get indexed, and the chat shows citations so people "
            "can check where an answer came from. Background jobs handle re-crawling and retries, so one "
            "bad PDF doesn't take the whole index down.\n\n"
            "If you need separate bots for separate clients, or a private version for your team, that's fine. "
            "What I won't promise is zero wrong answers. Retrieval cuts them down a lot. It doesn't make "
            "a language model all-knowing."
        ),
        "cta_text": "Show me the documents the bot should know",
        "deliverables": [
            ("Getting your content in", "Files, site pages and YouTube transcripts if you have them, all into a searchable index."),
            ("Search plus answers", "Hybrid search over your content, then a chat response, streamed or plain."),
            ("Replies that show their source", "Every answer points back to the passage or page it came from."),
            ("An admin for sources", "Add, refresh or remove documents yourself. No redeploy needed."),
        ],
        "process_steps": [
            ("Go through your content", "What should the bot know, what must it never see, and how often does it change?"),
            ("Index it properly", "Chunk size, metadata and the embedding model all depend on what your content actually looks like."),
            ("Test with real questions", "The ones your team actually asks. Not a demo question picked to look good."),
            ("Put the chat where people are", "A dashboard or an embed on your site, with basic stats on what people asked."),
        ],
        "use_cases": [
            ("A knowledge bot for your team", "Policies, runbooks and product docs in one place instead of a buried shared drive."),
            ("Help for your support team", "Draft answers pulled from your help centre, with the source attached for a quick check."),
            ("Questions answered on your site", "A public chat that stays inside the pages you chose to index. Nothing beyond that."),
        ],
        "faqs": [
            ("Can it read our private Google Drive or Notion?", "If there's an API and you grant access, yes. I won't scrape a logged-in product against its terms. We use the official export or API route."),
            ("Do you train a custom model on our data?", "Usually not. Your content stays in an index and gets looked up when someone asks. Fine-tuning is a heavier project and only worth it when retrieval genuinely can't cover the gap."),
            ("What happens when a document changes?", "That source gets re-indexed on refresh or on a schedule. Stale content is the usual reason these bots start answering wrong, which is why the refresh button is part of the build."),
        ],
        "media": [
            ("Your documents get indexed, matching passages get pulled up, and answers come with citations. No source, no answer. It can live on your website or in Slack.", "Explainer video of a chatbot answering from documents with citations"),
        ],
    },
    "api-integrations": {
        "title": "API Integrations",
        "tagline": "Your tools kept in sync, with retries handled, so nobody has to babysit the connection.",
        "description": (
            "The hard part of integrations is rarely the first successful request. It's the token that "
            "expires on a Friday, the webhook that fires twice, the rate limit you hit at the worst "
            "moment, and two systems that disagree about what an ID means.\n\n"
            "I connect third-party APIs to whatever you already run, or build the backend layer if there isn't one yet. "
            "OAuth2, signed webhooks, background workers, and a clear mapping between your records and "
            "theirs. That covers AI providers, WordPress, Shopify, Google APIs, email and SMS providers, "
            "and Meta's social APIs. The same families you'll see in my projects.\n\n"
            "You should be able to see the last successful sync, the last error, and replay a failed "
            "event yourself. Without me logging into your server."
        ),
        "cta_text": "Tell me the two systems that should talk",
        "deliverables": [
            ("A proper authenticated connection", "OAuth or API keys with token refresh handled. Not a key pasted into a spreadsheet."),
            ("Sync and webhook workers", "Events coming in and updates going out, built so retries don't create duplicates."),
            ("A written field mapping", "How your objects line up with theirs, including the awkward optional fields."),
            ("Failures you can see", "Logs or an admin list of failed payloads that you can inspect and retry."),
        ],
        "process_steps": [
            ("Read the real API docs", "Scopes, rate limits, sandbox versus live, and whether their webhooks can be trusted."),
            ("Agree what things mean", "What counts as a customer or an order on both sides, before any code gets written."),
            ("Build and test in the sandbox", "Duplicate events, expired tokens, half-empty payloads. Tested, not hoped for."),
            ("Go live with a pause button", "A way to stop the worker if the vendor has a bad day."),
        ],
        "use_cases": [
            ("Keeping a store or CMS in sync", "WordPress or Shopify content and catalog updates without copy-paste."),
            ("Email and WhatsApp wired in", "Providers connected to your own data, with replies threaded back where they belong."),
            ("Swapping AI providers later", "One internal interface, so changing model providers doesn't mean rewriting the product."),
        ],
        "faqs": [
            ("The vendor has no API. Can you scrape it?", "Scraping is a last resort and it breaks. If the tool matters to your business, we push for an API or an export. I'll say no to scraping a logged-in product that forbids it."),
            ("Do you need our production credentials on day one?", "No. Sandbox or a restricted key first. Production credentials stay in your environment or a secret manager, not in my notes."),
            ("What if the vendor changes their payload?", "The worker should fail loudly on fields it doesn't recognise, not quietly write garbage. Versioning and a dead-letter view are part of doing this properly."),
        ],
        "media": [
            ("APIs, database, admin panel, tests, and a clean handover at the end, built on the stack that fits your business.", "Explainer video of a custom software system build"),
        ],
    },
    "custom-software-backend-systems": {
        "title": "Custom Software and Backend Systems",
        "tagline": "The system behind your business. APIs, admin panels and data you can trust, on your stack or the right one.",
        "description": (
            "Your website or app is only as trustworthy as what sits behind it. Orders, bookings, "
            "customers, payments, staff permissions. When that layer is a pile of spreadsheets and "
            "serverless functions, everything on top of it wobbles.\n\n"
            "I build custom software and backend systems: data models, APIs, admin panels your team "
            "can actually use, background jobs, file storage and integrations. And I am not tied to "
            "one stack. I work in Python with Django, PHP with Laravel, and Node where it fits, with "
            "React, Vue, Next.js or Nuxt on the front. If you already run one of these, I build in "
            "yours. If you are starting fresh, we pick based on your team, your hosting and what the "
            "system has to do, not on my favourite tool.\n\n"
            "This is the layer under almost every project on this site. Marketplaces, ordering systems, "
            "marketing automation, internal tools. I care about the boring parts that keep products "
            "alive. Migrations that run cleanly. Permissions that hold. Error messages that make "
            "sense. Backups that exist before you need them.\n\n"
            "Already have something half-built, a prototype, or a system another developer left behind? "
            "I can take it over, stabilise it and keep building. A rewrite is the last resort, not the "
            "opening pitch."
        ),
        "cta_text": "Describe the system your business runs on today",
        "deliverables": [
            ("Data models that match your business", "Tables for orders, bookings, customers and payments that talk the way your team talks, with migrations that run cleanly on deploy."),
            ("An API everything can rely on", "Auth, permissions and endpoints that behave the same way every time, for your website, app or partners."),
            ("An admin panel your team can use", "Filters, search, inline editing and uploads. Not a raw dump of database tables."),
            ("Background jobs and integrations", "Email, WhatsApp, payments, reports and syncs running on schedule, with failures you can see and retry."),
            ("A deploy you can repeat", "Config from environment variables, migrations on deploy, health checks and backups. Works on your server or your cloud."),
        ],
        "process_steps": [
            ("Agree on the resources", "What is a user, an order, a booking in your world, and who may read or change each part?"),
            ("Schema first", "Models and migrations before a tangle of one-off screens."),
            ("Build in slices you can see", "Working pieces early, tested as each role that will use them."),
            ("Production basics", "HTTPS, backups, monitoring and a health endpoint, before real customers depend on it."),
        ],
        "use_cases": [
            ("Software you charge customers for", "Accounts per customer or team, plans, subscriptions, billing and your own super-admin."),
            ("An internal system for your operations", "Customers, jobs, staff roles and dashboards in one place instead of five spreadsheets."),
            ("Rebuilding a fragile prototype", "The no-code or notebook setup that now needs real auth, files, payments and a database."),
        ],
        "faqs": [
            ("Which stack will you build in?", "Yours, if you have one. I work across Python and Django, Laravel and PHP, and Node, with React or Vue frontends. Starting fresh, we choose on your team, hosting and budget. I will explain the trade-offs plainly instead of pushing one tool."),
            ("Can you work on our existing system?", "Yes. I would rather extend a healthy codebase than rewrite it. Taking over and stabilising what you have is normal work for me. A rewrite only comes up if the current system cannot be made safe, and you will see why."),
            ("Do you also build the website or app on top?", "Yes, the full system is the point. Storefront or platform, admin panel, payments and automation, one person answerable for all of it."),
            ("Will you look after it after launch?", "Launch includes a working deploy, backups and monitoring. Ongoing support is a separate conversation, and I will not pretend unlimited operations work is included in a build quote. I also will not disappear on deploy day."),
        ],
        "media": [
            ("A custom system being built and handed over. APIs, database, admin panel, tests, and a clean launch at the end, on the stack that fits the business.", "Explainer video of a custom software and backend system build"),
        ],
    },
    "websites-web-platforms": {
        "title": "Websites and Web Platforms",
        "tagline": "Websites, marketplaces, booking systems and dashboards, built on the stack that fits your business.",
        "description": (
            "Some sites just need to look sharp and load fast. Others have real work to do. Vendors "
            "signing up, customers booking, staff logging in, payments moving. The mistake is forcing "
            "both kinds onto the same tool.\n\n"
            "I build websites and web platforms on whatever fits. WordPress when you want to edit "
            "everything yourself and move fast. Custom code with modern frameworks like React, Vue, "
            "Next.js or Nuxt when the site is really a product, with accounts, dashboards and logic "
            "behind it. Already have a site? I can take it over, fix what is slow or broken, and "
            "extend it, instead of selling you a rebuild you did not ask for.\n\n"
            "Content you should be able to edit stays editable in an admin panel. Forms actually send. "
            "Pages load what is published, not last month's version. And the boring states get built "
            "too: empty, loading, unpublished and not found, not just the happy screenshot.\n\n"
            "One honest note. I am not a brand studio. If you need an illustration system and a design "
            "rulebook, hire that separately. If you need a site or platform that ships, works on phones, "
            "and does not need a developer for every typo, that is this."
        ),
        "cta_text": "Tell me what your site has to do, not just how it should look",
        "deliverables": [
            ("The pages and screens themselves", "Home, services, listings, dashboards, whatever is in scope, properly routed and working on phones."),
            ("Accounts and roles where needed", "Vendor, customer and staff logins, each seeing only what they should."),
            ("Booking, search and payments", "The flows that make it a platform rather than a brochure, wired to real data and real payment providers."),
            ("Content you can edit yourself", "Text, images and listings managed from an admin panel. No deploy for a typo."),
            ("A production launch", "Metadata, speed checks, environment config and a deploy path on your host, with a preview setup for changes."),
        ],
        "process_steps": [
            ("Sitemap and the real jobs", "Which pages, which users, and what each of them has to get done. That decides WordPress versus custom, not fashion."),
            ("Build against real data", "Real listings, real bookings, real API responses. No mock data that drifts away from reality."),
            ("The states people skip", "Empty, loading, unpublished, failed payment and 404, all handled before launch."),
            ("Launch checks", "Phone widths, metadata, forms, speed, and a pass over everything a visitor can click."),
        ],
        "use_cases": [
            ("A marketplace or booking site", "Vendors join, customers search and book, payments and commissions handled, and you stay in control from one admin."),
            ("A business site that has to convert", "Services, proof and enquiry forms on WordPress or custom code, fast enough that visitors stay."),
            ("A dashboard for your product or team", "Logged-in screens on top of your data. Queues, reports, chat, content tools."),
        ],
        "faqs": [
            ("WordPress or custom code, which do you recommend?", "Whichever your business can run. WordPress is great for content sites you edit often. Custom code earns its keep when there are accounts, bookings, payments or rules a plugin cannot express. I work in both and will tell you which fits, even when the answer is the cheaper one."),
            ("Can you take over our existing site?", "Yes, that is common. I audit what is there, fix speed and breakage first, then extend it. A rebuild only comes up if the current site cannot be made safe or fast, and you will see the evidence."),
            ("Do you design from a blank file?", "I build a clear layout and a consistent look, and I am happy working from your Figma designs. What I will not do is invent a full brand identity inside an engineering project."),
            ("Will I be able to update it myself?", "That is the point. Text, images and listings live in an admin panel. If an edit needs me, that is a design failure on my side."),
        ],
        "media": [
            ("A custom website or platform being built and handed over. Real backend, real content editing, tests, and a clean launch at the end.", "Explainer video of a custom website and platform build"),
        ],
    },
    "online-stores-ecommerce": {
        "title": "Online Stores and E-commerce Systems",
        "tagline": "A store your customers can buy from and you can actually run, whatever it is built on.",
        "description": (
            "Plenty of stores look fine and still leak orders. Checkout asks too much, cash on delivery "
            "is handled over WhatsApp, stock lives in a spreadsheet, and nobody can say what an order "
            "really earned after courier and packaging costs.\n\n"
            "I build and fix complete store systems, and the platform is your choice, not a limit. "
            "Shopify if that suits you, WooCommerce on WordPress if you want control of your site, or a "
            "custom-coded store when your products, pricing or delivery rules do not fit a template. "
            "Already have a store on one of these? I work with what you have. No forced rebuild, no "
            "migration just because I prefer another stack.\n\n"
            "The system covers the whole run. Storefront and product pages, checkout with card payments "
            "and cash on delivery, order confirmation, stock, customers and reports in one admin view, "
            "plus the unglamorous parts that quietly cost sales: slow pages, broken redirects, missing "
            "alt text and metadata across a big catalog. Those I can audit and fix in bulk, with your "
            "approval before anything writes to your live store.\n\n"
            "To be clear, technical fixes are not a rankings package. I will not promise positions or "
            "revenue. What you get is a store that is easy to buy from, easy to run, and honest about "
            "where every order stands."
        ),
        "cta_text": "Tell me what you sell and where your store runs today",
        "deliverables": [
            ("A storefront that sells without friction", "Product pages, search and checkout that work properly on a phone, where most of your customers are."),
            ("Payments and cash on delivery", "Card payments, COD confirmation and the order flow around them, set up so fake and duplicate orders stay rare."),
            ("Orders, stock and customers in one place", "One admin view for the daily run. No spreadsheet on the side, no orders hiding in chat threads."),
            ("Reports that show real margins", "Delivery, packaging and payment costs counted, so you can see what an order actually earned."),
            ("SEO and speed fixes, in bulk", "Redirects, schema, alt text, titles and slow templates found across the catalog and fixed after your sign-off, then re-checked on a schedule."),
        ],
        "process_steps": [
            ("Look at what you have", "Your current store, or your product list if you are starting fresh. Platform, catalog, payments, and where orders get stuck."),
            ("Agree the right setup", "Stay on Shopify or WooCommerce, fix what is there, or build custom. I will say plainly which one your business actually needs."),
            ("Build and connect", "Storefront, checkout, payments, admin and any automation around orders and customer messages."),
            ("Launch and keep watch", "Checks before go-live, then scheduled re-checks so broken pages and blank fields show up early."),
        ],
        "use_cases": [
            ("A Shopify store that needs more than a theme", "Custom checkout rules, order handling, bulk SEO fixes and automation, without leaving Shopify."),
            ("WooCommerce that has outgrown its plugins", "Speed, checkout and admin cleaned up on WordPress, or a custom layer where plugins keep fighting each other."),
            ("Products a template cannot handle", "Odd pricing, bundles, delivery zones or approval steps. A custom store built around how you actually sell."),
        ],
        "faqs": [
            ("My store is already on Shopify or WordPress. Do I have to move?", "No. I work on Shopify, WooCommerce and WordPress stores as they are, and on custom-coded stores too. Moving platforms only comes up if the current one genuinely cannot do what you need, and I will show you why before suggesting it."),
            ("Can you build a store from scratch instead?", "Yes. If you have products and no store yet, we pick the platform together based on your catalog, budget and how much control you want. Sometimes that is Shopify, sometimes WooCommerce, sometimes custom code."),
            ("Will the SEO work get me to page one?", "I will not sell it that way. Fixing redirects, schema, alt text and speed removes technical blockers and makes your store easier to crawl. Rankings also depend on content, links and competition, which nobody honest can guarantee."),
            ("Can fixes go live without asking me first?", "Only if you ask for that. The default is a review list you approve. Software writing to a live catalog unattended is your decision to make."),
        ],
        "media": [
            ("A store audit in action. Issues across the catalog get found and sorted by priority, approved fixes like redirects, schema, alt text and metadata get applied, then the store keeps being watched on a schedule.", "Explainer video of a store audit and bulk fix workflow"),
        ],
    },
}


PROJECTS = {
    "ai-lead-generation-platform": {
        "short_description": "A lead generation and outreach platform built with Django and Nuxt 4. It imports local business leads from Google Maps, audits their websites, and drafts a proposal for each one. If a business has no website, it generates a one-page prototype to show them instead. Outreach goes out by email and WhatsApp after a person approves it.",
        "full_description": "The whole flow lives in one dashboard. Finding leads, checking their online presence, writing the proposal, sending it, and handling replies. A Chrome extension collects businesses from Google Maps. The backend audits any existing website, or builds a quick HTML prototype when there isn't one. An AI model drafts the proposal from that real data, a person approves it, and then it goes out over email and WhatsApp with replies threaded back into the same place.",
        "goal": "Freelancers and agencies wanted a faster way to find local clients without blasting generic cold emails. Every pitch had to be based on a real audit or a real prototype. No invented findings.",
        "result": "A working loop from lead to reply. Maps import, analysis jobs you can cancel, proposal drafts a person reviews first, sending through Brevo email and self-hosted WhatsApp, inbound replies threaded in, and optional AI auto-replies kept on a short leash. The models behind proposal writing and prototype coding can be swapped without rebuilding anything.",
    },
    "ai-seo-platform": {
        "short_description": "A multi-tenant SEO platform built with Django and Nuxt 4. It crawls client sites, an AI analyst flags on-page and technical issues, and after a person approves, a second agent applies the fixes directly through the Shopify Admin API.",
        "full_description": "Crawling, AI analysis, human review and applying fixes all happen in one dashboard. The analyst agent only reads. It scans client sites and stages findings with a severity and a recommendation. The fixer agent writes, but only after a human approves. Shopify is fully wired up for reading and writing. WordPress analysis is live, with the fix path designed around its REST API. Any other site gets findings you can act on yourself.",
        "goal": "Agencies and ecommerce teams needed SEO audits across dozens of stores without drowning in manual review. And without handing an AI model unchecked write access to live shops.",
        "result": "A two-agent pipeline running on Shopify. Crawls, PageSpeed and Core Web Vitals capture, page selection scoped to the operator, analysis with tool calling, a human approval gate, and approved fixes applied to products, collections and store pages. Background workers run on Redis and RQ, and the AI provider can be swapped between Moonshot, OpenAI and Anthropic through one interface.",
    },
    "voice-enabled-event-booking-system": {
        "short_description": "Customers book events by talking, not by filling in forms. Built with Next.js and Django on the Gemini Live API.",
        "full_description": "A Next.js and Django app where customers book events through a natural voice conversation using the Gemini Live API. Audio streams in real time, availability is checked as they talk, and they pick menus and cuisines by voice. The booking gets confirmed in the same conversation.",
        "goal": "Long booking forms lose people, especially on mobile. The idea was a flow that feels more like talking to a host than filling in boxes.",
        "result": "A voice-first booking flow that works. Menu and cuisine selection, live availability checks and confirmation, all handled by the agent in one conversation.",
    },
    "wordpress-seo-content-automation": {
        "short_description": "A Django tool that connects Google Keyword Planner with WordPress and keeps SEO content updated without someone doing it page by page.",
        "full_description": "It pulls existing pages and posts through the WordPress REST API, checks them against Google Keyword Planner data to find keyword gaps worth going after, and uses AI to rewrite the content while keeping the original meaning. Approved updates publish straight back to WordPress.",
        "goal": "The SEO content cycle of research, rewrite and publish was eating the content team's time on every single page.",
        "result": "A pipeline that finds keyword gaps, rewrites pages with AI while preserving what they say, and publishes the updates back to WordPress on its own.",
    },
    "dental-billing-ai-agent": {
        "short_description": "A Django system that reads dental billing documents, spots denied procedures, and drafts the appeal letters.",
        "full_description": "It processes dental billing documents like EOPs, EOBs and pre-treatments, pulls the structured data out, and flags procedures marked as denied or needing action. Then it drafts a proper appeal letter for each one and can email it to the insurance company.",
        "goal": "Staff were spending hours reading denials and writing appeal letters by hand, batch after batch.",
        "result": "Denials get extracted automatically, appeal letters are drafted by AI, and dispatch to insurers happens by email. What used to be a manual slog now runs as a background job.",
    },
    "web-scraper-social-media-automation": {
        "short_description": "A Django platform that scrapes industry content, turns it into social posts with AI, and publishes them on schedule through the Facebook Graph API.",
        "full_description": "Selenium and BeautifulSoup collect material from Google search results, with handling for the usual anti-bot measures. Gemini turns that into posts written for each platform, and the Facebook Graph API schedules and publishes them to the pages.",
        "goal": "Keeping up with daily industry news and turning it into decent posts was taking the marketing team too long.",
        "result": "Scraping that holds up, posts generated by Gemini, and scheduling and publishing handled automatically.",
    },
    "ai-knowledge-base-chatbot-platform": {
        "short_description": "A Django and Next.js platform that turns your files, pages and transcripts into a searchable knowledge base, then powers chatbots that answer from it.",
        "full_description": "Files, web pages and YouTube transcripts get ingested in the background, with progress shown per item and retries when something fails. Crawling stays inside the domains you allow, HTML is cleaned down to readable text, and transcripts are fetched automatically for YouTube links. Everything is embedded and indexed in FAISS for fast retrieval. The dashboard covers source management, bulk actions, resyncing, and chatbot analytics with graphs for messages, words answered and estimated time saved.",
        "goal": "Businesses had useful content scattered everywhere and no easy way to turn it into a chatbot that actually knows their material.",
        "result": "A RAG pipeline running in production. Background processing with safe retries, and a dashboard showing how the chatbot is doing. Messages handled, answer rate, estimated time saved.",
    },
    "pdf-question-answering-app": {
        "short_description": "Upload a PDF and ask it questions in plain language. Built with Streamlit and Gemini 2.0 Flash.",
        "full_description": "A Streamlit app that parses PDF documents, extracts the text, and answers questions about the contents using Gemini 2.0 Flash.",
        "goal": "Dense PDFs are painful to search by hand. People just wanted to ask a question and get the answer.",
        "result": "A lightweight tool with reliable parsing and answers that come back almost instantly.",
    },
    "priceoye-product-scraper": {
        "short_description": "A Streamlit tool that pulls live product data from PriceOye so prices can be compared properly.",
        "full_description": "It scrapes product data from PriceOye with BeautifulSoup. You pick a category, page through the results, and everything lands in a clean table you can sort and compare. Handy for price tracking.",
        "goal": "Comparing prices meant browsing the site manually, product by product.",
        "result": "A working scraper with tidy table output, ready for price tracking and comparison work.",
    },
    "ai-operations-copilot": {
        "short_description": "An AI copilot built into a real oilfield fluid-hauling platform. It knows who is asking, and what that person is allowed to do.",
        "full_description": "A Django AI copilot embedded in the platform's admin through a token-authenticated iframe. An OpenAI intent router decides what kind of request it is, data gets fetched in batches where that's faster, and a role-scoped agent handles the rest through tool calls. Booking and pickup drafts are built up over multiple messages and always confirmed before anything is created. Four roles, Admin, Dispatcher, Customer and Driver, are fenced off at every layer so a driver can never reach admin actions. Replies come back readable too, with Markdown tables, map links, suggestion chips and detail cards, all using the signed-in user's own API credentials.",
        "goal": "Admins, dispatchers, customers and drivers needed one chat that understands how they actually talk. Things like show my active bookings, or pull up invoices for a customer. Without anyone seeing actions their role shouldn't have.",
        "result": "A production Django agent with hybrid routing. Fast data paths for simple lookups, a tool-calling agent for the rest, guided drafts for bookings and pickups with a map picker and a confirm step. Role checks hold at the schema, execution and routing layers, and the replies are clean enough to act on straight away.",
    },
}


EDUCATION_DESCRIPTION = (
    "My degree focused on artificial intelligence. Machine learning, neural networks, "
    "and how AI agents are built and put to work in real systems."
)

PROFILE = {
    "hero_heading": "I build the system your business runs on",
    "hero_description": (
        "I'm Muhammad Abrar. Most clients come to me when orders, bookings or customer "
        "messages are spread across WhatsApp, spreadsheets and someone's memory. "
        "I put all of that into one system and look after it after launch."
    ),
    "job_title": "Business systems developer",
    "status_text": "Available for new projects",
    "stack_label": "Websites, admin panels, payments, automation",
}


