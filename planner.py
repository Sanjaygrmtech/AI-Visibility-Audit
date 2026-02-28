"""
planner.py — Three-Phase Framework & 90-Day Action Plan Generator
==================================================================
Takes audit results and generates:
1. A three-phase fix framework (Quick Wins → Foundation → Authority Scaling)
2. A full 90-day GEO action plan with weekly milestones
"""


def generate_three_phase_plan(audit_results):
    """
    Group audit actions into three phases based on priority and effort.

    Phase 1: Quick Wins (Week 1-2) — Things you can fix today with minimal effort
    Phase 2: Foundation Building (Week 3-6) — Technical and content infrastructure
    Phase 3: Authority Scaling (Week 7-12) — Ongoing content, citations, and outreach
    """
    all_actions = audit_results.get("all_actions", [])
    dimensions = audit_results.get("dimensions", {})
    total_score = audit_results.get("total_score", 0)

    phase1 = []  # Quick wins
    phase2 = []  # Foundation
    phase3 = []  # Authority scaling

    # Categorize existing audit actions into phases
    quick_win_keywords = [
        "robots.txt", "llms.txt", "meta description", "title tag", "canonical",
        "lang", "alt text", "Open Graph", "hreflang", "privacy", "terms",
        "contact", "about page",
    ]
    foundation_keywords = [
        "schema", "structured data", "FAQPage", "Organization", "Service",
        "BreadcrumbList", "Speakable", "heading", "H1", "H2", "semantic HTML",
        "JavaScript", "server-render", "content depth", "SSR",
    ]
    authority_keywords = [
        "author", "credentials", "E-E-A-T", "citations", ".gov", ".edu",
        "social", "review", "certification", "trust signal", "claims",
        "specific", "vague",
    ]

    for action_item in all_actions:
        action_text = action_item["action"].lower()
        assigned = False

        for kw in quick_win_keywords:
            if kw.lower() in action_text:
                phase1.append(action_item)
                assigned = True
                break
        if assigned:
            continue

        for kw in foundation_keywords:
            if kw.lower() in action_text:
                phase2.append(action_item)
                assigned = True
                break
        if assigned:
            continue

        for kw in authority_keywords:
            if kw.lower() in action_text:
                phase3.append(action_item)
                assigned = True
                break
        if assigned:
            continue

        # Default: critical → phase1, medium → phase2, low → phase3
        if action_item["priority"] == "critical":
            phase2.append(action_item)
        elif action_item["priority"] == "medium":
            phase2.append(action_item)
        else:
            phase3.append(action_item)

    # Add standard recommendations per phase based on dimension scores
    dim_scores = {}
    for key, dim in dimensions.items():
        dim_scores[key] = dim["score"] / dim["max"] * 100

    # Phase 1 additions based on gaps
    if dim_scores.get("crawlability", 100) < 80:
        phase1.append({
            "priority": "critical",
            "action": "Audit and update robots.txt to explicitly allow GPTBot, ClaudeBot, PerplexityBot, Google-Extended, and ChatGPT-User.",
            "dimension": "AI Crawlability",
        })
    phase1.append({
        "priority": "medium",
        "action": "Create llms.txt file at your root domain pointing to: About page, key service pages, attorney bios, FAQ pages, credentials/certifications page.",
        "dimension": "AI Crawlability",
    })

    # Phase 2 additions
    if dim_scores.get("structured_data", 100) < 60:
        phase2.extend([
            {"priority": "critical", "action": "Implement Organization/LegalService schema with name, description, areaServed, sameAs (social profiles), knowsAbout, foundingDate, and employee references.", "dimension": "Structured Data"},
            {"priority": "critical", "action": "Add FAQPage schema to your top 10 most-visited pages with real customer questions and detailed answers.", "dimension": "Structured Data"},
            {"priority": "medium", "action": "Add Service schema for each core service offering with specific descriptions, not marketing copy.", "dimension": "Structured Data"},
            {"priority": "medium", "action": "Implement Article schema on all blog/guide content with author, datePublished, dateModified.", "dimension": "Structured Data"},
            {"priority": "low", "action": "Add BreadcrumbList schema to establish site hierarchy for AI crawlers.", "dimension": "Structured Data"},
        ])

    if dim_scores.get("content_citability", 100) < 60:
        phase2.extend([
            {"priority": "critical", "action": "Restructure key pages with clear H1 → H2 → H3 hierarchy where each H2 answers one specific question.", "dimension": "Content Citability"},
            {"priority": "medium", "action": "Add comparison tables, numbered steps, and FAQ sections to your top 20 pages.", "dimension": "Content Citability"},
        ])

    # Phase 3 additions
    phase3.extend([
        {"priority": "medium", "action": "Create 5 new comprehensive guides (2,000+ words each) targeting your fan-out query gaps — structured for AI extraction with specific data points, not generic advice.", "dimension": "Content Citability"},
        {"priority": "medium", "action": "Build citation backlinks: get mentioned in at least 3 major financial publisher reviews (NerdWallet, Forbes Advisor, Bankrate, Investopedia) — these are the sources AI platforms primarily pull recommendations from.", "dimension": "Authority & Trust"},
        {"priority": "medium", "action": "Publish at least 2 data-driven resources citing .gov/.edu sources (CFPB, FTC, NCUA) that AI can reference as authoritative.", "dimension": "Content Citability"},
        {"priority": "low", "action": "Set up monthly AI visibility monitoring: run this audit on the 1st of each month and track score progression.", "dimension": "All Dimensions"},
    ])

    # Deduplicate
    for phase in [phase1, phase2, phase3]:
        seen = set()
        unique = []
        for item in phase:
            key = item["action"][:80].lower()
            if key not in seen:
                seen.add(key)
                unique.append(item)
        phase.clear()
        phase.extend(unique)

    return {
        "phase1": phase1,
        "phase2": phase2,
        "phase3": phase3,
    }


def generate_90_day_plan(audit_results):
    """
    Generate a detailed 90-day GEO action plan with weekly milestones.
    Tailored to the specific baseline score and dimension gaps.
    """
    total_score = audit_results.get("total_score", 0)
    dimensions = audit_results.get("dimensions", {})
    phases = generate_three_phase_plan(audit_results)

    # Determine weakest dimensions (ordered by gap)
    dim_gaps = []
    dim_labels = {
        "crawlability": "AI Crawlability",
        "structured_data": "Structured Data & Schema",
        "content_citability": "Content Citability",
        "semantic_clarity": "Semantic Clarity",
        "authority_trust": "Authority & Trust",
        "content_accessibility": "Content Accessibility",
    }
    for key, dim in dimensions.items():
        gap = dim["max"] - dim["score"]
        pct = dim["score"] / dim["max"] * 100
        dim_gaps.append({
            "key": key,
            "label": dim_labels.get(key, key),
            "score": dim["score"],
            "max": dim["max"],
            "gap": gap,
            "pct": pct,
        })
    dim_gaps.sort(key=lambda x: x["gap"], reverse=True)

    # Build weekly plan
    weeks = []

    # ── WEEKS 1-2: Quick Wins ──────────────────────────────────────────
    weeks.append({
        "week": 1,
        "phase": "Phase 1: Quick Wins",
        "title": "Technical Foundations",
        "tasks": [
            "Audit robots.txt — ensure all AI bots are allowed (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, ChatGPT-User)",
            "Create llms.txt file pointing to your most important pages",
            "Verify XML sitemap is accessible and up-to-date",
            "Fix any missing meta descriptions on top 20 pages",
            "Add canonical URLs where missing",
            "Set up GA4 AI traffic segments (see GA4 setup guide)",
        ],
        "milestone": "All AI crawlers can access your site. Baseline GA4 tracking is live.",
    })

    weeks.append({
        "week": 2,
        "phase": "Phase 1: Quick Wins",
        "title": "Quick Content Fixes",
        "tasks": [
            "Add Open Graph tags to all key pages",
            "Fix image alt text on top 20 pages",
            "Ensure About page is linked from main navigation",
            "Verify contact information is visible on every page",
            "Add language attribute to HTML tag if missing",
            "Link to Privacy Policy and Terms from footer",
        ],
        "milestone": "Semantic and trust signals are complete. Re-run audit to measure Phase 1 improvement.",
    })

    # ── WEEKS 3-6: Foundation Building ─────────────────────────────────
    weeks.append({
        "week": 3,
        "phase": "Phase 2: Foundation Building",
        "title": "Schema Implementation Sprint",
        "tasks": [
            "Implement Organization/LegalService schema on homepage with full properties (sameAs, areaServed, knowsAbout, foundingDate)",
            "Add Person schema for each attorney/expert with credentials, education, sameAs",
            "Add Article schema template for all blog/guide content",
            "Implement BreadcrumbList schema site-wide",
        ],
        "milestone": "Core identity schemas are live. AI can confidently identify your business.",
    })

    weeks.append({
        "week": 4,
        "phase": "Phase 2: Foundation Building",
        "title": "FAQ & Service Schema",
        "tasks": [
            "Identify top 20 customer questions (from support, sales calls, search console queries)",
            "Add FAQPage schema to top 10 pages with real Q&A pairs",
            "Implement Service schema for each core service offering",
            "Add Speakable markup to your most authoritative content sections",
        ],
        "milestone": "AI platforms can extract structured Q&A and service information.",
    })

    weeks.append({
        "week": 5,
        "phase": "Phase 2: Foundation Building",
        "title": "Content Structure Overhaul",
        "tasks": [
            "Restructure top 10 pages: clear H1 → H2 → H3 hierarchy",
            "Ensure each H2 section answers its question in the first 1-2 sentences",
            "Add comparison tables to key service pages",
            "Add numbered steps/processes where applicable",
            "Convert vague claims to specific, quantified statements",
        ],
        "milestone": "Key pages are structured for AI passage extraction.",
    })

    weeks.append({
        "week": 6,
        "phase": "Phase 2: Foundation Building",
        "title": "E-E-A-T Content Enhancement",
        "tasks": [
            "Add detailed author bios with credentials to all article pages",
            "Implement reviewed-by attribution where applicable",
            "Add datePublished and dateModified to all content pages",
            "Create or update credentials/certifications page",
            "Re-run full audit to measure Phase 2 improvement",
        ],
        "milestone": "Foundation complete. Target: 15-25 point improvement from baseline.",
    })

    # ── WEEKS 7-12: Authority Scaling ──────────────────────────────────
    weeks.append({
        "week": 7,
        "phase": "Phase 3: Authority Scaling",
        "title": "Authoritative Content Creation — Batch 1",
        "tasks": [
            "Publish 2 comprehensive guides (2,000+ words) targeting top fan-out query gaps",
            "Include .gov/.edu source citations (CFPB, FTC, NCUA, state attorney general)",
            "Structure for AI extraction: specific facts, data tables, clear FAQ sections",
            "Add proper schema markup to new content (Article + FAQPage)",
        ],
        "milestone": "2 new AI-optimized content pieces live.",
    })

    weeks.append({
        "week": 8,
        "phase": "Phase 3: Authority Scaling",
        "title": "External Authority Building",
        "tasks": [
            "Research which financial publishers mention competitors but not you",
            "Draft and submit profiles/contributions to 3 major financial publishers",
            "Ensure all professional directory listings are accurate and complete (BBB, IAPDA, state bar)",
            "Update sameAs links in Organization schema to include all directory profiles",
        ],
        "milestone": "External citation building campaign launched.",
    })

    weeks.append({
        "week": 9,
        "phase": "Phase 3: Authority Scaling",
        "title": "AI Platform Permissions & Content — Batch 2",
        "tasks": [
            "Enable AI training permissions on YouTube, Substack, podcast platforms (see AI Permissions checklist)",
            "Publish 2 more comprehensive guides targeting fan-out query gaps",
            "Create video content (YouTube) explaining your core services — AI indexes video transcripts",
            "Submit updated sitemap after all new content is published",
        ],
        "milestone": "AI training permissions enabled. 4 total new guides published.",
    })

    weeks.append({
        "week": 10,
        "phase": "Phase 3: Authority Scaling",
        "title": "Competitive Gap Closing",
        "tasks": [
            "Run this audit on top 3 competitors — identify what they have that you don't",
            "Create content specifically targeting queries where competitors appear in AI answers but you don't",
            "Publish 1 data-driven resource with original research or analysis",
            "Add internal links from existing content to new guides",
        ],
        "milestone": "Competitive content gaps identified and addressed.",
    })

    weeks.append({
        "week": 11,
        "phase": "Phase 3: Authority Scaling",
        "title": "Content Expansion & Optimization",
        "tasks": [
            "Publish final comprehensive guide (5 total for the quarter)",
            "Review GA4 AI traffic data — which pages are getting AI referrals?",
            "Update existing top pages with any new data, statistics, or regulatory changes",
            "Ensure all new content has full schema markup",
        ],
        "milestone": "5 total new AI-optimized guides published.",
    })

    weeks.append({
        "week": 12,
        "phase": "Phase 3: Authority Scaling",
        "title": "Quarterly Review & Re-Audit",
        "tasks": [
            "Run full AI Visibility Audit — compare to Day 1 baseline",
            "Run fan-out query test — ask ChatGPT/Perplexity your top 25 queries and document where you appear",
            "Review GA4 AI traffic trends over the past 90 days",
            "Document wins and remaining gaps",
            "Create Q2 action plan based on updated audit scores",
        ],
        "milestone": f"Target: Improve from baseline score of {total_score}/100 to {min(total_score + 25, 95)}/100. Appear in AI answers for at least 10 of your 25 target queries.",
    })

    # Score target
    if total_score < 40:
        target_score = total_score + 30
        target_desc = "Significant improvement"
    elif total_score < 60:
        target_score = total_score + 25
        target_desc = "Strong improvement"
    elif total_score < 80:
        target_score = total_score + 15
        target_desc = "Meaningful improvement"
    else:
        target_score = min(total_score + 10, 100)
        target_desc = "Optimization gains"

    return {
        "weeks": weeks,
        "baseline_score": total_score,
        "target_score": min(target_score, 100),
        "target_desc": target_desc,
        "weakest_dimensions": dim_gaps[:3],
        "phases": phases,
    }
