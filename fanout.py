"""
fanout.py — Fan-Out Query Generator
=====================================
Generates 25 customer search queries from seed keywords using pattern-based
expansion (no API required) plus optional AI-powered generation.

Fan-out categories:
1. Direct questions (what, how, why, can, does, is)
2. Comparison queries (vs, or, versus, compared to)
3. Situation-specific (for, when, if, after)
4. Location/audience qualified (in, near, for [audience])
5. Evaluation queries (best, top, reviews, cost, worth it)
"""


def generate_fanout_queries(seed_keywords, business_name="", location="", audience=""):
    """
    Generate 25+ customer search queries from seed keywords.

    Args:
        seed_keywords: list of 1-5 seed keywords (e.g., ["debt settlement", "debt relief attorney"])
        business_name: optional business name for branded queries
        location: optional location (e.g., "California", "United States")
        audience: optional audience (e.g., "seniors", "veterans", "small business owners")

    Returns:
        dict with categorized queries and metadata
    """
    queries = {
        "direct_questions": [],
        "comparison": [],
        "situation_specific": [],
        "location_audience": [],
        "evaluation": [],
        "branded": [],
    }

    for keyword in seed_keywords:
        kw = keyword.strip().lower()
        if not kw:
            continue

        # ── 1. Direct Questions ──────────────────────────────────────
        direct_templates = [
            f"what is {kw}",
            f"how does {kw} work",
            f"why should I consider {kw}",
            f"can {kw} hurt my credit score",
            f"does {kw} really work",
            f"is {kw} worth it",
            f"what are the risks of {kw}",
            f"how long does {kw} take",
            f"what happens during {kw}",
            f"who qualifies for {kw}",
        ]
        queries["direct_questions"].extend(direct_templates)

        # ── 2. Comparison Queries ────────────────────────────────────
        # Generate comparisons between the seed keywords
        comparison_terms = [
            "bankruptcy", "debt consolidation", "credit counseling",
            "debt management plan", "balance transfer",
            "debt settlement company", "negotiating on your own",
        ]
        for comp in comparison_terms:
            if comp.lower() != kw:
                queries["comparison"].append(f"{kw} vs {comp}")

        queries["comparison"].extend([
            f"is {kw} better than doing nothing",
            f"{kw} pros and cons",
            f"alternatives to {kw}",
        ])

        # ── 3. Situation-Specific ────────────────────────────────────
        situations = [
            f"{kw} for credit card debt",
            f"{kw} for medical bills",
            f"{kw} for student loans",
            f"{kw} when you can't make minimum payments",
            f"{kw} after job loss",
            f"{kw} if I'm being sued by creditors",
            f"{kw} for debts over $10,000",
            f"can I use {kw} for IRS tax debt",
            f"{kw} while keeping my house",
            f"what if {kw} doesn't work",
        ]
        queries["situation_specific"].extend(situations)

        # ── 4. Location / Audience Qualified ─────────────────────────
        if location:
            queries["location_audience"].extend([
                f"{kw} in {location}",
                f"best {kw} companies in {location}",
                f"{kw} laws in {location}",
                f"{kw} attorney in {location}",
                f"is {kw} legal in {location}",
            ])
        else:
            queries["location_audience"].extend([
                f"{kw} in my state",
                f"best {kw} companies near me",
                f"{kw} laws by state",
            ])

        if audience:
            queries["location_audience"].extend([
                f"{kw} for {audience}",
                f"best {kw} options for {audience}",
                f"can {audience} qualify for {kw}",
            ])

        queries["location_audience"].extend([
            f"{kw} for seniors",
            f"{kw} for veterans",
            f"{kw} for low income families",
            f"{kw} for self-employed",
        ])

        # ── 5. Evaluation Queries ────────────────────────────────────
        queries["evaluation"].extend([
            f"best {kw} companies",
            f"top rated {kw} programs",
            f"{kw} reviews",
            f"how much does {kw} cost",
            f"average {kw} fees",
            f"is {kw} a scam",
            f"how to choose a {kw} company",
            f"what to look for in a {kw} attorney",
            f"{kw} success rate",
            f"legitimate {kw} companies",
        ])

        # ── 6. Branded (if business name provided) ──────────────────
        if business_name:
            bn = business_name.strip()
            queries["branded"].extend([
                f"{bn} {kw} reviews",
                f"is {bn} legitimate",
                f"{bn} vs [competitor]",
                f"{bn} fees for {kw}",
                f"should I use {bn} for {kw}",
                f"{bn} {kw} success rate",
                f"what do customers say about {bn}",
            ])

    # Deduplicate within each category while preserving order
    for cat in queries:
        seen = set()
        unique = []
        for q in queries[cat]:
            q_lower = q.lower().strip()
            if q_lower not in seen:
                seen.add(q_lower)
                unique.append(q)
        queries[cat] = unique

    # Select the best 25 (balanced across categories)
    top_25 = []
    category_order = ["direct_questions", "evaluation", "situation_specific",
                      "comparison", "location_audience", "branded"]
    per_category = {
        "direct_questions": 5,
        "evaluation": 5,
        "situation_specific": 5,
        "comparison": 4,
        "location_audience": 4,
        "branded": 2,
    }

    for cat in category_order:
        count = per_category.get(cat, 3)
        top_25.extend(queries[cat][:count])

    # Fill to 25 if short
    all_remaining = []
    for cat in category_order:
        count = per_category.get(cat, 3)
        all_remaining.extend(queries[cat][count:])
    while len(top_25) < 25 and all_remaining:
        top_25.append(all_remaining.pop(0))

    top_25 = top_25[:25]

    # Category labels for display
    category_labels = {
        "direct_questions": "❓ Direct Questions",
        "comparison": "⚖️ Comparison Queries",
        "situation_specific": "🎯 Situation-Specific",
        "location_audience": "📍 Location & Audience",
        "evaluation": "⭐ Evaluation Queries",
        "branded": "🏷️ Branded Queries",
    }

    return {
        "top_25": top_25,
        "all_queries": queries,
        "category_labels": category_labels,
        "total_generated": sum(len(v) for v in queries.values()),
        "seed_keywords": seed_keywords,
    }


# ── AI-Powered Fan-Out (requires API key) ───────────────────────────────────

AI_FANOUT_PROMPT = """You are an AI search behavior analyst. Given these seed keywords for a {business_type} business:

Keywords: {keywords}
Business: {business_name}
Location: {location}
Target audience: {audience}

Generate exactly 25 search queries that real people would type into ChatGPT, Perplexity, or Google AI to find this type of service. 

Rules:
- Mix question types: what/how/why questions, comparisons, situation-specific, and evaluation queries
- Include queries where the answer SHOULD mention this business but might not
- Include queries where competitors likely appear instead  
- Make queries conversational (how people actually talk to AI, not keyword-stuffed)
- Include at least 3 queries that are specific to the location
- Include at least 2 queries targeting the specific audience

Return as a JSON array of objects with "query" and "category" fields.
Categories: "direct_question", "comparison", "situation", "evaluation", "location", "branded"
"""


def generate_ai_fanout(seed_keywords, business_name, business_type, location, audience, api_key):
    """
    Generate fan-out queries using Gemini AI for more natural, conversational queries.
    Falls back to pattern-based generation if API fails.
    """
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        prompt = AI_FANOUT_PROMPT.format(
            business_type=business_type,
            keywords=", ".join(seed_keywords),
            business_name=business_name,
            location=location,
            audience=audience,
        )

        response = model.generate_content(prompt)
        text = response.text.strip()

        # Try to parse JSON from response
        import json
        # Clean up markdown code blocks if present
        if "```" in text:
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
            text = text.strip()

        queries = json.loads(text)
        return {"ai_queries": queries, "source": "ai", "error": None}

    except Exception as e:
        return {"ai_queries": None, "source": "fallback", "error": str(e)}
