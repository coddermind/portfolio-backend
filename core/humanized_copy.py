"""Owner-language public copy. Single source for seed defaults and the
data migrations, so fresh installs and the live database match.

Voice: first person, plain English, loss first and gain second. Numbers
are either sourced (named in the copy) or clearly labelled examples.
No invented results.
"""


SERVICES = {
    "social-media-marketing-automation": {
        "title": "Social Media, Done For You",
        "tagline": "Posts, replies and review requests handled every week, so your business never looks closed.",
        "description": (
            "Say a customer finds you on Instagram or Google on a Sunday night. Your last post was two months ago and nobody answered the last three comments. To that customer, you look closed, even if you are fully booked. That is the quiet cost of a silent page.\n\n"
            "I build a system that runs your social media around your real business. You give it your website, it learns what you sell, who you sell to and how you talk, and you confirm what it understood. From there it plans posts around your goal, whether that is bookings, enquiries or sales, writes them for Facebook, Instagram and LinkedIn, and lines them up for your approval. One click to approve, or tweak the wording first. Nothing goes out behind your back.\n\n"
            "After publishing, common comments and messages get a quick reply. Price, timings, how to book, that sort of thing. Anything tricky or unhappy gets flagged for a person instead of guessed at. Review requests go out after visits, and once a week you get a simple report: what people reacted to, what brought enquiries, and what the system will do more of next. I have already built this for international clients, so this is not an experiment."
        ),
        "costing_you": (
            "A silent page does not just look quiet. It sends ready customers to the competitor whose page looks alive. It also eats senior time. Example only: if you and your front desk spend 5 hours a week filming, editing, captioning and replying late, that is about 20 hours a month. At an example value of 500 AED for one consultation in a Dubai clinic, just 2 extra consultations a month would be 1,000 AED, before any treatment sale. Your numbers will differ. The point is to do this maths with your own.\n\n"
            "There is a second cost. Ads and word of mouth send people to check you out first. If the profile looks dead, you paid to get that visit and then lost it at the door."
        ),
        "what_changes": (
            "Your pages post every week, busy week or not. Comments and messages get a fast first reply in words you approved, and anything sensitive waits for you. Happy customers get asked for a review while the visit is still fresh, so your proof stays recent.\n\n"
            "Your part stays small. Approve the next batch, glance at the weekly report, and get on with serving customers. I will not promise you sales or reach. I will promise a page that looks open, replies that go out on time, and a report that shows enquiries, not vanity numbers."
        ),
        "cta_text": "Tell me where your pages have gone quiet",
        "deliverables": [
            ("A system that knows your business", "It reads your website and builds a plain summary of your services, prices and customers. You check it and correct anything before it writes a word."),
            ("Posts planned around a goal", "Content planned for bookings, enquiries or sales. Not random quotes to fill the feed."),
            ("Posts ready for your approval", "Captions and creatives prepared for each platform. You approve, edit or reject in minutes."),
            ("Publishing and replies handled", "Posts go out on schedule. Common questions get approved replies, and anything sensitive is flagged for you."),
            ("Review requests and a weekly report", "Customers get asked for reviews after visits. You see reactions, enquiries and what changes next week, in one short report."),
        ],
        "process_steps": [
            ("Give it your website", "The system reads your site and shows you what it learned about your business. You confirm or fix it."),
            ("Set the goal and the tone", "Bookings, enquiries or sales, and how formal or friendly your posts should sound."),
            ("Approve the first batch", "You see the plan and the first posts before anything is scheduled. We adjust until it sounds like you."),
            ("Let it run, check the report", "Publishing and replies happen on their own. You approve the next batch and read one short report a week."),
        ],
        "use_cases": [
            ("For example: a Dubai aesthetics clinic", "Most enquiries come from Instagram and Google, but posting stops whenever the clinic is busy and messages wait until evening. With a steady weekly rhythm and fast approved replies, the profile looks open and new patients get an answer while they are still deciding."),
            ("For example: a UK trades firm with great work", "The team finishes beautiful jobs and nobody posts them, so new customers cannot see proof. The system turns finished work into regular posts and asks happy customers for reviews, without adding marketing to anyone's job."),
            ("For example: a US coach who is the whole business", "Content stops whenever client work starts, and direct messages wait all day. Posts keep going out on schedule and common questions get a first reply, so enquiries do not cool off while she is with a client."),
        ],
        "faqs": [
            ("Will it post without asking me?", "Not unless you want it to. The default is that you approve posts before they go out. Once you trust the output, you can loosen that. Your call, not mine."),
            ("What if it replies to a customer wrongly?", "Auto replies only cover the common, safe questions, using information you confirmed. Anything unusual, negative or sensitive gets flagged for a person. It does not guess with your customers."),
            ("What does doing nothing cost me?", "Usually two things: customers who check your page, see silence and choose someone else, and the hours you or your team spend posting in bursts and replying late. If your pages already post weekly and replies are fast, you may not need this."),
            ("Do I need a marketing team as well?", "No. That is rather the point. You approve posts and read a short weekly report. Planning, writing, scheduling and routine replies are handled by the system."),
            ("You are overseas. Will that be a problem?", "I work remotely and you deal with me directly, in writing, with clear updates. The system runs on your pages and your schedule, so time zones do not delay posts or replies. If something needs a human decision, it waits for you, not for me."),
        ],
        "media": [
            ("A short animated walkthrough of the marketing system. Your website goes in, posts get planned and approved, publishing and replies run on their own, and a weekly report shows what is working.", "Animated demo of a social media marketing automation system"),
        ],
    },
    "whatsapp-automation": {
        "title": "WhatsApp Automation That Answers and Updates",
        "tagline": "Order confirmations, delivery updates, OTP codes and fast replies on the official WhatsApp API.",
        "description": (
            "Your customer orders at night, then waits. No confirmation, no delivery update, no answer to a simple question. By morning they have messaged twice, or worse, refused the parcel because they were not sure it was real. For cash on delivery orders, that silence costs you the sale and the delivery fee.\n\n"
            "I set up WhatsApp properly on the official Meta API, connected to your store or system. The moment an order is placed, the customer gets a clear confirmation. When it ships and when it is out for delivery, they get an update. Login and verification codes go out as proper authentication messages. Common questions get a fast AI reply in your words, day and night, and anything tricky or unhappy is handed to your team with the full chat, so a person always has the last word.\n\n"
            "One honest point. Official WhatsApp has rules, and I follow them. Messages that start a conversation use templates Meta approves first. Marketing messages only go to customers who agreed to hear from you. No cold messaging strangers, no unofficial tools that can get your number banned. That is how your number stays safe and your messages keep landing."
        ),
        "costing_you": (
            "Example only: a store takes 300 cash on delivery orders a month and 1 in 10 parcels comes back refused because the customer was unsure or unreachable. That is 30 returned parcels. If each return costs an example 300 rupees in delivery and packing, that is 9,000 rupees a month, before the lost sale itself. Your numbers will differ. Do this maths with your own.\n\n"
            "The second cost is your team's time. The same questions all day. Where is my order, what is the price, do you deliver to my city. Every manual answer is minutes your team could spend packing, selling or serving."
        ),
        "what_changes": (
            "Customers hear from you at every step without your team typing a word. Order confirmed, packed, shipped, out for delivery, delivered. Fewer refused parcels, fewer where is my order messages, and more trust because the updates come from your real business number.\n\n"
            "Questions get a fast first reply at any hour, and your team only steps in where a human should. Every chat is logged in one place, so nothing depends on one person's phone."
        ),
        "cta_text": "Tell me what your customers ask on WhatsApp",
        "deliverables": [
            ("Official Meta API setup", "Your business number connected the right way, with your business name and profile verified. No unofficial tools, no ban risk from shortcuts."),
            ("Order confirmation and updates", "Confirmation, shipping and delivery messages sent automatically from your store, in wording you approve."),
            ("OTP and verification codes", "Login and checkout codes delivered as proper authentication templates, the way Meta requires."),
            ("AI replies with human handover", "Common questions answered fast in your words. Tricky or unhappy customers go straight to your team with the full chat."),
            ("Templates, opt-in and logs", "Message templates prepared for Meta approval, customer permission handled properly, and every message logged so you can see what was sent."),
        ],
        "process_steps": [
            ("Check your number and business", "We confirm the number, business details and website Meta needs, and decide what happens to any existing WhatsApp app account on that number."),
            ("Connect and verify", "The number is connected to the official API and verified by code. Your business name shows to customers, not a random number."),
            ("Approve the message templates", "Order, delivery and code templates written in your words and sent to Meta for approval before anything goes live."),
            ("Test, then go live", "Real test orders end to end. Confirmation, updates, replies and handover checked before your customers see it."),
        ],
        "use_cases": [
            ("For example: a cash on delivery store", "Parcels come back refused because customers were not sure the order was real. A confirmation message right after ordering, then delivery updates, means fewer refusals and fewer wasted delivery fees."),
            ("For example: a clinic or salon taking bookings", "Customers book, then forget. A WhatsApp confirmation and a reminder before the appointment cut no-shows, and common questions about price and timings get answered without staff stopping work."),
            ("For example: a service business drowning in chats", "The same five questions all day on one staff phone. AI answers the routine ones instantly, and anything serious lands with the team, with the full conversation attached."),
        ],
        "faqs": [
            ("Is this the official WhatsApp API or a workaround?", "Official only. Your number connects through Meta's own system. Unofficial tools can get a business number banned, and I will not put your number at that risk."),
            ("Can you message people who never contacted us?", "No, and you should be careful with anyone who promises that. WhatsApp rules need customer permission for marketing messages. What we can do is message your own customers who agreed, and reply fast to anyone who writes to you."),
            ("What are templates and why do they need approval?", "When your business starts a conversation, like an order update, Meta requires a pre-approved template. I write them in your words and handle the approval. Inside a conversation the customer started, replies can be normal free text for a window of time."),
            ("Will the AI reply wrongly to my customers?", "It only answers from information you confirmed, like prices, timings and delivery areas. Anything unusual, negative or sensitive goes to your team. It does not guess with your customers."),
            ("What does Meta charge for messages?", "Meta charges per message conversation, and the price depends on the country and message type. It is usually small next to a refused parcel or a lost order. I will show you the expected cost for your volume before we start, so there are no surprises."),
        ],
        "media": [
            ("A walkthrough of the official WhatsApp API setup in eight steps. Business details, the display name decision, removing the old app account, SMS verification, and what happens next.", "Explainer video of official WhatsApp API setup for a business"),
        ],
    },
    "online-stores-ecommerce": {
        "title": "Online Stores That Sell and Follow Up",
        "tagline": "A store with a clear checkout, abandoned cart follow-up and repeat buyer reminders built in.",
        "description": (
            "Plenty of stores look fine and still leak orders. Someone adds to cart, sees a surprise delivery cost, gets distracted, and leaves. Nobody follows up. A repeat customer orders through an app that takes a cut every time. Stock lives in a spreadsheet, and nobody can say what an order really earned after courier and packaging.\n\n"
            "I build and fix complete store systems, and the platform is your choice. Shopify if that suits you, WooCommerce on WordPress if you want control of your site, or a custom store when your products, pricing or delivery rules do not fit a template. Already selling on one of these? I work with what you have. No forced rebuild.\n\n"
            "The system covers the whole run. Clear product pages, honest delivery costs up front, a short checkout, card payments and cash on delivery where you need it, abandoned cart follow-up, review and repeat reminders, and orders, stock and customers in one admin view. To be clear, I will not promise rankings or revenue. What you get is a store that is easy to buy from, easy to run, and honest about where every order stands."
        ),
        "costing_you": (
            "Across published studies compiled by Baymard Institute (2006 to 2025), roughly 7 in 10 carts are abandoned. That is an average across many stores, not a claim about yours, but it shows how much money sits in carts that never check out.\n\n"
            "Example only: a UK skincare brand with 1,000 carts a month, about 700 abandoned, and an average order of 60 pounds. If follow-up recovers just 3 percent of those abandoned carts, that is 21 orders and 1,260 pounds a month, before repeat purchases. Add slow pages, confusing checkout and no repeat reminders, and the leak gets bigger every month you leave it."
        ),
        "what_changes": (
            "Customers see the full cost early, check out in fewer steps, and get a polite follow-up if they leave a cart behind. After buying, they get asked for a review and reminded when it is time to reorder, so one-time buyers have a reason to come back direct.\n\n"
            "Your team stops copying orders between screens. Stock, orders and customer messages agree with each other, and reports count delivery, packaging and payment costs, so you can see what an order actually earned."
        ),
        "cta_text": "Tell me where your store loses orders",
        "deliverables": [
            ("Product pages that answer fast", "Price, delivery cost and timing clear up front, so buyers are not surprised at checkout."),
            ("A short, honest checkout", "Card payments and cash on delivery set up properly, with fake and duplicate orders kept rare."),
            ("Abandoned cart follow-up", "Email, and WhatsApp or text where customers agreed, bringing back buyers who nearly purchased."),
            ("Repeat buyer reminders", "Review requests after delivery and reorder reminders that actually go out on time."),
            ("Orders, stock and real margins in one place", "One admin view for the daily run, with delivery, packaging and payment costs counted in reports."),
        ],
        "process_steps": [
            ("Look at what you have", "Your current store, or your product list if you are starting fresh. Platform, products, payments, and where orders get stuck."),
            ("Agree the right setup", "Stay on Shopify or WooCommerce, fix what is there, or build custom. I will say plainly which one your business actually needs."),
            ("Build and connect", "Storefront, checkout, payments, follow-up messages and admin, tested with real orders before launch."),
            ("Launch and keep watch", "Checks before go-live, then scheduled re-checks so broken pages and blank fields show up early."),
        ],
        "use_cases": [
            ("For example: a UK skincare brand on Shopify", "Carts are abandoned and nobody follows up, so ad spend leaks. With clear delivery costs, a shorter checkout and cart follow-up, some of those near-buyers come back and finish the order."),
            ("For example: a UAE restaurant taking app orders", "Repeat customers order through a delivery app that takes a cut every time and keeps the customer. Direct ordering from its own store means repeat orders come back without the platform tax."),
            ("For example: a US gift brand with odd bundles", "Bundles and delivery rules do not fit a standard template, so staff fix orders by hand. A store built around how it actually sells removes the manual fixes and the errors that come with them."),
        ],
        "faqs": [
            ("My store is already on Shopify or WordPress. Do I have to move?", "No. I work on Shopify, WooCommerce and WordPress stores as they are, and on custom stores too. Moving only comes up if the current platform genuinely cannot do what you need, and I will show you why before suggesting it."),
            ("What does leaving the store as it is cost?", "Mostly abandoned carts with no follow-up, repeat buyers who never get reminded, and staff time copying orders and stock between screens. If your checkout is already short and follow-up already goes out, the gain is smaller and I will say so."),
            ("Will this get me to page one on Google?", "I will not sell it that way. Fixing broken pages, missing descriptions and slow templates removes technical blockers. Rankings also depend on content, links and competition, which nobody honest can guarantee."),
            ("Can fixes go live without asking me first?", "Only if you ask for that. The default is a review list you approve. Software writing to a live store unattended is your decision to make."),
            ("Who owns the store and the data?", "You do. Accounts, domain and customer data stay in your name. I build and hand over with notes, so you are not locked in to me to keep selling."),
        ],
        "media": [
            ("A store audit in action. Issues across the catalog get found and sorted by priority, approved fixes like redirects, schema, alt text and metadata get applied, then the store keeps being watched on a schedule.", "Explainer video of a store audit and bulk fix workflow"),
        ],
    },
    "websites-web-platforms": {
        "title": "Websites That Turn Visitors Into Enquiries",
        "tagline": "Fast, clear pages with booking, quote and contact flows that log every lead.",
        "description": (
            "Your website is your shop window at midnight. A visitor lands, cannot tell what you do, cannot find a price guide or a phone number, and leaves. You may have paid for that visit through ads or years of reputation, and the enquiry is gone before your price is even seen.\n\n"
            "I build websites that answer three things fast: what you do, proof you do it well, and the next step. Clear service pages, recent reviews, click to call on phones, and a short quote or booking form. Every enquiry gets logged with where it came from, so you know which pages and ads actually bring work.\n\n"
            "Some sites just need to look sharp and load fast. Others have real work to do: vendors signing up, customers booking, staff logging in, payments moving. I build on whatever fits, WordPress when you want to edit everything yourself, custom code when the site is really a product. Already have a site? I can take it over and fix what is slow or broken instead of selling you a rebuild you did not ask for."
        ),
        "costing_you": (
            "Example only: a US home services company gets 200 website visits a month and 4 enquiries, with an average job worth 600 dollars. If clearer service pages, reviews, click to call and a short quote form lift enquiries from 4 to 6, that is 2 extra jobs and 1,200 dollars a month. Your traffic and job value will differ. The maths is worth doing with your own numbers.\n\n"
            "The other cost is trust. Old reviews, a slow phone experience and no clear next step tell visitors you are hard to deal with, even when your actual work is excellent."
        ),
        "what_changes": (
            "Visitors understand what you do in seconds, see recent proof, and can call, book or ask for a quote in two steps. Pages load fast on phones, where most of your customers are.\n\n"
            "You can edit text, images and listings yourself from an admin panel. No developer needed for a typo. And every enquiry lands in one list with its source, so follow-up stops depending on someone checking an inbox."
        ),
        "cta_text": "Tell me where visitors drop off",
        "deliverables": [
            ("Clear service and area pages", "What you do, where you do it, and a price guide where you can give one. Written for customers, not for search engines alone."),
            ("Proof visitors can trust", "Recent reviews shown with dates, real photos of your work, and the details that make calling feel safe."),
            ("Booking, quote and contact in two steps", "Click to call, short forms and booking flows that work properly on phones."),
            ("Every enquiry logged with its source", "You see which page, ad or search brought each lead, so you stop guessing what works."),
            ("Content you can edit yourself", "Text, images and listings managed from an admin panel. No deploy, no waiting on me for small changes."),
        ],
        "process_steps": [
            ("Agree the pages and the jobs", "Which pages, which visitors, and what each visitor has to do next. That decides WordPress versus custom code, not fashion."),
            ("Build against real content", "Real services, real reviews, real prices where you share them. No placeholder text that hides problems."),
            ("Handle the states people skip", "Empty, loading, failed payment and page not found, all handled before launch."),
            ("Launch checks", "Phone widths, forms, speed, and a pass over everything a visitor can click."),
        ],
        "use_cases": [
            ("For example: a US plumbing firm buying ads", "Ads send people to a slow page with no clear quote form, so paid visits leak. Clear service pages, reviews and click to call turn more of the same visits into booked jobs."),
            ("For example: a UK clinic with a dated site", "Patients cannot tell which treatments are offered or how to book, so they call competitors. Treatment pages with prices, recent reviews and online booking give them a clear next step."),
            ("For example: a UAE real estate agency", "Listings are out of date and enquiries vanish into inboxes. Current listings, viewing requests and every enquiry logged in one place mean no buyer waits unanswered."),
        ],
        "faqs": [
            ("WordPress or custom code, which do you recommend?", "Whichever your business can run. WordPress is great for content sites you edit often. Custom code earns its keep when there are accounts, bookings, payments or rules a plugin cannot express. I work in both and will tell you which fits, even when the answer is the cheaper one."),
            ("Can you take over our existing site?", "Yes, that is common. I audit what is there, fix speed and breakage first, then extend it. A rebuild only comes up if the current site cannot be made safe or fast, and you will see the evidence."),
            ("What does keeping the old site cost?", "Mostly enquiries you never see. Visitors who cannot find the next step do not complain, they just call the next business. If your site already loads fast and enquiries are logged, I will tell you a rebuild is not the priority."),
            ("Will I be able to update it myself?", "That is the point. Text, images and listings live in an admin panel. If an edit needs me, that is a design failure on my side."),
            ("Do you design from a blank file?", "I build a clear layout and a consistent look, and I am happy working from your designs. What I will not do is invent a full brand identity inside an engineering project."),
        ],
        "media": [
            ("A custom website or platform being built and handed over. Real backend, real content editing, tests, and a clean launch at the end.", "Explainer video of a custom website and platform build"),
        ],
    },
    "custom-software-backend-systems": {
        "title": "Custom Software for How You Actually Work",
        "tagline": "One system for customers, bookings, jobs and reports, built around your process.",
        "description": (
            "Spreadsheets were fine at ten customers. At a hundred, they start running your business. Bookings in one sheet, deposits in another, staff commission in a third, and the real process living in one person's head. If that person is sick or leaves, follow-up stops. That is not a system. That is a risk.\n\n"
            "I build the software behind your business: customers, bookings, jobs, payments and staff logins in one place, with an admin panel your team can actually use. I am not tied to one stack. If you already run Python, Laravel or Node, I build in yours. Starting fresh, we pick based on your team, your hosting and what the system has to do.\n\n"
            "This is the layer under almost every project on this site: marketplaces, ordering systems, marketing automation, internal tools. Already have something half-built or left behind by another developer? I can take it over, stabilise it and keep building. A rewrite is the last resort, not the opening pitch."
        ),
        "costing_you": (
            "Example only: a UK salon group with several branches tracks bookings, deposits and commission in separate sheets. A manager spends 6 hours a week fixing clashes and building reports, about 24 hours a month. At an example loaded cost of 25 pounds an hour, that is 600 pounds a month, before double bookings and deposit mistakes.\n\n"
            "The bigger cost is visibility. If you cannot see who enquired, who booked, who paid and what is late, in one place, you manage by chasing people for reports instead of running the business."
        ),
        "what_changes": (
            "Your team sees the same truth. One booking and customer system, branch views for staff, an owner view across every site, deposits and reminders built in, and reports that update themselves.\n\n"
            "Daily tasks take two clicks or less, because a system your team avoids is worse than the spreadsheet. You get documented setup, accounts in your name, backups, and plain handover notes, so the business is not dependent on one person's memory, mine included."
        ),
        "cta_text": "Describe how your business runs today",
        "deliverables": [
            ("One place for customers, bookings and jobs", "Records that match how your team talks, instead of five spreadsheets that disagree."),
            ("Staff logins with the right access", "Each person sees only what their role needs. Owners see everything, across every branch."),
            ("An admin panel your team can use", "Search, filters and simple editing. Not a raw dump of database tables."),
            ("Payments, reminders and reports built in", "Deposits, invoices and follow-up messages handled by the system, with reports that update themselves."),
            ("A launch you can repeat and hand over", "Backups, monitoring and plain notes, so another developer could pick it up if you ever need that."),
        ],
        "process_steps": [
            ("Map how you actually work", "Customers, bookings, jobs, payments, and who may see or change each part. We write it down before building."),
            ("Build in slices you can see", "Working pieces early, tested as each role that will use them, so surprises come early and cheap."),
            ("Move your real data in", "Existing customers and bookings imported and checked, not re-typed by your team."),
            ("Launch with the basics covered", "Secure connection, backups, monitoring and training in short videos your team can rewatch."),
        ],
        "use_cases": [
            ("For example: a UK multi-branch salon group", "Each branch runs bookings and deposits differently and head office cannot see the full picture. One system with branch views and an owner dashboard ends the spreadsheet reports and double bookings."),
            ("For example: a US logistics firm on spreadsheets", "Quotes, jobs and invoices live in separate files, so status updates mean phone calls. One system shows every job, what is late and what is owed, without chasing three people."),
            ("For example: a UAE property manager", "Tenants, maintenance requests and payments are tracked in chats and sheets. One system logs every request, who owns it and what is overdue, so nothing depends on memory."),
        ],
        "faqs": [
            ("Which stack will you build in?", "Yours, if you have one. I work across Python and Django, Laravel and PHP, and Node, with React or Vue frontends. Starting fresh, we choose on your team, hosting and budget. I will explain the trade-offs plainly instead of pushing one tool."),
            ("Can you work on our existing system?", "Yes. I would rather extend a healthy codebase than rewrite it. Taking over and stabilising what you have is normal work for me. A rewrite only comes up if the current system cannot be made safe, and you will see why."),
            ("Will my team actually use it?", "That is a design requirement, not a hope. We build around how your team already works, keep daily tasks to two clicks or less, and train with short videos. Your dashboard also shows whether follow-up is happening."),
            ("What if it breaks, or you disappear?", "Accounts and data stay in your name, with backups and documented setup. You get handover notes in plain English. Support after launch is a separate, clear arrangement, and I will not pretend unlimited operations work is included in a build quote."),
            ("Do we have to replace the tools we already pay for?", "Not automatically. We audit first, keep what works, connect it where that helps, and replace only what leaks money or time."),
        ],
        "media": [
            ("A custom system being built and handed over. APIs, database, admin panel, tests, and a clean launch at the end, on the stack that fits the business.", "Explainer video of a custom software and backend system build"),
        ],
    },
    "ai-automation": {
        "title": "Workflow Automation for Busy Teams",
        "tagline": "Reminders, follow-ups, invoices and handovers that happen on time without chasing.",
        "description": (
            "You did not start this business to chase invoices at night. Yet the week fills with copying details between tools, sending reminders by hand, checking who replied, and re-typing addresses. Every one of those jobs is a job a system can do on time, every time. This service is the back-office work: the repetitive steps behind the scenes, not customer conversations.\n\n"
            "I build automations on top of the tools you already use. An invoice is created from the finished job. Payment reminders go out on schedule, politely, without awkward manual emails. A new enquiry lands in the right list and the right person gets told. Where a person should approve something before it goes out, that step stays in. You just stop doing the boring parts around it.\n\n"
            "Before you hire another admin, automate the admin you already have. And when something fails, you see it clearly on a list to check. Nothing dies quietly overnight."
        ),
        "costing_you": (
            "UK government-backed research (Department for Business and Trade and the Office of the Small Business Commissioner, with London Economics) estimates that businesses affected by late payments that chase spend an average of 86 hours a year chasing. That is more than two working weeks spent asking for money already earned.\n\n"
            "Example only: a UK trades firm sends 80 invoices a month, and creating, sending and chasing each one takes 10 minutes. That is about 13 hours a month. If half of that is automated, about 6 to 7 hours come back monthly, and reminders go out on schedule instead of when someone remembers."
        ),
        "what_changes": (
            "Leads, bookings, invoices and review requests move on their own. Your team handles the human parts: the work itself, the exceptions, the decisions.\n\n"
            "Nothing falls through the cracks, because the next step is automatic and visible. If a payment is late, a form is incomplete or a tool is down, it lands on one list for a person to check, with a record of every reminder already sent."
        ),
        "cta_text": "Tell me which chasing job eats your week",
        "deliverables": [
            ("A map of the current process", "How the work happens today, which tools are involved, and where a person still needs to sign off."),
            ("Reminders and follow-ups on schedule", "Payment reminders, booking confirmations, review requests and follow-ups that go out on time, every time."),
            ("Handovers without the chasing", "New enquiries, jobs and documents land with the right person automatically, with the details attached."),
            ("A clear list when something needs a human", "Late payments, incomplete forms and failed steps in one place to check. Nothing fails silently."),
            ("Handover notes in plain English", "How it runs, what to keep an eye on, and how to change a message or a timing later."),
        ],
        "process_steps": [
            ("Walk through the real process", "We start with how your team does it today. The tools, the odd cases, who owns each step."),
            ("Agree what done looks like", "And what should happen when an input is incomplete, because that will happen."),
            ("Build it on your existing tools", "Connected to the systems you already pay for, with a record of every run you can check."),
            ("Run it together first", "You watch it work on real jobs before I hand it over with notes."),
        ],
        "use_cases": [
            ("For example: a UK accounting firm chasing payments", "Invoices go out late and chasing depends on who remembers. Invoices are created from finished work, polite reminders go out on schedule, and the owner sees one late list instead of awkward manual emails."),
            ("For example: a US clinic losing patients to no-shows", "Appointment reminders are sent by hand when front desk has time, so chairs sit empty. Confirmations and reminders go out automatically, and unconfirmed slots surface early enough to fill."),
            ("For example: a UAE real estate team working old leads", "Portal enquiries and old database contacts are followed up only when someone has a quiet day. Follow-up steps run on schedule, so no lead depends on memory."),
        ],
        "faqs": [
            ("How is this different from an AI agent or a chatbot?", "This is back-office work: reminders, invoices, handovers and copying between tools. An AI agent handles the first reply to new enquiries. A chatbot answers questions from your documents. Many businesses start with one leak and add the others later."),
            ("Will this replace my team?", "No. The point is taking the repetitive steps off people so they can handle exceptions and make decisions. Fully unattended sending only happens if you explicitly ask for it."),
            ("What if one of our tools is unreliable?", "Then we build expecting that. Safe re-runs that do not create duplicates, and somewhere to inspect the runs that failed. I will not pretend every vendor is reliable."),
            ("Do we have to change the tools we already use?", "Usually not. I build on top of what you already run and keep what works. We replace a tool only if it is the thing leaking time or money."),
            ("What does doing nothing cost?", "Hours every week on copying, chasing and reminding, plus the jobs that slip when someone is on leave. If your team already has spare capacity and nothing slips, automation is not your first priority and I will say so."),
        ],
        "media": [
            ("A trigger starts an AI agent, it calls your tools and APIs, and the result lands in your CRM. A person can approve before anything goes out.", "Explainer video of an automation running from a trigger through an AI agent into a CRM"),
            ("PDFs and scans go in, clean fields come out. Anything that looks off gets flagged, then the data exports to CSV, Excel, a database or an API.", "Explainer video of documents being read and checked automatically"),
        ],
    },
    "ai-agents": {
        "title": "AI Agents That Reply First and Hand Over Well",
        "tagline": "Every enquiry answered fast, qualified simply, and passed to your team with context.",
        "description": (
            "The phone rings while you are on a job. A message lands at 9pm. Front desk is busy with the customer in front of them. By the time someone replies tomorrow, that enquiry has booked with whoever answered first. You already paid, in ads or reputation, to get that enquiry. Slow replies hand it to a competitor.\n\n"
            "I build an agent that gives every enquiry a fast, clear first reply, day or night, on your website, WhatsApp, Instagram or email. It follows your rules, uses your prices and services, asks the simple qualifying questions, and offers a booking link or creates a callback task. Then it hands over to your team with the full conversation, so nobody starts from zero.\n\n"
            "This is different from a document chatbot, which answers questions from your files, and from back-office automation, which handles reminders and invoices. This service is the first reply. Your team still handles advice, care, negotiation and complaints. Fast and human beats slow and human."
        ),
        "costing_you": (
            "Research published in Harvard Business Review (2011, analysing 1.25 million leads at 42 companies) found that firms contacting a web lead within an hour were nearly 7 times as likely to qualify it as firms that waited even an hour longer, and far more likely than firms that waited a day or more. That is about qualifying leads, not a promise of sales, but the direction is clear.\n\n"
            "Example only: a US dental practice gets 40 new enquiries a month and 10 are answered late or never. At an example first visit value of 300 dollars, saving just 3 of those 10 is 900 dollars a month in first-visit revenue, before repeat visits. Say 10 enquiries a week wait until tomorrow in your business. Do that maths with your own job value."
        ),
        "what_changes": (
            "Every enquiry gets an instant, clear acknowledgement with a next step. Simple questions get answered from your approved prices and services. Booking links or callback tasks are created, reminders go out, and every conversation is logged for your team.\n\n"
            "You can see it working. Response times, bookings and handovers in a simple report, instead of leads sitting in direct messages, inboxes and missed calls with nobody owning the next step. I will not promise revenue. I will promise every enquiry gets a fast, clear next step."
        ),
        "cta_text": "Tell me where enquiries wait too long",
        "deliverables": [
            ("A fast first reply, day and night", "Website, WhatsApp, Instagram or email enquiries acknowledged in minutes, in your words and your prices."),
            ("Simple qualifying questions", "What they need, where, and when, asked politely, so your team gets useful enquiries, not vague ones."),
            ("Booking or callback, created for you", "A booking link offered, or a callback task created with the details, so the next step is never missing."),
            ("Clean handover to your team", "The full conversation and summary passed over. Anything sensitive, unhappy or unusual goes to a person straight away."),
            ("A report you can check", "Response times, bookings and handovers, so you can see enquiries being handled instead of hoping."),
        ],
        "process_steps": [
            ("Agree the rules and the words", "Your services, prices, areas and what the agent may and may not say. Approved by you before it talks to anyone."),
            ("Connect your channels", "Website chat, WhatsApp, Instagram or email, linked to your booking or customer list where you have one."),
            ("Test with real questions", "The questions your customers actually ask, including the awkward ones, before it goes live."),
            ("Watch the first weeks together", "We review real conversations at the start and tighten the replies until handovers are clean."),
        ],
        "use_cases": [
            ("For example: a US dental practice missing calls", "Calls are missed at lunch and after hours, and new patients book elsewhere. Every enquiry gets a fast first reply and a booking link, and front desk sees the full conversation in the morning."),
            ("For example: a UK law firm paying for leads", "Intake replies tomorrow with no next step and no price guide, so paid leads cool off. Enquiries get an instant reply, simple qualifying questions and a booked call, with the details ready for the fee earner."),
            ("For example: a Dubai real estate agent on WhatsApp", "Every buyer messages three agents at once and the first clear reply gets the viewing. Enquiries are answered in minutes with viewing options, even during viewings and after hours."),
        ],
        "faqs": [
            ("What if it says the wrong thing to a customer?", "It only uses your approved services, prices and words, and hands over when it is unsure. We test with your real questions before launch and review real conversations in the first weeks. It will not invent prices or promises."),
            ("My customers want a human, not a robot.", "They still get one, for advice, care and anything that matters. The agent handles the first reply and simple questions so the human conversation starts sooner, with context, instead of tomorrow."),
            ("Can it send messages on its own?", "Yes, within the rules you approve. Anything outside those rules waits for a person. Unguarded sending is your call to make, not a default I would ship."),
            ("Will my team cope with it, or fight it?", "It is built around how they already work. They see conversations and callback tasks in one place, and handovers arrive with a summary. No new system to babysit."),
            ("You are overseas. What about time zones?", "The agent replies instantly in your time zone, day and night. You deal with me directly in writing, with clear updates and recorded walkthroughs. Your customers never wait on my working hours."),
        ],
        "media": [
            ("PDFs and scans go in, clean fields come out. Anything that looks off gets flagged, then the data exports to CSV, Excel, a database or an API.", "Explainer video of documents being read and checked automatically"),
        ],
    },
    "rag-ai-chatbots": {
        "title": "Chatbots Trained on Your Own Documents",
        "tagline": "Correct answers from your prices, policies and guides, with human handover when unsure.",
        "description": (
            "Your team answers the same questions every day. Delivery times, returns, prices, how to prepare, what is included. Each answer is quick, but there are hundreds of them, and the customer who needed one answer at midnight before checkout got silence instead.\n\n"
            "I build a chatbot that answers only from your approved documents: price lists, policies, menus, manuals and guides. It looks up the right passage first, then answers from it, and shows the source so people can check. When it is not sure, it says so and hands over to a person with the conversation attached. Update the document, and the answer updates.\n\n"
            "This is different from an enquiry agent, which replies first and books or qualifies. This chatbot is the answer desk. And I will not promise it is always right. I will promise approved sources only, clear handover, and a weekly list of questions it could not answer, so you fix the root cause."
        ),
        "costing_you": (
            "Example only: an online store or clinic gets 300 chats and emails a month, and most ask about delivery, returns, prices or preparation. If staff spend 4 minutes on each of 180 repetitive answers, that is 12 hours a month of skilled time spent repeating the same lines.\n\n"
            "The other cost is the buyer who just needed one answer. No answer at night often means no order in the morning, and you never hear about it."
        ),
        "what_changes": (
            "Customers get clear answers in seconds, at midnight, without waking anyone up. Your team only handles the questions that need judgement, and those arrive with context instead of starting cold.\n\n"
            "You also learn what customers keep asking. The weekly unanswered list shows which page, policy or price needs fixing, so the same question stops coming back."
        ),
        "cta_text": "Show me the questions your team repeats",
        "deliverables": [
            ("Answers from your documents only", "Price lists, policies, menus and guides are the source. No guessing from the open internet."),
            ("The source shown with the answer", "Customers and staff can check where an answer came from, in one click."),
            ("Handover when unsure", "If the documents do not cover it, the chatbot says so and passes the conversation to a person."),
            ("Easy document updates", "Add, refresh or remove documents yourself from a simple admin. No developer needed for a price change."),
            ("A weekly list of unanswered questions", "See what customers asked that your documents did not cover, and fix the root cause."),
        ],
        "process_steps": [
            ("Choose the documents together", "What the chatbot should know, what it must never see, and how often it changes."),
            ("Load and organise your content", "Files, pages and guides prepared so answers point to the right passage."),
            ("Test with real questions", "The ones your customers and team actually ask, including the ones it should refuse."),
            ("Put the chat where people are", "On your website or store, with simple stats on what people asked."),
        ],
        "use_cases": [
            ("For example: a UK online store drowning in repeat questions", "Delivery, returns and sizing questions fill the inbox all day. The chatbot answers from the store policies instantly, and staff handle only orders that need a person."),
            ("For example: a UAE clinic with preparation questions", "Patients ask how to prepare, what it costs and what happens after, often at night. Approved answers from clinic guides go out in seconds, and medical judgement questions hand over to staff."),
            ("For example: a US course seller with a big help library", "Students cannot find answers buried in guides, so support repeats them. The chatbot answers from the course material with the source shown, and unanswered questions show which lesson needs work."),
        ],
        "faqs": [
            ("What if it gives a wrong answer?", "It answers only from documents you approved and shows the source. When the documents do not cover a question, it hands over instead of guessing. We test with your real questions before launch, and you review the unanswered list weekly at the start."),
            ("Do you train a model on our private data?", "Usually not. Your content stays in an index your business controls and gets looked up when someone asks. We only collect what is needed, and private client data is never used for training without a clear agreement."),
            ("What happens when a document changes?", "That source refreshes from the admin, on demand or on a schedule. Stale content is the usual reason chatbots start answering wrong, which is why easy updates are part of the build."),
            ("Can it read our private drive or help centre?", "If there is an official way in and you grant access, yes. I will not scrape a logged-in product against its terms. We use the proper export or connection."),
            ("How is this different from the enquiry agent?", "This chatbot answers questions from your documents. The agent replies first to new enquiries, qualifies them and books or creates callbacks. Some businesses need one, some need both, and I will tell you which."),
        ],
        "media": [
            ("Your documents get indexed, matching passages get pulled up, and answers come with citations. No source, no answer. It can live on your website or in Slack.", "Explainer video of a chatbot answering from documents with citations"),
        ],
    },
    "api-integrations": {
        "title": "Integrations That Stop Copy-Paste Work",
        "tagline": "Your store, CRM, calendar, accounting and messages connected into one flow.",
        "description": (
            "Your tools should talk to each other. Your team should not be the connection. Yet orders get copied from the store into a spreadsheet, leads get re-typed into the customer list, and payments get matched to invoices by hand. That copying is where errors are born: wrong addresses, wrong amounts, missing customers.\n\n"
            "I connect the tools you already pay for. One enquiry lands in your customer list, your inbox and your diary at the same time, with nothing re-typed. Orders sync to accounting. Status updates go to customers without manual messages. If a human moves data between apps every day, that job is ready to be connected.\n\n"
            "The hard part is rarely the first successful connection. It is the login that expires on a Friday, the update that arrives twice, and two systems that disagree about what a customer is. I build for those cases, so you can see the last successful sync, the last error, and retry a failed item yourself."
        ),
        "costing_you": (
            "Example only: an operations team copies order and shipment details between a store, a spreadsheet, a courier portal and accounting. At 50 orders a day and 2 minutes of copying each, that is about 100 minutes a day, roughly 33 hours a month, spent moving data that already exists.\n\n"
            "Then come the errors. One wrong address or amount can cost a reshipment, a refund and a customer. Copy-paste looks free because the salary is already paid. It is not free."
        ),
        "what_changes": (
            "Data moves once, correctly, on its own. Orders, leads, payments and bookings stay in agreement across your tools, and customers get status updates without anyone sending them by hand.\n\n"
            "Exceptions land on one list for a human to check, instead of hiding in a spreadsheet. Your team spends its time on customers and decisions, not on being the connection between apps."
        ),
        "cta_text": "Tell me the two tools your team copies between",
        "deliverables": [
            ("Your tools connected properly", "Secure connections to your store, customer list, calendar, accounting and messaging, set up in your accounts."),
            ("Data that moves once, correctly", "Orders, leads and payments synced without duplicates, even when a tool retries or hiccups."),
            ("Customer updates without manual messages", "Order and booking status sent automatically, in your words."),
            ("One list for exceptions", "Anything that does not match lands in one place for a person to check and retry."),
            ("A plain record of every sync", "Last success, last error, and what changed, visible without calling me."),
        ],
        "process_steps": [
            ("Check what your tools allow", "What each tool can share, its limits, and whether its updates can be trusted. In plain words, before building."),
            ("Agree what things mean", "What counts as a customer or an order on both sides, so records match instead of multiplying."),
            ("Build and test the awkward cases", "Duplicate updates, expired logins and half-empty records, tested before go-live, not hoped for."),
            ("Go live with a pause button", "A way to stop the connection if a vendor has a bad day, and restart it safely."),
        ],
        "use_cases": [
            ("For example: a UK online store copying orders daily", "Orders are copied into accounting and a courier portal by hand, with address errors every week. Connected tools sync orders, invoices and tracking automatically, and only exceptions need a human."),
            ("For example: a US real estate team losing portal leads", "Enquiries from property portals are re-typed into the customer list, sometimes hours later. Each enquiry lands in the list, inbox and diary at once, so follow-up starts in minutes."),
            ("For example: a UAE clinic with separate booking and payment tools", "Bookings, payments and reminders live in different apps, so front desk reconciles them nightly. Connected, a booking creates the payment record and reminder on its own."),
        ],
        "faqs": [
            ("Will this work with the tools we already pay for?", "That is the starting point. I audit what you have, keep what works and connect it. Replacing a tool only comes up if it cannot share data or keeps leaking time, and you will see why first."),
            ("What if a tool has no proper connection option?", "Then we look for an official export or another safe route. Copying data out of a logged-in product against its terms is a last resort that breaks, and I will say no to the brittle version."),
            ("Do you need our passwords on day one?", "No. We start with test access or a restricted key. Live credentials stay in your accounts and your settings, not in my notes."),
            ("What happens when a vendor changes something?", "The connection should fail loudly on records it does not recognise, not quietly write wrong data. You see the failure on the exceptions list and can pause and retry."),
            ("Who owns the connections?", "You do. Accounts and connections are set up in your name, documented in plain English, so you are not locked in to me to keep your tools talking."),
        ],
        "media": [
            ("APIs, database, admin panel, tests, and a clean handover at the end, built on the stack that fits your business.", "Explainer video of a custom software system build"),
        ],
    },
}

PROJECTS = {
    "ai-marketing-operations-system": {
        "short_description": "My latest and biggest build, made for international clients who run several brands under one roof. Each brand gets its own AI marketing agent with a strategy and goals. The agents research, write the posts, and line them up for approval. A person says yes, and the system publishes on schedule to Facebook, Instagram and LinkedIn. Around that sits the rest of the business: leads, clients, document requests, invoices, payment follow-ups and reports, all in one place.",
        "full_description": "This is the system I am building right now, and it is the most AI-heavy work I have done. The marketing side runs on agents. Every brand has its own agent that knows the business, its audience and its goals. The agent studies what worked before, proposes a strategy, writes posts for each platform, and waits for a person to approve before anything goes live. Approved posts publish on schedule, comments and messages come back into the same dashboard, and simple replies go out fast while anything tricky is flagged for a human.\n\nThe agents are not working from thin air. Each one has a knowledge base of the business documents and facts, and a memory of small lessons it has learned, so it gets better at sounding like the brand instead of starting from zero every time. Linked agents can share knowledge and research with each other, while campaigns stay private to each brand. There is also a chat where the team can ask questions and the answer comes from their own documents, not from the open internet.\n\nMarketing is only half of it. The same system handles the daily running of the business. Leads and clients live in one CRM. When the team needs documents from a client, the request goes out with a secure upload link and the client sends files without a long email chain. Invoices go out from the same place, payment reminders follow up on schedule, and a calendar keeps deadlines visible. Roles and permissions decide who sees what, and reports show the owners where enquiries, work and money stand. One login, one system, instead of six tools and a spreadsheet.",
        "goal": "The owners were running several brands with marketing in one tool, client documents in email, invoices somewhere else, and follow-ups depending on whoever remembered. Posts went out late or not at all, replies waited, and nobody could see the whole picture. They wanted one system that does the marketing legwork with AI, keeps a person in control of what goes public, and runs the client and money side in the same place.",
        "result": "A working multi-brand system in daily use and still growing. Agents research, plan and draft. People approve. Posts publish on schedule, engagement syncs back, and replies are handled with a human handover when it matters. Document collection, invoicing and payment follow-ups run from the same dashboard, with roles, permissions and reports on top. It is the clearest example of what I mean by a complete business system: marketing, clients and money handled end to end, with AI doing the heavy lifting and people making the decisions.",
    },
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


