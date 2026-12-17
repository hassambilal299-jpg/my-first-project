#!/usr/bin/env python3
"""Builds the Intivist static site into ../src. Run: python3 build/build.py"""
import json, os, html, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra import EXTRA

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
SITE = "https://intivist.com"
CAL = "https://calendly.com/hassambilal299/30min"
E = html.escape

# ---------------------------------------------------------------- icons
ICON = {
 "web": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4M3 8h18"/></svg>',
 "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
 "agent": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 8V4M9 4h6M9 14h.01M15 14h.01M2 13v3M22 13v3"/></svg>',
 "auto": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2 3 14h9l-1 8 10-12h-9z"/></svg>',
 "ads": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg>',
 "social": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M8 9h8M8 13h5"/></svg>',
 "map": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/></svg>',
 "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 8.5 8.5 0 0 1-3.8-.9L3 21l1.9-5.2A8.4 8.4 0 1 1 21 11.5z"/></svg>',
 "cal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M9 15l2 2 4-4"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 6-10 7L2 6"/></svg>',
 "wave": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M2 12h2M6 8v8M10 4v16M14 7v10M18 10v4M22 12h0"/></svg>',
 "doc": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/></svg>',
 "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/></svg>',
}
CHEV = '<svg class="chev" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.8"><path d="m2 3.5 3 3 3-3"/></svg>'

# ---------------------------------------------------------------- data
PROGRAMS = [
 dict(slug="full-board", name="Full Board", band="Under $2M a year",
  out="Stop losing the calls and leads you already pay for.",
  who="Owner-led shops running 2 to 8 trucks. You're still answering the phone between jobs, leads come in from Google and referrals, and the website was built years ago by someone who's gone.",
  bullets=["New website and brand refresh", "AI receptionist answering 24/7", "Missed-call text-back and speed-to-lead", "Google Business Profile and Local Services Ads", "Review requests after every job"],
  see=["New website built for your trade and service area", "Brand refresh: colors, fonts, favicon, truck-ready logo files", "Google Business Profile set up and kept current", "Google Local Services Ads (the 'Google Guaranteed' ads)"],
  behind=["AI receptionist on your phone line and website, 24/7", "Missed-call text-back within seconds", "Speed-to-lead agent for every form and ad lead", "Review requests sent after every completed job", "Booked jobs land in your calendar or field software"],
  improve=["Monthly report: calls, leads, booked jobs, cost per job", "Monthly strategy call", "AI answers reviewed and tuned every month"],
  growth="Most shops this size don't have a lead problem. They have an answering problem. Calls ring out while the owner is in an attic, web forms sit until the evening, and the homeowner books whoever picks up first. Full Board closes those gaps first, then turns on the paid channels that pay back fastest in home services.",
  kpi=[("Answer rate","Every call and form answered, day or night"),("Speed to lead","How fast a new lead hears back"),("Booked jobs","Jobs on the board from each channel"),("Reviews","New reviews and average rating")],
  img="tech-panel"),
 dict(slug="fleet-builder", name="Fleet Builder", band="$2M to $5M a year",
  out="Steady demand to add the next truck, and the systems to keep it busy.",
  who="Shops with a real office, a couple of CSRs and 8 to 20 trucks. Busy season is handled. Shoulder season isn't, and too many estimates go cold.",
  bullets=["Everything in Full Board", "Google Search and Meta ads", "Estimate follow-up agent", "Maintenance plan and reactivation campaigns", "Social media run for you"],
  see=["Everything in Full Board", "Google Search ads built around your highest-margin jobs", "Meta (Facebook and Instagram) ads and retargeting", "Social media: weekly posts, job-site photos and short videos"],
  behind=["Estimate follow-up agent that works every open quote", "Maintenance plan sign-up and renewal campaigns", "Reactivation campaigns to past customers before slow season", "CRM pipeline and automations set up end to end"],
  improve=["Bi-weekly strategy calls", "Ad spend moved monthly to the channels booking jobs", "CSR call insights: where booked calls are being lost"],
  growth="At this size, growth comes from three places: more of the right leads, more estimates closed, and more revenue from customers you already have. Fleet Builder adds paid search and social for the first, an estimate follow-up agent for the second, and maintenance plan and reactivation campaigns for the third, so the slow months stop being slow.",
  kpi=[("Cost per booked job","By channel, every month"),("Estimate close rate","Before and after follow-up"),("Plan members","Maintenance agreements sold and renewed"),("Shoulder-season revenue","Compared with last year")],
  img="brazing"),
 dict(slug="market-leader", name="Market Leader", band="$5M to $15M a year", pop=True,
  out="Own your service area: first on Maps, first in ads, first to answer.",
  who="Established brands with 20 to 50 trucks, a marketing budget and a sales team. You want to be the name homeowners think of first in your market, and you want the numbers to prove it.",
  bullets=["Everything in Fleet Builder", "Local SEO with service-area pages", "Seasonal and storm surge playbooks", "Quarterly photo and video content day", "Dedicated strategist, weekly calls"],
  see=["Everything in Fleet Builder", "Local SEO: a page for every service and every city you cover", "Seasonal campaigns across search, Maps, social, email and text", "Quarterly content day: real photos and video of your crews"],
  behind=["Surge playbooks: heat waves, cold snaps, hail and wind events", "Call scoring across every recorded call", "Lead routing by job type, territory and value", "Custom dashboards your managers actually use"],
  improve=["A dedicated strategist with weekly calls for the first 90 days", "Monthly leadership report on revenue by channel", "Quarterly planning session for the next season"],
  growth="Market leaders win on coverage and speed. When a heat wave or a hailstorm hits, demand jumps overnight, and the company that shows up first on Maps, in the ads and on the phone takes the market. Market Leader builds that coverage city by city and runs a playbook for every surge, so you're ready before it happens.",
  kpi=[("Share of local search","Maps and search visibility across your cities"),("Revenue by channel","Tracked from lead to paid invoice"),("Surge response","Booked jobs in the first 72 hours of an event"),("Brand demand","People searching for your name")],
  img="roofer"),
 dict(slug="territory-owner", name="Territory Owner", band="$15M+ a year",
  out="Grow into new markets and run every location from one playbook.",
  who="Multi-location and private-equity backed companies. You're opening or buying new branches and need every location to answer, book and market the same proven way.",
  bullets=["Everything in Market Leader", "Multi-location websites and profiles", "New market and acquisition launches", "Custom AI agents for your workflows", "Dedicated automation engineer"],
  see=["Everything in Market Leader", "One brand system across every location and website", "A Google Business Profile and ad plan for each branch", "New market launches, including rebrands after acquisitions"],
  behind=["Custom AI agents built around your exact workflows", "Shared call handling across branches and time zones", "Executive dashboard: every location in one view", "Integrations with your field software, CRM and accounting"],
  improve=["A dedicated team: strategist, ads, content and automation engineer", "Monthly executive review", "Priority build queue for new agents and automations"],
  growth="At this size the hard part is consistency. Every branch answers the phone a little differently, markets a little differently and reports a little differently. Territory Owner puts every location on the same system, so what works in your best branch gets copied to the rest, and new markets get up and running fast.",
  kpi=[("Revenue per location","Tracked the same way everywhere"),("Time to launch","New branch from kickoff to booking jobs"),("Cost per booked job","By location and by channel"),("Answer rate","Across every branch and time zone")],
  img="crew", exclusive="Dedicated automation engineer and custom agent builds are only available in Territory Owner."),
]

SYSTEM = [
 dict(slug="website", name="Website & Brand", k="What customers see", icon="web",
  short="A fast, modern website that looks like the company you are today, built to turn visitors into booked jobs.",
  lead="Your website is your best salesperson, if it's built right. We design or rebuild it around how homeowners actually choose an HVAC company or roofer: proof, speed, financing and an easy way to book.",
  points=[("Design or redesign","A new site if you don't have one, a full rebuild if yours is dated. Built for phones first, because that's where most of your customers find you."),
          ("Brand refresh","Colors, fonts, favicon and logo files that look sharp on the site, the trucks, the yard signs and the uniforms."),
          ("Service and city pages","A page for every service you sell and every city you cover, so you show up where your customers search."),
          ("AI on the website","Your AI receptionist lives on the site too. Visitors can ask a question out loud or by text and book a visit right there."),
          ("Financing and offers","Clear financing, maintenance plans and seasonal offers, so price shoppers become booked calls."),
          ("Speed and tracking","Loads fast, tracks every call and form, and shows you which pages bring in jobs.")],
  why="Most HVAC and roofing websites were built once and never touched again. They load slowly, hide the phone number and give a homeowner no reason to pick you over the next result. A modern site with real photos, clear offers and instant answers wins more of the same traffic.",
  vid="install"),
 dict(slug="ai-receptionist", name="AI Receptionist", k="Answers every call", icon="phone",
  short="Answers your phone and website 24/7 in a natural voice, books the job and texts your on-call tech when it's urgent.",
  lead="Your AI receptionist picks up every call your team can't, day or night. It answers questions the way your best CSR would, books the visit on your calendar and hands off to a real person whenever the caller asks.",
  points=[("Answers in seconds, 24/7","Nights, weekends, lunch breaks and the 8 AM rush. No call rings out and no caller hits voicemail."),
          ("Trained on your business","Your services, service area, hours, diagnostic fee, financing and maintenance plans, in your company's wording."),
          ("Books the job","Offers real openings and books them into your calendar or field service software."),
          ("Knows what's urgent","No heat, no cool, active leaks and gas smells follow your rules: safety instructions first, then your on-call tech is texted right away."),
          ("Hands off to people","Any caller can ask for a person. You choose when calls go to your team and when the AI handles them."),
          ("Every call summarized","Each call is recorded, transcribed and summarized, so your team knows exactly what was said.")],
  why="In home services the first company to answer usually gets the job. When a homeowner's AC dies on a Saturday, they call the next company on the list if you don't pick up. An AI receptionist means you're always the one who answers.",
  vid="office-call"),
 dict(slug="ai-agents", name="AI Agents", k="Works every lead", icon="agent",
  short="Agents that follow up on leads, estimates, plans and past customers automatically, so nothing slips through the cracks.",
  lead="Beyond answering the phone, AI agents take over the follow-up your team never has time for. Each one has a single job, follows your rules and hands warm opportunities to your people.",
  points=[], why="Most of the revenue an HVAC or roofing company loses isn't from leads it never got. It's from leads, estimates and past customers nobody followed up with. Agents make that follow-up happen every time, without adding headcount.",
  vid="plans"),
 dict(slug="automations", name="Automations", k="Runs behind the scenes", icon="auto",
  short="The busywork between the call and the paid invoice, done automatically: reminders, reviews, updates and handoffs.",
  lead="Automations connect your phone, website, calendar, field software and CRM so the routine steps happen on their own. Your office stops copying and pasting, and customers get a smoother experience.",
  points=[("Lead capture and routing","Every call, form, chat and ad lead lands in one place and goes to the right person, by job type and territory."),
          ("Appointment reminders","Confirmations, reminders and 'on the way' texts that cut no-shows and reschedules."),
          ("Review requests","A text after every completed job asking for a review, with a private path for unhappy customers."),
          ("Invoice and payment reminders","Friendly reminders for open invoices, with a link to pay."),
          ("Welcome and onboarding","New customers and new plan members get a welcome message and what to expect next."),
          ("Reporting","Leads, booked jobs and revenue by channel, updated automatically.")],
  why="Every manual step between a call and a paid invoice is a chance for something to get missed. Automations make the process the same every time, no matter who's in the office that day.",
  vid="drill"),
 dict(slug="paid-ads", name="Paid Ads", k="Brings in demand", icon="ads",
  short="Google Local Services Ads, Google Search and Meta ads, managed for booked jobs, not clicks.",
  lead="We run your paid ads to fill the schedule with the jobs you want most. Every dollar is tracked from the click or call to the booked job, and budgets move every month to whatever is working.",
  points=[("Google Local Services Ads","The 'Google Guaranteed' ads at the top of search. Pay per lead, managed daily, with disputes filed on bad leads."),
          ("Google Search ads","Built around your highest-margin jobs: replacements, re-roofs, emergency service and maintenance plans."),
          ("Meta ads","Facebook and Instagram campaigns for seasonal offers, maintenance plans and storm response."),
          ("Retargeting","Reminders for people who visited your site or got an estimate but haven't booked yet."),
          ("Landing pages","Dedicated pages for each campaign, built to convert and tested every month."),
          ("Your accounts, your data","Ad accounts are in your name. We never take a cut of your ad spend.")],
  why="Ads only pay off if someone answers fast and follows up. Because we also run the receptionist, the agents and the follow-up, the leads we pay for actually turn into jobs.",
  vid="suburbs"),
 dict(slug="social-media", name="Social Media", k="Builds your name", icon="social",
  short="Your social media run for you: real job-site content, consistent posting and a brand people remember.",
  lead="Homeowners check your social before they call. We keep your pages active with content that shows real work, real crews and real results, so your company looks as good online as it does in the driveway.",
  points=[("Content plan","A monthly plan built around your season, your offers and your service area."),
          ("Job-site photos and video","Short videos and before-and-after posts from real jobs. We show your techs how to capture them in a minute."),
          ("Posting and community","Consistent posting on Facebook, Instagram and Google, with comments and messages answered."),
          ("Reviews into content","Your best reviews turned into posts and ads."),
          ("Recruiting posts","Content that helps you hire techs and installers, not just win customers."),
          ("Quarterly content day","In Market Leader and above, we plan a full photo and video shoot with your crews.")],
  why="A homeowner choosing between two companies will pick the one that looks active, trustworthy and local. Consistent, real content builds that trust before the first call.",
  vid="crew"),
 dict(slug="local-seo", name="Google & Local SEO", k="Gets you found", icon="map",
  short="Show up on Google Maps and in local search in every city you serve, without paying for every click.",
  lead="Most of your best customers start on Google. We make sure your company shows up on Maps and in search for the services and cities that bring in the most profitable work.",
  points=[("Google Business Profile","Fully set up, with services, photos, posts and answers kept current every week."),
          ("Service-area pages","A page for every service and city you cover, written for homeowners, not robots."),
          ("Reviews and reputation","A steady flow of new reviews, with every review answered."),
          ("Citations and listings","Your name, address and phone number consistent across the directories Google checks."),
          ("Technical health","Site speed, mobile experience and tracking kept in shape."),
          ("Monthly ranking report","Where you show up, city by city, and what we're doing next.")],
  why="Organic and Maps leads are the cheapest jobs you'll ever book. Building that visibility takes steady work, which is exactly what we do every month.",
  vid="rooftop-hvac"),
]

AGENTS = [
 ("Speed-to-lead agent", "All trades", "Replies to every web form, ad lead and missed call within seconds by text, asks the right questions and books the visit."),
 ("Missed-call text-back", "All trades", "If a call does slip through, the caller gets a text from your company right away with a link to book."),
 ("Estimate follow-up agent", "All trades", "Works every open estimate on a schedule you set, answers questions, and flags hot opportunities for your comfort advisor or sales rep."),
 ("Maintenance plan agent", "HVAC", "Signs up new plan members after service calls, books spring and fall tune-ups and handles renewals."),
 ("Reactivation agent", "All trades", "Reaches past customers before slow season with tune-ups, inspections and replacement offers."),
 ("Review agent", "All trades", "Asks for a review after every job, follows up once, and routes unhappy customers to a manager before they post."),
 ("Storm response agent", "Roofing", "When hail or high wind hits your area, it reaches out to homeowners in the path and books inspections."),
 ("Claim intake agent", "Roofing", "Collects the carrier, claim stage and damage details and logs them for your team. It never gives coverage advice; insurance questions go to your people."),
 ("Dispatch and after-hours triage", "All trades", "Sorts after-hours calls by urgency, books routine work for the morning and pages your on-call tech only when it's an emergency."),
 ("Appointment reminder agent", "All trades", "Confirms visits, sends reminders and 'on the way' texts, and reschedules automatically when needed."),
 ("Financing follow-up agent", "HVAC", "Follows up on replacement quotes with your financing options and helps homeowners take the next step."),
 ("Recruiting agent", "All trades", "Screens tech and installer applicants and books interviews, so hiring doesn't stall in busy season."),
]

TOOLS = ["ServiceTitan", "Housecall Pro", "Jobber", "FieldEdge", "AccuLynx", "JobNimbus", "Google Local Services Ads", "Google Business Profile", "Meta Ads", "CallRail"]

FAQ = [
 ("general", "General", [
  ("Who do you work with?", "Only HVAC and roofing companies in the US. That focus is the point: everything we build, write and test is for your trades, your seasons and your customers."),
  ("What do you actually do?", "We build and run your whole online presence: your website and brand, Google and Maps, paid ads and social media, plus everything that happens after a customer reaches out, like answering calls, following up on leads and estimates, booking jobs and asking for reviews. One team, one plan, instead of five vendors."),
  ("Why one agency instead of separate vendors?", "When the website company, the ad agency, the answering service and the social media freelancer are all separate, nobody owns the result and you pay for the gaps between them. With one team, the ads, the answering and the follow-up are built to work together, and you have one number to watch: booked jobs."),
  ("Who will I actually work with?", "The same team that builds your system runs it. You won't be handed off to an account manager reading a script."),
 ]),
 ("programs", "Programs & investment", [
  ("Why don't you show prices?", "Because a 4-truck shop and a 40-truck company need very different things. After a 30-minute call you get a written plan and a clear number for the program that fits. No pressure either way."),
  ("Can I buy one service on its own?", "No. Our programs are sold as complete systems, because the pieces only work at their best together. Ads without fast answering waste money, and a new website without follow-up leaves jobs on the table."),
  ("Is there a long-term contract?", "No. After setup, programs run month to month. Your domain, website, ad accounts and data are yours."),
  ("Do you take a cut of our ad spend?", "No. Ad spend is paid directly to Google and Meta from your accounts. Our fee is separate and doesn't go up when your budget does."),
  ("Do you work with more than one company in the same market?", "We limit how many companies we take on in each market so we're never working against our own clients. Ask about your area on the call."),
 ]),
 ("ai", "AI receptionist & agents", [
  ("Will it sound like a robot?", "No. It uses a natural voice and your company's wording. Your team test-calls it before launch, and any caller can ask for a real person at any time."),
  ("What happens with emergencies like a gas smell?", "The AI follows your safety rules. Gas smells and CO alarms get safety instructions first, then your on-call tech is texted right away. You set the rules, and we test them with your team before launch."),
  ("Does it work with ServiceTitan, Housecall Pro or Jobber?", "We connect to the field service software and calendars you already use wherever they allow it, so booked jobs land where your dispatchers already look. We confirm your exact setup on the first call."),
  ("Does the AI give insurance advice to roofing customers?", "No. It collects claim details and books inspections. Coverage questions always go to your team."),
  ("Will it replace my CSRs?", "It's built to back them up, not replace them. It answers when they're busy, after hours and during surges, and handles the follow-up they never have time for."),
 ]),
 ("start", "Getting started", [
  ("What happens on the strategy call?", "We look at how you get jobs today, where calls and leads are being lost, and what your next stage of growth needs. You leave with a clear picture, whether or not we work together."),
  ("How fast are we live?", "Most companies have their AI receptionist and core follow-up live about 14 days after kickoff. Websites, ads and SEO roll out over the first 30 to 60 days."),
  ("What do you need from us?", "A kickoff session with you and your office lead, access to your accounts, and your answers to the questions customers ask most. We handle the rest."),
  ("What do I get after I book?", "A confirmation email with the meeting link right away, and a reminder before the call. If you need to reschedule, you can do it from the email."),
 ]),
]

# ---------------------------------------------------------------- nav
NAV = [
 ("Programs", "/programs/", [(p["name"], "/programs/%s/" % p["slug"], p["band"]) for p in PROGRAMS] + [("Compare all programs", "/programs/", None)]),
 ("Growth System", "/system/", [(s["name"], "/system/%s/" % s["slug"], s["k"]) for s in SYSTEM] + [("See the whole system", "/system/", None)]),
 ("HVAC", "/hvac/", [("Service & repair", "/hvac/#service", "No-heat and no-cool calls, booked fast"), ("Replacements", "/hvac/#replacement", "More high-ticket installs"), ("Maintenance plans", "/hvac/#plans", "Recurring revenue all year"), ("Commercial HVAC", "/hvac/#commercial", "Contracts and service agreements")]),
 ("Roofing", "/roofing/", [("Storm & insurance", "/roofing/#storm", "Be first after hail and wind"), ("Retail re-roofs", "/roofing/#retail", "Homeowners paying out of pocket"), ("Repairs & inspections", "/roofing/#repairs", "Small jobs that turn into big ones"), ("Commercial roofing", "/roofing/#commercial", "Property managers and owners")]),
 ("Process", "/process/", [("How we work", "/process/#steps", "From first call to full board"), ("The first 30 days", "/process/#first-30", "What happens, week by week"), ("What we report", "/process/#reporting", "Numbers that matter to owners"), ("Founding partner", "/process/#founding", "One HVAC spot open")]),
 ("FAQ", "/faq/", [(g[1], "/faq/#" + g[0], None) for g in FAQ]),
]

def header(active):
    items = []
    for label, href, subs in NAV:
        cur = ' aria-current="page"' if active == href else ""
        wide = " dd-wide" if len(subs) > 6 else ""
        links = []
        for t, h, sm in subs:
            if sm is None and t.startswith(("Compare", "See the whole")):
                links.append('<a class="dd-all" href="%s"><b>%s &rarr;</b></a>' % (h, E(t)))
            else:
                links.append('<a href="%s"><b>%s</b>%s</a>' % (h, E(t), "<small>%s</small>" % E(sm) if sm else ""))
        items.append('<li class="nav-i"><a class="nav-a" href="%s"%s>%s%s</a><div class="dd%s">%s</div></li>' % (href, cur, E(label), CHEV, wide, "".join(links)))
    mob = []
    for label, href, subs in NAV:
        mob.append('<details><summary>%s</summary><div class="sub"><a href="%s">%s overview</a>%s</div></details>' % (
            E(label), href, E(label), "".join('<a href="%s">%s</a>' % (h, E(t)) for t, h, sm in subs if not t.startswith(("Compare", "See the whole")))))
    return '''<div class="progress" aria-hidden="true"><span id="progress"></span></div>
<header class="hdr">
  <div class="wrap hdr-in">
    <a class="logo" href="/" aria-label="Intivist home"><img src="/logo-dark.png" alt="Intivist" width="411" height="150"></a>
    <nav aria-label="Main"><ul class="nav" style="list-style:none">%s</ul></nav>
    <div class="hdr-cta">
      <a class="btn btn-line btn-sm" href="/contact/">%s<span>Talk to us</span></a>
      <a class="btn btn-sm" href="/book/">Book a call</a>
    </div>
    <button class="burger" id="burger" aria-label="Open menu" aria-expanded="false" aria-controls="mnav"><span></span><span></span></button>
  </div>
</header>
<div class="mnav" id="mnav">%s
  <div class="m-cta"><a class="btn btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a><a class="btn btn-line btn-lg" href="/contact/">Talk to us</a></div>
</div>''' % ("".join(items), ICON["chat"].replace("<svg", '<svg class="ico"'), "".join(mob))

def footer():
    progs = "".join('<li><a href="/programs/%s/">%s</a></li>' % (p["slug"], E(p["name"])) for p in PROGRAMS)
    syst = "".join('<li><a href="/system/%s/">%s</a></li>' % (s["slug"], E(s["name"])) for s in SYSTEM)
    return '''<footer class="ftr">
  <div class="wrap">
    <div class="nl rv">
      <div><h3>The Full Board Brief</h3><p>One short email a month for HVAC and roofing owners: what's working in ads, answering and follow-up right now. No fluff. Unsubscribe any time.</p></div>
      <div><form class="nl-f" novalidate><label class="sr" for="nlEmail">Email address</label><input id="nlEmail" name="email" type="email" autocomplete="email" placeholder="you@yourcompany.com" required><input class="hp" type="text" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true"><button class="btn btn-cyan" type="submit">Subscribe</button></form><p class="form-out" role="status" hidden></p></div>
    </div>
    <div class="ftr-g">
      <div>
        <a class="ftr-logo" href="/" aria-label="Intivist home"><img src="/logo-dark.png" alt="Intivist" width="411" height="150" loading="lazy"></a>
        <p>The growth partner for HVAC and roofing companies. Website, AI receptionist, AI agents, automations, ads and social media, run by one team.</p>
        <a class="btn btn-cyan" href="/book/">Book a call <span class="arr">&rarr;</span></a>
      </div>
      <div><h4>Programs</h4><ul>%s<li><a href="/programs/">Compare programs</a></li></ul></div>
      <div><h4>Growth System</h4><ul>%s</ul></div>
      <div><h4>Industries</h4><ul><li><a href="/hvac/">HVAC</a></li><li><a href="/roofing/">Roofing</a></li></ul><h4 style="margin-top:28px">Company</h4><ul><li><a href="/process/">Process</a></li><li><a href="/process/#founding">Founding partner</a></li><li><a href="/faq/">FAQ</a></li></ul></div>
      <div><h4>Contact</h4><ul><li><a href="/book/">Book a call</a></li><li><a href="/contact/">Talk to us</a></li><li><a href="mailto:info@intivist.com">info@intivist.com</a></li></ul></div>
    </div>
    <div class="ftr-base"><p>&copy; <span data-yr>2026</span> Intivist. All rights reserved. &middot; <a href="/privacy/">Privacy</a></p><p>Photos: Unsplash &middot; Video: Mixkit</p></div>
  </div>
</footer>
<div class="mbar" id="mbar"><a class="btn btn-cyan" href="/book/">Book a call</a><a class="btn btn-line w" href="/contact/">Talk to us</a></div>''' % (progs, syst)

def page(path, title, desc, body, active=None, schema=None, preload=None):
    canon = SITE + path
    xb_ = how_faq_block(path)
    if xb_:
        j_ = body.rfind('<section class="sec" style="padding-top:0"><div class="wrap"><div class="cta-band')
        body = body[:j_] + xb_ + body[j_:] if j_ >= 0 else body + xb_
    eb_ = edu_block(path)
    if eb_:
        if path == "/book/":
            body = body + eb_
        elif path == "/":
            i_ = body.find('<section class="sec" id="more">')
            body = body[:i_] + eb_ + body[i_:]
        else:
            i_ = body.find('</section>') + len('</section>')
            body = body[:i_] + eb_ + pain_block(path) + body[i_:]
    extra = ""
    if schema:
        extra = '<script type="application/ld+json">%s</script>\n' % json.dumps(schema, separators=(",", ":"))
    pre = ""
    if preload:
        pre = '<link rel="preload" as="image" href="%s" type="image/webp">\n' % preload
    doc = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#020B3A">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Intivist">
<meta property="og:url" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:image" content="%s/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://calendly.com">
<link rel="dns-prefetch" href="https://assets.calendly.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Sora:wght@600;700;800&display=swap">
%s<link rel="stylesheet" href="/css/site.css?v=4">
<script>document.documentElement.classList.add("js")</script>
%s</head>
<body>
<a class="skip" href="#main">Skip to content</a>
%s
<main id="main">
%s
</main>
%s
<script src="/js/site.js?v=4" defer></script>
</body>
</html>
''' % (E(title), E(desc), canon, canon, E(title), E(desc), SITE, pre, extra, header(active), body, footer())
    out = os.path.join(ROOT, path.strip("/"), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    if path.endswith(".html"):
        out = os.path.join(ROOT, path.strip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write(doc)
    return path

# ---------------------------------------------------------------- shared blocks
def cta_band(h="Ready to keep the board full?", p="Book a 30-minute strategy call. We'll look at where calls and leads are slipping today and what your next stage of growth needs.", learn=("/programs/", "Learn more")):
    return '''<section class="sec" style="padding-top:0"><div class="wrap"><div class="cta-band rv">
  <div><h2>%s</h2><p>%s</p></div>
  <div class="cta-row"><a class="btn btn-white btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a><a class="btn btn-line btn-lg" href="%s">%s</a></div>
</div></div></section>''' % (h, p, learn[0], learn[1])

def sub_hero(crumbs, eyebrow, h1, lead, media, learn=None, badge=None, ticks=None):
    cr = '<a href="/">Home</a>' + "".join('<span aria-hidden="true">/</span>%s' % (('<a href="%s">%s</a>' % (h, E(t))) if h else '<span>%s</span>' % E(t)) for t, h in crumbs)
    learn = learn or ("#more", "Learn more")
    if media.endswith(".mp4"):
        name = media[:-4]
        m = '<video muted loop playsinline preload="none" poster="/vid/%s.webp" data-lazy data-src="/vid/%s.mp4" aria-hidden="true"></video>' % (name, name)
    else:
        m = '<img src="/img/%s-800.webp" srcset="/img/%s-800.webp 800w, /img/%s-1600.webp 1600w" sizes="(max-width:1020px) 90vw, 480px" alt="" width="800" height="880">' % (media, media, media)
    b = '<div class="badge"><small>%s</small>%s</div>' % badge if badge else ""
    t = '<ul class="ticks">%s</ul>' % "".join("<li>%s</li>" % x for x in ticks) if ticks else ""
    return '''<section class="hero hero-sub">
  <div class="wrap hero-in">
    <div>
      <nav class="crumbs" aria-label="Breadcrumb">%s</nav>
      <p class="eyebrow">%s</p>
      <h1 class="h-xl split">%s</h1>
      <p class="lead rv">%s</p>
      <div class="cta-row rv"><a class="btn btn-cyan btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a><a class="btn btn-line btn-lg" href="%s">%s</a></div>
      %s
    </div>
    <div class="hvis rv">%s%s</div>
  </div>
</section>''' % (cr, eyebrow, h1, lead, learn[0], learn[1], t, m, b)

def prog_cards(compact=False):
    out = []
    for p in PROGRAMS:
        pop = " pop" if p.get("pop") else ""
        flag = '<span class="flag">Most popular</span>' if p.get("pop") else ""
        out.append('''<article class="prog tilt rv%s">%s<span class="band">%s</span><h3>%s</h3><p class="out">%s</p><ul>%s</ul><a class="tlink" href="/programs/%s/">Learn more</a></article>''' % (
            pop, flag, E(p["band"]), E(p["name"]), E(p["out"]), "".join("<li>%s</li>" % E(b) for b in p["bullets"]), p["slug"]))
    return '<div class="progs">%s</div>' % "".join(out)

def sys_cards():
    out = []
    for i, s in enumerate(SYSTEM):
        out.append('<a class="sc rv" href="/system/%s/"><span class="ic">%s</span><span class="k">%s</span><h3>%s</h3><p>%s</p><span class="tlink">Learn more</span></a>' % (
            s["slug"], ICON[s["icon"]], E(s["k"]), E(s["name"]), E(s["short"])))
    out.append('<a class="sc wide rv" href="/programs/"><span class="ic">%s</span><span class="k">All of it, together</span><h3>One team runs the whole system</h3><p>Every piece is included in our programs and built to work with the others: the ads bring the lead, the receptionist answers it, the agents follow up and the automations finish the job.</p><span class="tlink">See the programs</span></a>' % ICON["users"])
    return '<div class="sysg">%s</div>' % "".join(out)

def demo_block(dark=True):
    return '''<section class="sec dark" id="demo">
  <div class="wrap demo">
    <div>
      <p class="eyebrow rv">Hear it for yourself</p>
      <h2 class="h-l rv">Your AI receptionist, <span class="acc">answering a real call.</span></h2>
      <p class="lead rv" style="margin-top:18px">This is a working sample for a made-up company, Summit Heating &amp; Air. Ask it anything a homeowner would, by voice or text, and watch it book the visit.</p>
      <ul class="dpoints rv">
        <li><span class="n">01</span><div><b>Answers like your best CSR</b><span>Your prices, service area, financing and plans, in your wording.</span></div></li>
        <li><span class="n">02</span><div><b>Books the job</b><span>Offers real openings and puts the visit on your board.</span></div></li>
        <li><span class="n">03</span><div><b>Knows when to get a person</b><span>Emergencies and special requests go straight to your team.</span></div></li>
      </ul>
      <div class="cta-row rv"><button class="btn btn-cyan btn-lg" type="button" data-start-demo>Play a sample call <span class="arr">&#9654;</span></button><a class="btn btn-line btn-lg" href="/system/ai-receptionist/">Learn more</a></div>
    </div>
    <div class="rv">
      <div class="phone">
        <div class="talk" role="region" aria-label="AI receptionist demo">
          <div class="talk-h">
            <span class="talk-av">%s</span>
            <div><p class="talk-name">Summit Heating &amp; Air</p><p class="talk-status"><span class="live"></span><span id="talkState">Online now. Ask me anything</span></p></div>
            <button class="sound" id="soundBtn" type="button" aria-pressed="true" title="Voice on or off"><span class="sr">Toggle voice</span>
              <svg class="on" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 5 6 9H2v6h4l5 4zM15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/></svg>
              <svg class="off" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 5 6 9H2v6h4l5 4zM23 9l-6 6M17 9l6 6"/></svg></button>
          </div>
          <div class="talk-log" id="talkLog" aria-live="polite"></div>
          <div class="chips" id="chips"></div>
          <form class="talk-in" id="talkForm" autocomplete="off">
            <button type="button" class="mic" id="micBtn" aria-label="Ask out loud"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5"/></svg></button>
            <label class="sr" for="talkText">Type a question</label>
            <input id="talkText" type="text" placeholder="Ask about AC repair, roofs, pricing..." maxlength="160">
            <button class="send" type="submit" aria-label="Send"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2 11 13M22 2l-7 20-4-9-9-4z"/></svg></button>
          </form>
        </div>
      </div>
      <p class="demo-note">Sample company and prices for demonstration only.</p>
    </div>
  </div>
</section>''' % ICON["wave"]

def calc_block():
    return '''<section class="sec tint" id="calc">
  <div class="wrap calc">
    <div>
      <p class="eyebrow rv">The math on missed calls</p>
      <h2 class="h-l rv">What unanswered calls <span class="acc">cost you each month.</span></h2>
      <p class="lead rv" style="margin-top:18px">Move the sliders to match your shop. Use your own numbers: average ticket, how many calls go to voicemail, and how many of those would have booked.</p>
      <div class="cta-row rv" style="margin-top:28px"><a class="btn btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a><a class="btn btn-line btn-lg" href="/system/ai-receptionist/">Learn more</a></div>
    </div>
    <div class="calc-box rv">
      <div class="rng"><label for="rMiss">Missed calls per week<b id="vMiss">15</b></label><input type="range" id="rMiss" min="1" max="60" value="15"></div>
      <div class="rng"><label for="rClose">Would have booked<b id="vClose">40%%</b></label><input type="range" id="rClose" min="10" max="80" value="40" step="5"></div>
      <div class="rng"><label for="rTicket">Average ticket<b id="vTicket">$450</b></label><input type="range" id="rTicket" min="150" max="15000" value="450" step="50"></div>
      <div class="calc-out"><p class="muted">Revenue going to competitors each month</p><p class="calc-n" id="calcOut">$11,691</p><p class="calc-fine">Before counting the maintenance plans, replacements and referrals those customers would have brought.</p></div>
    </div>
  </div>
</section>'''

def founding_block():
    return '''<section class="sec black" id="founding">
  <div class="wrap found">
    <div>
      <p class="eyebrow rv">Founding partner offer</p>
      <h2 class="h-l rv">One HVAC company gets its <span class="acc">Talking Website built free.</span></h2>
      <p class="lead rv" style="margin-top:18px;color:rgba(255,255,255,.8)">We're choosing one HVAC company to be our first case study. You get a new website with the AI receptionist built in, live at no cost. We get your numbers and your story. Once the spot is taken, it's gone.</p>
      <div class="cta-row rv" style="margin-top:28px"><a class="btn btn-cyan btn-lg" href="/book/?plan=founding">Apply for the spot <span class="arr">&rarr;</span></a><a class="btn btn-line btn-lg" href="/process/#founding">Learn more</a></div>
    </div>
    <div class="found-card rv">
      <p class="eyebrow">How it works</p>
      <ul><li>For US HVAC companies running at least 3 trucks</li><li>New website, AI receptionist on your phone and site, calendar booking</li><li>We ask for honest feedback and permission to share your results</li></ul>
      <p class="fine">One spot only. We'll confirm fit on a 30-minute call.</p>
    </div>
  </div>
</section>'''

def faq_items(items, open_first=False):
    return "".join('<details class="qa rv"%s><summary>%s</summary><div class="ans"><p>%s</p></div></details>' % (" open" if (open_first and i == 0) else "", E(q), E(a)) for i, (q, a) in enumerate(items))

def tools_strip():
    t = "".join("<span>%s</span>" % E(x) for x in TOOLS)
    return '<div class="strip"><div class="wrap strip-in"><p class="strip-h">Works alongside the tools you already run</p><div class="mq"><div class="mq-t">%s%s</div></div></div></div>' % (t, t.replace("<span>", '<span aria-hidden="true">'))


# ---------------------------------------------------------------- education videos (owner records these himself)
# Drop a file at src/vid/edu/<key>.mp4 (and optional <key>.jpg poster) and rebuild: the slot switches from placeholder to the real video.
EDU = {
 "/": ("home", "Watch first", 'Why HVAC &amp; roofing owners <span class="acc">switch to one partner.</span>', "A short walk-through of how we work, what we build and run for you, and how you'll know it's paying off.", ["Where most shops lose calls and leads", "What one team replaces", "What your first 30 days look like"]),
 "/programs/": ("programs", "Watch: choosing a program", 'Which program <span class="acc">fits your stage?</span>', "How the four programs differ, and how to tell which one matches where your company is today.", ["What changes at each revenue stage", "What's included in every program", "Why we don't sell single services"]),
 "/system/": ("system", "Watch: the system", 'How the growth system <span class="acc">works together.</span>', "How a homeowner goes from finding you on Google to a booked, paid job, and what we run at every step.", ["Found: website, Google, ads, social", "Answered and booked: AI receptionist", "Followed up: agents and automations"]),
 "/hvac/": ("hvac", "Watch: for HVAC owners", 'How we grow <span class="acc">HVAC companies.</span>', "What we do differently for HVAC: emergency calls, replacements, maintenance plans and the slow season.", ["Answering no-heat and no-cool calls first", "Closing more replacement quotes", "Growing maintenance plans"]),
 "/roofing/": ("roofing", "Watch: for roofing owners", 'How we grow <span class="acc">roofing companies.</span>', "What we do differently for roofing: storm surges, inspections, retail re-roofs and estimate follow-up.", ["Handling the surge after a storm", "Booking inspections around the clock", "Following up until the contract is signed"]),
 "/process/": ("process", "Watch: what happens next", 'What working with us <span class="acc">looks like.</span>', "From the strategy call to your first monthly report, step by step.", ["The strategy call and written plan", "Kickoff and launch", "Monthly reporting and improvements"]),
 "/faq/": ("faq", "Watch: common questions", 'The questions owners <span class="acc">ask us most.</span>', "Straight answers on pricing, contracts, the AI receptionist and getting started.", ["Why we don't publish prices", "How the AI handles emergencies", "What we need from you"]),
 "/book/": ("book", "Before your call", 'What to expect <span class="acc">on the call.</span>', "A quick look at what we'll cover in 30 minutes and what you'll get afterwards.", ["What we'll look at together", "What we'll ask you", "What you get after the call"]),
}
for _p in PROGRAMS:
    EDU["/programs/%s/" % _p["slug"]] = ("program-" + _p["slug"], "Watch: " + _p["name"], 'Inside the <span class="acc">%s program.</span>' % E(_p["name"]), "Who %s is for, what we build and run, and what the first 90 days look like." % _p["name"], ["Who it's built for", "What's included", "How we measure success"])
for _s in SYSTEM:
    EDU["/system/%s/" % _s["slug"]] = ("system-" + _s["slug"], "Watch: " + _s["name"], '%s, <span class="acc">explained.</span>' % E(_s["name"]), "What it is, how it works for HVAC and roofing companies, and how it fits the rest of the system.", ["What it does for you", "How we set it up", "What you'll see each month"])

PLAY = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.6-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5z"/></svg>'

def extra_blocks(path):
    x = EXTRA.get(path)
    if not x: return ""
    o = ""
    return o

def pain_block(path):
    x = EXTRA.get(path)
    if not x: return ""
    return '<section class="sec"><div class="wrap"><div class="sec-h"><p class="eyebrow rv">The problem</p><h2 class="h-l rv">Sound <span class="acc">familiar?</span></h2></div><div class="pain">%s</div></div></section>' % "".join('<article class="pain-c rv"><span class="x">&times;</span><h3>%s</h3><p>%s</p></article>' % (E(a), E(b)) for a, b in x["pain"])

def how_faq_block(path):
    x = EXTRA.get(path)
    if not x: return ""
    o = '<section class="sec tint"><div class="wrap"><div class="sec-h"><p class="eyebrow rv">How it works</p><h2 class="h-l rv">Three steps. <span class="acc">One team.</span></h2></div><div class="how">%s</div></div></section>' % "".join('<article class="how-c rv"><h3>%s</h3><p>%s</p></article>' % (E(a), E(b)) for a, b in x["how"])
    o += '<section class="sec"><div class="wrap-n"><div class="sec-h c"><p class="eyebrow rv">Questions</p><h2 class="h-l rv">Straight answers.</h2></div><div class="faq">%s</div></div></section>' % faq_items(x["faq"], True)
    return o

def edu_block(path):
    if path not in EDU: return ""
    key, eb, h, lead, pts = EDU[path]
    mp4 = os.path.join(ROOT, "vid", "edu", key + ".mp4")
    if os.path.exists(mp4):
        poster = ' poster="/vid/edu/%s.jpg"' % key if os.path.exists(os.path.join(ROOT, "vid", "edu", key + ".jpg")) else ""
        media = '<div class="edu-v" data-edu><video preload="metadata" playsinline%s src="/vid/edu/%s.mp4"></video><button class="edu-play" type="button" aria-label="Play video">%s</button></div>' % (poster, key, PLAY)
    else:
        media = '<div class="edu-v edu-ph" aria-hidden="true"><span class="edu-play">%s</span><span class="edu-tag">Video coming soon</span><img src="/logo-dark.png" alt="" class="edu-logo" width="411" height="150" loading="lazy"></div>' % PLAY
    return '''<section class="sec edu"><div class="wrap edu-in">
  <div><p class="eyebrow rv">%s</p><h2 class="h-l rv">%s</h2><p class="lead rv" style="margin-top:16px">%s</p>
  <ul class="edu-pts rv">%s</ul></div>
  <div class="rv">%s</div>
</div></section>''' % (eb, h, E(lead), "".join("<li>%s</li>" % E(x) for x in pts), media)

# ---------------------------------------------------------------- pages
built = []

# HOME
home = '''<section class="hero">
  <div class="wrap hero-in">
    <div>
      <p class="pill rv"><span class="dot"></span>Founding partner spot open for one HVAC company</p>
      <p class="eyebrow rv">HVAC &amp; roofing growth agency</p>
      <h1 class="h-xl split">The growth partner for <span class="acc">HVAC &amp; roofing companies</span></h1>
      <p class="lead rv">Website, AI receptionist, AI agents, automations, paid ads and social media, <b>built and run by one team</b>. One partner instead of five vendors, and one plan to keep your board full in every season.</p>
      <div class="cta-row rv"><a class="btn btn-cyan btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a><a class="btn btn-line btn-lg" href="/system/">Learn more</a></div>
      <ul class="ticks rv"><li>Only HVAC &amp; roofing</li><li>Month to month after setup</li><li>No cut of your ad spend</li></ul>
    </div>
    <div class="ivis rv" aria-hidden="true">
      <div class="iv-v" data-depth="10"><video autoplay muted loop playsinline poster="/vid/install.webp" src="/vid/install.mp4"></video></div>
      <div class="iv-dot" data-depth="22"><video autoplay muted loop playsinline poster="/vid/rooftop-hvac.webp" src="/vid/rooftop-hvac.mp4"></video></div>
      <svg class="iv-sw" viewBox="0 0 200 260" fill="none" data-depth="30"><defs><linearGradient id="sw" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#003AD3"/><stop offset=".6" stop-color="#00C5E8"/><stop offset="1" stop-color="#9ff0ff"/></linearGradient></defs><path d="M20 250C60 160 110 70 190 10" stroke="url(#sw)" stroke-width="16" stroke-linecap="round" pathLength="1"/><path d="M40 252C76 190 112 140 160 92" stroke="url(#sw)" stroke-width="10" stroke-linecap="round" pathLength="1" opacity=".8"/></svg>
      <div class="iv-card iv-c1" data-depth="34"><p class="tag"><i></i>Booked by AI &middot; 2:14 AM</p><b>No-heat call, furnace</b>Tomorrow 7:30 AM, on the board</div>
      <div class="iv-card iv-c2" data-depth="26"><p class="tag"><i></i>Estimate follow-up</p><b>Replacement quote: approved</b>Comfort advisor notified</div>
    </div>
  </div>
</section>
''' + tools_strip() + '''
<section class="sec" id="more">
  <div class="wrap">
    <div class="sec-h c">
      <p class="eyebrow rv">Why one partner</p>
      <h2 class="h-l rv">Five vendors. Five invoices. <span class="acc">Nobody owns the result.</span></h2>
      <p class="lead rv">Most HVAC and roofing companies pay a web company, an ad agency, an answering service, a social media freelancer and a software consultant. None of them talk to each other, and the jobs fall through the gaps between them.</p>
    </div>
    <div class="gap">
      <div class="gap-col gap-old rv-l">
        <h3>How it usually works</h3><p>Separate vendors, separate goals.</p>
        <ul class="vend">
          <li><span class="ic">%(web)s</span>Website company<small>Built it, then gone</small></li>
          <li><span class="ic">%(ads)s</span>Ad agency<small>Reports clicks, not jobs</small></li>
          <li><span class="ic">%(phone)s</span>Answering service<small>Takes messages</small></li>
          <li><span class="ic">%(social)s</span>Social media freelancer<small>Posts stock photos</small></li>
          <li><span class="ic">%(auto)s</span>CRM consultant<small>Half set up</small></li>
        </ul>
      </div>
      <div class="gap-col gap-new rv">
        <h3>How it works with Intivist</h3><p>One team, one plan, one number to watch: booked jobs.</p>
        <ul class="one">
          <li><div><b>Everything customers see</b><span>Website, Google and Maps, ads and social media, all saying the same thing.</span></div></li>
          <li><div><b>Everything after they reach out</b><span>Answering, follow-up, booking, reminders and reviews, handled the same way every time.</span></div></li>
          <li><div><b>One team accountable</b><span>The people who run your ads also make sure the leads get answered and booked.</span></div></li>
          <li><div><b>Less to manage, less wasted spend</b><span>One partner to call, one report to read, and no paying twice for work that overlaps.</span></div></li>
        </ul>
      </div>
    </div>
  </div>
</section>

<section class="sec tint">
  <div class="wrap">
    <div class="sec-h">
      <p class="eyebrow rv">Growth programs</p>
      <h2 class="h-l rv">A program for every <span class="acc">stage of your company.</span></h2>
      <p class="lead rv">Programs are built around where you are and where you're headed, not a menu of services. Each one includes everything at the level before it.</p>
    </div>
    %(progs)s
    <p class="note rv"><b>Programs are complete systems, not single services.</b> Pricing is shared after a strategy call, in writing.</p>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-h">
      <p class="eyebrow rv">The growth system</p>
      <h2 class="h-l rv">Everything customers see. <span class="acc">Everything that happens after.</span></h2>
      <p class="lead rv">Your website, Google, ads and social bring the customer in. Your AI receptionist, agents and automations make sure they're answered, followed up and booked. We build and run all of it.</p>
    </div>
    %(sys)s
  </div>
</section>
''' % dict(ICON, progs=prog_cards(), sys=sys_cards())
home += demo_block()
home += calc_block()
home += '''
<section class="sec">
  <div class="wrap">
    <div class="sec-h c">
      <p class="eyebrow rv">Two trades. Nothing else.</p>
      <h2 class="h-l rv">Built around how <span class="acc">your customers actually call.</span></h2>
      <p class="lead rv">Homeowners don't search for "home services." They search "AC not cooling" on a July evening and "roof leaking after storm" the morning after hail. Everything we build is set up for those moments.</p>
    </div>
    <div class="trades">
      <a class="trade rv" href="/hvac/"><video muted loop playsinline preload="none" poster="/vid/rooftop-hvac.webp" data-lazy data-src="/vid/rooftop-hvac.mp4" aria-hidden="true"></video><span class="band">HVAC</span><h3>For HVAC companies</h3><p>No-heat and no-cool calls answered first, more replacements closed and maintenance plans that renew.</p><div class="tags"><span>Service &amp; repair</span><span>Replacements</span><span>Maintenance plans</span><span>Commercial</span></div><span class="tlink">Learn more</span></a>
      <a class="trade rv" href="/roofing/"><video muted loop playsinline preload="none" poster="/vid/storm-cell.webp" data-lazy data-src="/vid/storm-cell.mp4" aria-hidden="true"></video><span class="band">Roofing</span><h3>For roofing companies</h3><p>Ready before the storm hits, first to book inspections after it, and every estimate followed up until it's signed.</p><div class="tags"><span>Storm &amp; insurance</span><span>Retail re-roofs</span><span>Repairs</span><span>Commercial</span></div><span class="tlink">Learn more</span></a>
    </div>
  </div>
</section>

<section class="sec tint">
  <div class="wrap">
    <div class="sec-h">
      <p class="eyebrow rv">How we work</p>
      <h2 class="h-l rv">From first call <span class="acc">to a full board.</span></h2>
    </div>
    <div class="steps">
      <article class="step rv"><span class="k">Day 1</span><h3>Strategy call</h3><p>30 minutes on how you get jobs today, where they slip and what your next stage needs.</p></article>
      <article class="step rv"><span class="k">Week 1</span><h3>Plan and kickoff</h3><p>A written plan, then a kickoff with you and your office lead to capture how your business runs.</p></article>
      <article class="step rv"><span class="k">Weeks 2 to 3</span><h3>Build and test</h3><p>Receptionist, follow-up and booking go live first. Your team test-calls everything before launch.</p></article>
      <article class="step rv"><span class="k">Every month</span><h3>Run and improve</h3><p>Website, ads, SEO and social roll out, and every channel is tuned to booked jobs.</p></article>
    </div>
    <div class="cta-row rv" style="margin-top:32px;justify-content:center"><a class="btn btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a><a class="btn btn-line btn-lg" href="/process/">Learn more</a></div>
  </div>
</section>
'''
home += founding_block()
home += '''
<section class="sec">
  <div class="wrap-n">
    <div class="sec-h c"><p class="eyebrow rv">FAQ</p><h2 class="h-l rv">Straight answers.</h2></div>
    <div class="faq">%s</div>
    <div class="cta-row rv" style="margin-top:28px;justify-content:center"><a class="btn btn-line btn-lg" href="/faq/">See all questions</a></div>
  </div>
</section>
''' % faq_items([FAQ[0][2][1], FAQ[1][2][0], FAQ[1][2][2], FAQ[2][2][0], FAQ[3][2][1]], True)
home += cta_band()
built.append(page("/", "Intivist | Growth Partner for HVAC & Roofing Companies",
    "Intivist builds and runs the whole online presence for HVAC and roofing companies: website, AI receptionist, AI agents, automations, paid ads and social media. One team, one plan.",
    home, schema={"@context": "https://schema.org", "@type": "ProfessionalService", "name": "Intivist", "url": SITE + "/", "logo": SITE + "/logo-dark.png", "email": "info@intivist.com", "areaServed": {"@type": "Country", "name": "United States"}, "description": "Growth agency for HVAC and roofing companies."}, preload="/vid/install.webp"))

# PROGRAMS overview
body = sub_hero([("Programs", None)], "Growth programs", 'Programs built around <span class="acc">outcomes, not services.</span>',
    "Choose the program that matches your stage. Each one is a complete system run by one team, and each includes everything in the program before it.",
    "brazing", ("#compare", "Learn more"), ("Sold as complete systems", "Month to month after setup"))
body += '<section class="sec" id="compare"><div class="wrap"><div class="sec-h"><p class="eyebrow rv">Compare programs</p><h2 class="h-l rv">Find your <span class="acc">stage.</span></h2></div>%s<p class="note rv"><b>Not sure which fits?</b> That\'s what the strategy call is for. Pricing is shared after the call, in writing.</p></div></section>' % prog_cards()
rows = [("Website & brand refresh", "Included", "Included", "Included", "Multi-location"), ("AI receptionist, 24/7", "Included", "Included", "Included", "All branches"),
        ("Speed-to-lead & missed-call text-back", "Included", "Included", "Included", "Included"), ("Google Business Profile & Local Services Ads", "Included", "Included", "Included", "Every location"),
        ("Google Search & Meta ads", "", "Included", "Included", "Included"), ("Estimate follow-up agent", "", "Included", "Included", "Included"),
        ("Maintenance plan & reactivation campaigns", "", "Included", "Included", "Included"), ("Social media", "", "Included", "Included", "Included"),
        ("Local SEO with service-area pages", "", "", "Included", "Included"), ("Seasonal & storm surge playbooks", "", "", "Included", "Included"),
        ("Quarterly content day", "", "", "Included", "Included"), ("Custom AI agents & dedicated automation engineer", "", "", "", "Exclusive"),
        ("Strategy calls", "Monthly", "Bi-weekly", "Weekly (first 90 days)", "Dedicated team")]
tr = "".join("<tr><th scope=\"row\">%s</th>%s</tr>" % (E(r[0]), "".join("<td>%s</td>" % (("<span class=\"yes\">%s</span>" % E(c)) if c else "<span class=\"no\">&ndash;</span>") for c in r[1:])) for r in rows)
body += '''<section class="sec tint"><div class="wrap"><div class="sec-h"><p class="eyebrow rv">Side by side</p><h2 class="h-l rv">What's in <span class="acc">each program.</span></h2></div>
<div class="tbl rv"><table><thead><tr><th scope="col">What's included</th>%s</tr></thead><tbody>%s</tbody></table></div></div></section>''' % ("".join('<th scope="col"><a href="/programs/%s/">%s</a><small>%s</small></th>' % (p["slug"], E(p["name"]), E(p["band"])) for p in PROGRAMS), tr)
body += cta_band("Not sure which program fits?", "Book a 30-minute call. We'll look at your numbers together and recommend the right stage, even if it's not the biggest one.", ("/faq/#programs", "Read the FAQ"))
built.append(page("/programs/", "Growth Programs for HVAC & Roofing | Intivist", "Four growth programs for HVAC and roofing companies, built around your stage: Full Board, Fleet Builder, Market Leader and Territory Owner.", body, "/programs/"))

# PROGRAM pages
for i, p in enumerate(PROGRAMS):
    excl = '<p class="note" style="text-align:left"><span class="excl">Exclusive</span> %s</p>' % E(p["exclusive"]) if p.get("exclusive") else ""
    nxt = PROGRAMS[i + 1] if i + 1 < len(PROGRAMS) else None
    body = sub_hero([("Programs", "/programs/"), (p["name"], None)], p["band"], '%s <span class="acc">program</span>' % E(p["name"]), E(p["out"]) + " " + E(p["who"].split(". ")[0]) + ".",
        p["img"] + (".mp4" if p["img"] == "crew" else ""), ("#included", "Learn more"), ("Program", p["name"] + " &middot; " + E(p["band"])))
    body += '''<section class="sec" id="included"><div class="wrap">
  <div class="split2" style="margin-bottom:72px;align-items:start">
    <div><p class="eyebrow rv">Who it's for</p><h2 class="h-l rv">Built for <span class="acc">your stage.</span></h2></div>
    <div><p class="lead rv">%s</p></div>
  </div>
  <div class="sec-h"><p class="eyebrow rv">What's included</p><h2 class="h-m rv">Everything we build and run for you.</h2></div>
  <div class="cols3">
    <div class="box rv"><p class="k">What customers see</p><h3>Your presence</h3><ul>%s</ul></div>
    <div class="box dk rv"><p class="k">Behind the scenes</p><h3>Your answering &amp; follow-up</h3><ul>%s</ul></div>
    <div class="box rv"><p class="k">How we keep improving</p><h3>Your strategy</h3><ul>%s</ul></div>
  </div>
  %s
</div></section>''' % (E(p["who"]), "".join("<li>%s</li>" % E(x) for x in p["see"]), "".join("<li>%s</li>" % E(x) for x in p["behind"]), "".join("<li>%s</li>" % E(x) for x in p["improve"]), excl)
    body += '''<section class="sec tint"><div class="wrap split2">
  <div><p class="eyebrow rv">How it drives growth</p><h2 class="h-l rv">Why this works <span class="acc">at your size.</span></h2><p class="lead rv" style="margin-top:18px">%s</p></div>
  <div class="rv"><p class="eyebrow">What to expect</p><ol class="tl">
    <li><span class="k">Week 1</span><b>Kickoff and plan</b><span>Kickoff with you and your office lead. We capture your services, prices, rules and goals.</span></li>
    <li><span class="k">Weeks 2 to 3</span><b>Answering and follow-up go live</b><span>AI receptionist, speed-to-lead and booking, tested by your team before launch.</span></li>
    <li><span class="k">Days 30 to 60</span><b>Presence and demand roll out</b><span>Website, Google, ads and content launch in the order that pays back fastest.</span></li>
    <li><span class="k">Every month</span><b>Report, review, improve</b><span>We review the numbers with you and move budget and effort to what's booking jobs.</span></li>
  </ol></div>
</div></section>''' % E(p["growth"])
    body += '<section class="sec"><div class="wrap"><div class="sec-h"><p class="eyebrow rv">How we measure success</p><h2 class="h-l rv">The numbers <span class="acc">we report on.</span></h2></div><div class="kpis">%s</div>%s</div></section>' % (
        "".join('<div class="kpi rv"><b>%s</b><span>%s</span></div>' % (E(a), E(b)) for a, b in p["kpi"]),
        ('<div class="cta-row rv" style="margin-top:32px"><a class="tlink" href="/programs/%s/">Next stage: %s</a></div>' % (nxt["slug"], E(nxt["name"]))) if nxt else "")
    body += cta_band("Talk to us about %s" % E(p["name"]), "Book a 30-minute strategy call. We'll confirm the program fits and send you a written plan and number afterwards.", ("/programs/", "Compare programs")).replace('href="/book/"', 'href="/book/?plan=%s"' % p["slug"], 1)
    built.append(page("/programs/%s/" % p["slug"], "%s Program (%s) | Intivist" % (p["name"], p["band"]), "%s: %s For HVAC and roofing companies at %s." % (p["name"], p["out"], p["band"].lower()), body, "/programs/"))

# SYSTEM overview
body = sub_hero([("Growth System", None)], "The growth system", 'One system. <span class="acc">Every piece working together.</span>',
    "Seven parts, built and run by one team. The ads bring the lead, the receptionist answers it, the agents follow up and the automations finish the job, while your website, Google presence and social media make you the obvious choice.",
    "install.mp4", ("#parts", "Learn more"), ("Included in every program", "Built to work together"))
body += '<section class="sec" id="parts"><div class="wrap"><div class="sec-h"><p class="eyebrow rv">The parts</p><h2 class="h-l rv">What we build <span class="acc">and run for you.</span></h2></div>%s</div></section>' % sys_cards()
body += '''<section class="sec tint"><div class="wrap split2">
  <div class="media rv"><video muted loop playsinline preload="none" poster="/vid/office-call.webp" data-lazy data-src="/vid/office-call.mp4" aria-hidden="true"></video></div>
  <div><p class="eyebrow rv">How a lead moves through it</p><h2 class="h-l rv">From search <span class="acc">to paid invoice.</span></h2>
  <ol class="tl rv" style="margin-top:28px">
    <li><b>Found</b><span>A homeowner finds you on Google, Maps, an ad or social media.</span></li>
    <li><b>Answered</b><span>They call or message. Your AI receptionist answers in seconds, day or night.</span></li>
    <li><b>Booked</b><span>The visit goes on your calendar, and the customer gets a confirmation.</span></li>
    <li><b>Followed up</b><span>Estimates, plans and reviews are followed up automatically.</span></li>
    <li><b>Measured</b><span>You see which channel brought the job and what it cost.</span></li>
  </ol></div>
</div></section>'''
body += demo_block()
body += cta_band()
built.append(page("/system/", "The Growth System for HVAC & Roofing | Intivist", "Website and brand, AI receptionist, AI agents, automations, paid ads, social media and local SEO, built and run by one team for HVAC and roofing companies.", body, "/system/"))

# SYSTEM component pages
for s in SYSTEM:
    body = sub_hero([("Growth System", "/system/"), (s["name"], None)], s["k"], E(s["name"]).replace("&amp;", '<span class="acc">&amp;</span>') if "&" in s["name"] else '%s' % E(s["name"]),
        E(s["lead"]), s["vid"] + ".mp4", ("#details", "Learn more"), ("Included in", "Every Intivist program"))
    if s["slug"] == "ai-agents":
        inner = '<div class="agents">%s</div>' % "".join('<article class="agent rv"><span class="t%s">%s</span><h3>%s</h3><p>%s</p></article>' % (" r" if tr_ == "Roofing" else "", E(tr_), E(n), E(d)) for n, tr_, d in AGENTS)
        head = '<div class="sec-h"><p class="eyebrow rv">The agents</p><h2 class="h-l rv">Each agent has <span class="acc">one job.</span></h2><p class="lead rv">We pick the agents your business needs and train them on your rules. Here are the ones HVAC and roofing companies use most.</p></div>'
    else:
        inner = '<div class="cols3">%s</div>' % "".join('<div class="box rv"><h3>%s</h3><p>%s</p></div>' % (E(a), E(b)) for a, b in s["points"])
        head = '<div class="sec-h"><p class="eyebrow rv">What you get</p><h2 class="h-l rv">What\'s <span class="acc">included.</span></h2></div>'
    body += '<section class="sec" id="details"><div class="wrap">%s%s</div></section>' % (head, inner)
    others = [o for o in SYSTEM if o["slug"] != s["slug"]]
    body += '''<section class="sec tint"><div class="wrap split2">
  <div><p class="eyebrow rv">Why it matters</p><h2 class="h-l rv">Why it matters <span class="acc">for HVAC &amp; roofing.</span></h2><p class="lead rv" style="margin-top:18px">%s</p>
  <div class="cta-row rv" style="margin-top:28px"><a class="btn btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a><a class="btn btn-line btn-lg" href="/programs/">See the programs</a></div></div>
  <div class="box rv"><p class="k">Works with the rest of the system</p><h3>The other parts</h3><div class="incl">%s</div></div>
</div></section>''' % (E(s["why"]), "".join('<a href="/system/%s/">%s</a>' % (o["slug"], E(o["name"])) for o in others))
    if s["slug"] == "ai-receptionist":
        body += demo_block()
    body += cta_band()
    built.append(page("/system/%s/" % s["slug"], "%s for HVAC & Roofing Companies | Intivist" % s["name"], s["short"], body, "/system/"))

# HVAC
def reel_block(slug, eb, h, p, chips):
    return '''<section class="sec reel-sec"><div class="wrap">
  <div class="sec-h c"><p class="eyebrow rv">%s</p><h2 class="h-l rv">%s</h2><p class="lead rv">%s</p></div>
  <div class="reel rv"><video muted loop playsinline preload="none" poster="/vid/%s-reel.webp" data-lazy data-src="/vid/%s-reel.mp4" aria-hidden="true"></video>
    <div class="reel-chips">%s</div></div>
</div></section>''' % (eb, h, E(p), slug, slug, "".join("<span>%s</span>" % c for c in chips))

def trade_page(path, name, h1, lead, vid, secs, title, desc, reel=None):
    b = sub_hero([(name, None)], name + " companies", h1, lead, vid, ("#" + secs[0][0], "Learn more"), (name, "Built for your seasons"))
    if reel: pass
    for i, (aid, eb, h, p, items, media) in enumerate(secs):
        cls = " tint" if i % 2 else ""
        med = '<div class="media rv"><video muted loop playsinline preload="none" poster="/vid/%s.webp" data-lazy data-src="/vid/%s.mp4" aria-hidden="true"></video></div>' % (media, media) if media else '<div class="box dk rv"><p class="k">What we build</p><ul>%s</ul></div>' % "".join("<li>%s</li>" % E(x) for x in items)
        txt = '<div><p class="eyebrow rv">%s</p><h2 class="h-l rv">%s</h2><p class="lead rv" style="margin-top:18px">%s</p>%s</div>' % (eb, h, E(p), ('<ul class="ticks rv" style="color:var(--ink-2);margin-top:22px;display:grid;gap:10px">%s</ul>' % "".join("<li>%s</li>" % E(x) for x in items)) if media else "")
        b += '<section class="sec%s" id="%s"><div class="wrap split2">%s%s</div></section>' % (cls, aid, med if i % 2 else txt, txt if i % 2 else med)
    b += '<section class="sec"><div class="wrap"><div class="sec-h"><p class="eyebrow rv">Programs</p><h2 class="h-l rv">Pick your <span class="acc">stage.</span></h2></div>%s</div></section>' % prog_cards()
    b += cta_band()
    return page(path, title, desc, b, path)

built.append(trade_page("/hvac/", "HVAC", 'Growth for <span class="acc">HVAC companies</span>',
    "Answer every no-heat and no-cool call first, close more replacements and grow the maintenance plans that carry you through the slow months.", "rooftop-hvac.mp4", [
    ("service", "Service &amp; repair", 'First to answer <span class="acc">when it breaks.</span>', "When the AC quits in July or the furnace stops in January, homeowners call until someone picks up. Your AI receptionist answers every time, follows your emergency rules, and books the visit before they dial the next company.",
     ["AI receptionist on your phones and website, 24/7", "Missed-call text-back and speed-to-lead", "After-hours triage that pages on-call only for real emergencies", "Google Local Services Ads and Maps for repair searches"], "install"),
    ("replacement", "Replacements", 'More installs from <span class="acc">the leads you already get.</span>', "Replacements are where the margin is, and where most quotes go quiet. The estimate follow-up agent works every open quote with your financing options, answers questions and tells your comfort advisor when a homeowner is ready.",
     ["Estimate follow-up agent with financing", "Search ads for replacement and new-system searches", "Retargeting for homeowners who got a quote", "Website pages for financing, rebates and brands you install"], None),
    ("plans", "Maintenance plans", 'Recurring revenue <span class="acc">that renews itself.</span>', "Maintenance plans smooth out the seasons and bring customers back to you instead of a competitor. Agents sign up members after service calls, book their tune-ups and handle renewals automatically.",
     ["Plan sign-up offers after every service call", "Spring and fall tune-up booking campaigns", "Automatic renewal reminders", "Reactivation campaigns to past customers before slow season"], "plans"),
    ("commercial", "Commercial HVAC", 'Win and keep <span class="acc">service agreements.</span>', "Commercial work runs on relationships and response time. We build the website pages, search presence and follow-up that put you in front of property managers and facility teams, and make sure every request gets a fast, professional answer.",
     ["Commercial service and agreement pages", "Search campaigns for commercial service", "Fast response routing for commercial requests", "Proposal follow-up agent"], None)],
    "HVAC Marketing, AI Receptionist & Ads | Intivist", "Growth for HVAC companies: AI receptionist for no-heat and no-cool calls, replacement estimate follow-up, maintenance plans, ads, SEO and websites.",
    ("hvac", "Built for HVAC", 'From the rooftop unit <span class="acc">to the booked call.</span>', "Your techs keep homes and buildings comfortable all year. We make sure the calls, the quotes and the plan renewals keep coming in just as steadily.", ["No-heat &amp; no-cool calls", "Replacements", "Maintenance plans", "Commercial service"])))

built.append(trade_page("/roofing/", "Roofing", 'Growth for <span class="acc">roofing companies</span>',
    "Be ready before the storm, first to book inspections after it, and follow up on every estimate until it's signed.", "storm-cell.mp4", [
    ("storm", "Storm &amp; insurance", 'First on the phone <span class="acc">after hail and wind.</span>', "When a storm rolls through, every homeowner in its path starts calling. Your AI receptionist handles the surge without a busy signal, books inspections around the clock, and the storm response agent reaches homeowners in the affected area. Claim details are collected for your team; coverage questions always go to your people.",
     ["Storm response campaigns across ads, text and email", "AI receptionist that handles surge call volume", "Claim intake agent that logs carrier and claim stage", "Inspection booking around the clock"], "storm-cell"),
    ("retail", "Retail re-roofs", 'Win the homeowners <span class="acc">paying out of pocket.</span>', "Retail customers compare three or four quotes and choose on trust and follow-up. We build that trust with real job photos, reviews and financing, and the estimate follow-up agent makes sure your quote is the one they remember.",
     ["Website with real project photos and financing", "Estimate follow-up agent", "Search and Meta ads for re-roof searches", "Review engine after every job"], None),
    ("repairs", "Repairs &amp; inspections", 'Small jobs that <span class="acc">turn into big ones.</span>', "Leak repairs and inspections are how many re-roofs start. We make sure those calls are answered and booked fast, and that every inspection gets a follow-up with clear next steps.",
     ["Speed-to-lead for repair requests", "Inspection reminders and follow-up", "Reactivation of past repair customers", "Google Business Profile and Maps for repair searches"], "drill"),
    ("commercial", "Commercial roofing", 'Stay in front of <span class="acc">property managers.</span>', "Commercial roofing is won with credibility and fast responses. We build the pages, search presence and follow-up that keep you in front of property managers and building owners.",
     ["Commercial roofing pages and project galleries", "Search campaigns for commercial roofing", "Proposal follow-up agent", "Maintenance program campaigns"], None)],
    "Roofing Marketing, Storm Response & AI Receptionist | Intivist", "Growth for roofing companies: storm response, inspection booking, estimate follow-up, ads, SEO and websites, with an AI receptionist that handles surge calls.",
    ("roofing", "Built for roofing", 'From the storm <span class="acc">to the signed contract.</span>', "When weather hits, demand jumps overnight. We make sure you're the roofer who answers first, books the inspection and follows up until the job is signed.", ["Storm response", "Inspections", "Retail re-roofs", "Commercial roofing"])))

# PROCESS
body = sub_hero([("Process", None)], "How we work", 'From first call <span class="acc">to a full board.</span>',
    "A clear process with no surprises. You know what happens each week, who's doing it and what you'll see at the end of every month.", "plans.mp4", ("#steps", "Learn more"), ("Typical timeline", "Answering live in about 14 days"))
body += '''<section class="sec" id="steps"><div class="wrap"><div class="sec-h"><p class="eyebrow rv">The steps</p><h2 class="h-l rv">How we <span class="acc">work together.</span></h2></div>
<div class="steps">
  <article class="step rv"><span class="k">Step 1</span><h3>Strategy call</h3><p>30 minutes on how you get jobs today, where they slip and what your next stage needs. You leave with a clear picture either way.</p></article>
  <article class="step rv"><span class="k">Step 2</span><h3>Written plan</h3><p>A plan for the program that fits, with the work, the timeline and a clear number. No pressure.</p></article>
  <article class="step rv"><span class="k">Step 3</span><h3>Kickoff</h3><p>A working session with you and your office lead: services, prices, service area, emergency rules and goals.</p></article>
  <article class="step rv"><span class="k">Step 4</span><h3>Build, launch, improve</h3><p>We build, your team tests, we launch. Then we report and improve every month.</p></article>
</div></div></section>
<section class="sec tint" id="first-30"><div class="wrap split2">
  <div><p class="eyebrow rv">The first 30 days</p><h2 class="h-l rv">What happens, <span class="acc">week by week.</span></h2><p class="lead rv" style="margin-top:18px">We launch the parts that protect revenue first, answering and follow-up, then roll out the parts that grow it.</p></div>
  <ol class="tl rv">
    <li><span class="k">Week 1</span><b>Kickoff and access</b><span>Kickoff session, account access, call recordings reviewed, plan confirmed.</span></li>
    <li><span class="k">Week 2</span><b>AI receptionist trained</b><span>Trained on your answers and rules. Your team test-calls it and we tune it until they're happy.</span></li>
    <li><span class="k">Week 3</span><b>Answering and follow-up live</b><span>Receptionist, missed-call text-back, speed-to-lead and booking go live.</span></li>
    <li><span class="k">Week 4</span><b>Presence and demand</b><span>Website build, Google Business Profile and ads start rolling out in priority order.</span></li>
  </ol>
</div></section>
<section class="sec" id="reporting"><div class="wrap"><div class="sec-h"><p class="eyebrow rv">What we report</p><h2 class="h-l rv">Numbers that <span class="acc">matter to owners.</span></h2><p class="lead rv">No vanity metrics. Every month you see what came in, what got booked and what it cost.</p></div>
<div class="kpis"><div class="kpi rv"><b>Booked jobs</b><span>By channel and by job type</span></div><div class="kpi rv"><b>Cost per booked job</b><span>What each channel really costs you</span></div><div class="kpi rv"><b>Answer rate &amp; speed</b><span>Every call and lead, day and night</span></div><div class="kpi rv"><b>Revenue by channel</b><span>From lead to paid invoice, where your software allows</span></div></div>
</div></section>'''
body += founding_block()
body += cta_band()
built.append(page("/process/", "How We Work | Intivist", "How Intivist works with HVAC and roofing companies: strategy call, written plan, kickoff, launch and monthly reporting.", body, "/process/"))

# FAQ
side = "".join('<a href="#%s">%s</a>' % (gid, E(gt)) for gid, gt, _ in FAQ)
groups = "".join('<div class="faq-grp" id="%s"><h2>%s</h2><div class="faq">%s</div></div>' % (gid, E(gt), faq_items(items)) for gid, gt, items in FAQ)
body = sub_hero([("FAQ", None)], "FAQ", 'Straight <span class="acc">answers.</span>', "The questions HVAC and roofing owners ask us most. Don't see yours? Ask it on a call.", "suburbs.mp4", ("#general", "Learn more"), ("Still unsure?", "Ask us on a 30-minute call"))
body += '<section class="sec"><div class="wrap faq-lay"><nav class="faq-side" aria-label="FAQ sections">%s</nav><div>%s</div></div></section>' % (side, groups)
body += cta_band("Still have a question?", "Ask it on a 30-minute strategy call. We'll answer straight, including if we're not the right fit.", ("/contact/", "Talk to us"))
built.append(page("/faq/", "FAQ | Intivist", "Answers to common questions from HVAC and roofing owners about Intivist programs, the AI receptionist, pricing and getting started.", body, "/faq/",
    schema={"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for _, _, it in FAQ for q, a in it]}))

# CONTACT (Talk to us)
body = '''<section class="hero hero-sub"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span>Talk to us</span></nav>
<p class="eyebrow">Talk to us</p><h1 class="h-xl split">Let's talk about <span class="acc">your business.</span></h1><p class="lead rv">The fastest way to get answers is a 30-minute strategy call. Pick a time that works for you, and you'll get a confirmation with the meeting link right away.</p></div></section>
<section class="sec"><div class="wrap">
  <div class="ways">
    <div class="way main rv"><span class="ic">%(cal)s</span><h3>Book a strategy call</h3><p>30 minutes on your calls, leads and next stage of growth. Tell us a little about your company, then pick a time.</p><a class="btn btn-cyan btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a></div>
    <div class="way rv"><span class="ic">%(wave)s</span><h3>Hear the AI receptionist</h3><p>Talk to a working sample, out loud or by text, and see how it answers and books a job.</p><a class="btn btn-line btn-lg" href="/system/ai-receptionist/#demo">Try the demo</a></div>
    <div class="way rv"><span class="ic">%(mail)s</span><h3>Send a message</h3><p>Prefer to write? Send a short note below and we'll reply within one business day.</p><a class="btn btn-line btn-lg" href="#message">Write to us</a></div>
  </div>
</div></section>
<section class="sec tint" id="message"><div class="wrap split2" style="align-items:start">
  <div><p class="eyebrow rv">Send a message</p><h2 class="h-l rv">We reply within <span class="acc">one business day.</span></h2><p class="lead rv" style="margin-top:18px">Your message goes straight to our team at info@intivist.com. For the quickest answers, book a call instead.</p>
  <div class="cta-row rv" style="margin-top:28px"><a class="btn btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a></div></div>
  <form class="sf rv" id="msgForm" novalidate>
    <div class="row2"><div class="field"><label for="mName">Your name</label><input id="mName" name="name" autocomplete="name" required></div><div class="field"><label for="mEmail">Email</label><input id="mEmail" name="email" type="email" autocomplete="email" required></div></div>
    <div class="row2"><div class="field"><label for="mCo">Company <span class="opt">(optional)</span></label><input id="mCo" name="company" autocomplete="organization"></div><div class="field"><label for="mPhone">Phone <span class="opt">(optional)</span></label><input id="mPhone" name="phone" type="tel" autocomplete="tel"></div></div>
    <div class="field"><label for="mMsg">Message</label><textarea id="mMsg" name="message" rows="5" required placeholder="Tell us about your company and what you'd like to fix"></textarea></div>
    <input class="hp" type="text" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true">
    <button class="btn btn-lg btn-block" type="submit">Send message <span class="arr">&rarr;</span></button>
    <p class="form-out" id="msgOut" role="status" hidden></p>
  </form>
</div></section>''' % ICON
built.append(page("/contact/", "Talk to Us | Intivist", "Talk to Intivist: book a 30-minute strategy call, hear the AI receptionist demo, or send us a message.", body, None))

# BOOK
def opts(name, items, kind="radio"):
    return '<div class="opts">%s</div>' % "".join('<label class="opt-c"><input type="%s" name="%s" value="%s"%s><span>%s</span></label>' % (kind, name, E(v), ' id="painOther"' if v == "Other" else "", E(v)) for v in items)
body = '''<section class="hero hero-sub" style="padding-bottom:clamp(40px,5vw,64px)"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span>Book a call</span></nav>
<p class="eyebrow">Book a strategy call</p><h1 class="h-xl split">Book your <span class="acc">strategy call.</span></h1><p class="lead rv">Four quick questions, then pick a time. It takes about a minute.</p></div></section>
<section class="sec" style="padding-top:clamp(40px,5vw,64px)"><div class="wrap bookg">
  <div>
    <p class="eyebrow rv">What to expect</p><h2 class="h-m rv">30 minutes. Straight answers.</h2>
    <ul class="next-list">
      <li class="rv"><span class="n">1</span><div><b>Tell us about your company</b><span>Trade, size and what's costing you jobs. It goes straight to our team.</span></div></li>
      <li class="rv"><span class="n">2</span><div><b>Pick a time</b><span>The calendar opens right after, with your details already filled in.</span></div></li>
      <li class="rv"><span class="n">3</span><div><b>Get your confirmation</b><span>You'll get a confirmation email with the meeting link right away, plus a reminder before the call.</span></div></li>
      <li class="rv"><span class="n">4</span><div><b>Get a written plan</b><span>After the call, a written plan and number for the program that fits. No pressure.</span></div></li>
    </ul>
  </div>
  <div>
  <div id="sfWrap">
  <p class="pill-c" id="planChip" hidden>Interested in: <b></b></p>
  <form class="sf" id="bookForm" novalidate>
    <div class="sf-top"><button type="button" class="sf-back" id="sfBack" aria-label="Previous step" hidden>&larr;</button><p class="sf-count" id="sfCount">Step 1 of 4</p></div>
    <div class="sf-bar" aria-hidden="true"><span id="sfBar"></span></div>
    <input type="hidden" name="plan" id="fPlan" value="Not sure yet">
    <fieldset class="sf-step on"><legend class="sf-q">What does your company do?</legend><p class="sf-hint">Pick one.</p>%(trade)s</fieldset>
    <fieldset class="sf-step"><legend class="sf-q">About how much revenue a year?</legend><p class="sf-hint">A rough number is fine. It helps us prepare the right plan.</p>%(rev)s</fieldset>
    <fieldset class="sf-step" data-need="pain"><legend class="sf-q">What's costing you the most jobs?</legend><p class="sf-hint">Pick all that apply.</p>%(pain)s
      <div class="field other" id="painOtherWrap" hidden><label for="painOtherText">Tell us what's going on</label><textarea id="painOtherText" name="pain_other" rows="2" maxlength="400" placeholder="In a sentence or two"></textarea></div>
      <div class="sf-nav"><button class="btn btn-lg btn-block" type="button" data-next>Continue <span class="arr">&rarr;</span></button></div></fieldset>
    <fieldset class="sf-step"><legend class="sf-q">Where should we send your confirmation?</legend><p class="sf-hint">Last step. Then you pick a time.</p>
      <div class="row2"><div class="field"><label for="fName">Your name</label><input id="fName" name="name" autocomplete="name" required></div><div class="field"><label for="fCompany">Company</label><input id="fCompany" name="company" autocomplete="organization" required></div></div>
      <div class="row2"><div class="field"><label for="fPhone">Phone</label><input id="fPhone" name="phone" type="tel" autocomplete="tel" inputmode="tel" required></div><div class="field"><label for="fEmail">Email</label><input id="fEmail" name="email" type="email" autocomplete="email" inputmode="email" required></div></div>
      <div class="field"><label for="fWeb">Website <span class="opt">(optional)</span></label><input id="fWeb" name="website" inputmode="url" placeholder="yourcompany.com"></div>
      <div class="field"><label for="fMsg">Anything else? <span class="opt">(optional)</span></label><textarea id="fMsg" name="message" rows="2" placeholder="Trucks, service area, busy season..."></textarea></div>
      <input class="hp" type="text" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true">
      <button class="btn btn-lg btn-block" id="bookBtn" type="submit">Pick a time <span class="arr">&rarr;</span></button>
      <p class="sf-legal">We only use your details to prepare for the call. <a href="/privacy/" style="text-decoration:underline">Privacy</a></p>
    </fieldset>
    <p class="form-out" id="formOut" role="status" hidden></p>
  </form>
  </div>
  <div class="cal-stage" id="calStage">
    <p class="cal-h" id="calHi">Now pick a time.</p>
    <p class="cal-p" id="calSub">Your details are already filled in. As soon as you book, you'll get a confirmation email with the meeting link.</p>
    <div class="cal-wrap" id="calFrameWrap"><div class="cal-sk" aria-hidden="true"><i></i><i></i><i></i><i></i></div></div>
    <p class="form-out" id="calDone" data-state="ok" role="status" hidden>You're booked. Check your inbox for the confirmation and meeting link. Talk soon.</p>
  </div>
  </div>
</div></section>''' % dict(trade=opts("trade", ["HVAC", "Roofing", "HVAC and roofing"]),
                          rev=opts("revenue", ["Under $2M", "$2M to $5M", "$5M to $15M", "$15M+"]),
                          pain=opts("pain", ["Missed calls and voicemails", "Slow follow-up on leads", "Estimates that don't close", "Ads that don't pay back", "Not enough reviews", "Outdated website", "Slow season, empty board", "Too many vendors", "Other"], "checkbox"))
built.append(page("/book/", "Book a Strategy Call | Intivist", "Book a 30-minute strategy call with Intivist. Four quick questions, then pick a time.", body, None))

# PRIVACY
body = '''<section class="hero hero-sub"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span>Privacy</span></nav><h1 class="h-xl">Privacy</h1></div></section>
<section class="sec"><div class="wrap prose">
<p>This page explains what information intivist.com collects and how it's used.</p>
<h2>What we collect</h2><p>When you fill in a form on this site, such as booking a call, sending a message or subscribing to our newsletter, we collect the details you enter: for example your name, company, email, phone number and your answers.</p>
<h2>How we use it</h2><p>We use your details to respond to you, prepare for and hold the call you booked, and send the newsletter if you subscribed. We don't sell your information.</p>
<h2>Services we use</h2><ul><li>Form submissions are delivered to our inbox through Web3Forms.</li><li>Call booking is handled by Calendly, which sends your confirmation and reminders.</li><li>Fonts are loaded from Google Fonts.</li></ul>
<h2>Your choices</h2><p>You can unsubscribe from the newsletter at any time, and you can ask us to update or delete your information by emailing <a href="mailto:info@intivist.com" style="text-decoration:underline">info@intivist.com</a>.</p>
</div></section>'''
built.append(page("/privacy/", "Privacy | Intivist", "How intivist.com collects and uses information.", body, None))

# 404
body = '''<section class="hero hero-sub" style="min-height:60vh;display:grid;align-items:center"><div class="wrap"><p class="eyebrow">Page not found</p><h1 class="h-xl">This page <span class="acc">doesn't exist.</span></h1><p class="lead rv" style="margin-top:18px">It may have moved. Head back home or book a call.</p><div class="cta-row" style="margin-top:28px"><a class="btn btn-cyan btn-lg" href="/book/">Book a call <span class="arr">&rarr;</span></a><a class="btn btn-line btn-lg" href="/">Back to home</a></div></div></section>'''
page("/404.html", "Page not found | Intivist", "Page not found.", body, None)

# sitemap
urls = "".join("  <url><loc>%s%s</loc></url>\n" % (SITE, u) for u in built)
with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
print("built", len(built), "pages")
