"""
auditor.py — Core audit engine
================================
Fetches a URL, runs 6 dimension audits, calculates scores, and returns structured results.

Dimensions:
1. AI Crawlability (20 pts)
2. Structured Data & Schema (20 pts)
3. Content Citability (20 pts)
4. Semantic Clarity (15 pts)
5. Authority & Trust Signals (15 pts)
6. Content Accessibility (10 pts)
"""

import re
import json
import time
import requests
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup, Comment

# ── Shared constants ─────────────────────────────────────────────────────────

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

TIMEOUT = 15

AI_BOTS = {
    "GPTBot": "OpenAI / ChatGPT",
    "ChatGPT-User": "ChatGPT browsing",
    "ClaudeBot": "Anthropic / Claude",
    "Claude-Web": "Claude web access",
    "PerplexityBot": "Perplexity AI",
    "Google-Extended": "Google Gemini / AI Overviews",
    "Googlebot": "Google Search (baseline)",
    "Bingbot": "Bing / Copilot",
    "Bytespider": "ByteDance / TikTok AI",
    "cohere-ai": "Cohere AI",
}

SCHEMA_TYPES_PRIORITY = [
    "Organization", "LocalBusiness", "LegalService", "Attorney",
    "FAQPage", "Article", "WebPage", "HowTo", "Speakable",
    "BreadcrumbList", "Person", "Service", "Product", "Review",
    "MedicalBusiness", "Physician",
]


# ── Fetching utilities ───────────────────────────────────────────────────────

def fetch_url(url, allow_redirects=True):
    """Fetch URL and return (response, error_msg)."""
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=allow_redirects)
        return r, None
    except requests.exceptions.SSLError:
        return None, "SSL certificate error"
    except requests.exceptions.ConnectionError:
        return None, "Connection failed"
    except requests.exceptions.Timeout:
        return None, "Request timed out"
    except Exception as e:
        return None, str(e)


def fetch_text(url):
    """Fetch URL and return text content or empty string."""
    resp, _ = fetch_url(url)
    if resp and resp.status_code == 200:
        return resp.text
    return ""


# ══════════════════════════════════════════════════════════════════════════════
# DIMENSION 1: AI CRAWLABILITY (20 points)
# ══════════════════════════════════════════════════════════════════════════════

def audit_crawlability(base_url, parsed_url):
    """Check robots.txt for AI bot access, llms.txt, and sitemap."""
    results = {
        "score": 0,
        "max": 20,
        "checks": [],
        "interpretation": "",
        "actions": [],
    }

    robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
    robots_text = fetch_text(robots_url)

    # --- Check 1: robots.txt exists (2 pts) ---
    if robots_text:
        results["checks"].append({"label": "robots.txt found", "status": "pass", "detail": robots_url})
        results["score"] += 2
    else:
        results["checks"].append({"label": "robots.txt not found", "status": "fail",
                                   "detail": "AI bots have no crawl directives — they may default to crawling, but you have no control."})
        results["score"] += 1  # Not having robots.txt isn't catastrophic — bots can still crawl
        results["actions"].append(("medium", "Create a robots.txt file that explicitly allows AI crawlers."))

    # --- Check 2-6: Individual AI bot access (up to 10 pts) ---
    blocked_bots = []
    allowed_bots = []
    unknown_bots = []

    for bot_name, bot_desc in AI_BOTS.items():
        if bot_name == "Googlebot" or bot_name == "Bingbot":
            continue  # Check these separately as baseline
        status = check_robot_access(robots_text, bot_name)
        if status == "blocked":
            blocked_bots.append((bot_name, bot_desc))
        elif status == "allowed":
            allowed_bots.append((bot_name, bot_desc))
        else:
            unknown_bots.append((bot_name, bot_desc))

    # Score: 2 pts per key AI bot allowed (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, ChatGPT-User)
    key_bots = {"GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "ChatGPT-User"}
    key_allowed = [b for b, _ in allowed_bots if b in key_bots]
    key_blocked = [b for b, _ in blocked_bots if b in key_bots]
    key_unknown = [b for b, _ in unknown_bots if b in key_bots]

    # If no robots.txt, all bots are effectively allowed
    if not robots_text:
        bot_score = 10
        results["checks"].append({
            "label": f"All AI bots can access (no robots.txt restrictions)",
            "status": "pass",
            "detail": "Without robots.txt, all bots are allowed by default."
        })
    else:
        bot_score = len(key_allowed) * 2
        # Bots not mentioned are usually allowed (default)
        bot_score += len(key_unknown) * 2

        if key_blocked:
            blocked_names = ", ".join(key_blocked)
            results["checks"].append({
                "label": f"Blocked AI bots: {blocked_names}",
                "status": "fail",
                "detail": f"These AI crawlers are explicitly blocked in robots.txt."
            })
            results["actions"].append(("critical", f"Unblock {blocked_names} in robots.txt — these bots power ChatGPT, Claude, Perplexity, and Google AI Overviews."))

        if key_allowed:
            allowed_names = ", ".join(key_allowed)
            results["checks"].append({
                "label": f"Explicitly allowed AI bots: {allowed_names}",
                "status": "pass",
                "detail": "These AI crawlers have explicit access in robots.txt."
            })

        if key_unknown:
            unknown_names = ", ".join(key_unknown)
            results["checks"].append({
                "label": f"No specific rules for: {unknown_names}",
                "status": "warn",
                "detail": "Not mentioned = usually allowed, but explicit Allow is better."
            })
            results["actions"].append(("low", f"Add explicit Allow rules for {unknown_names} in robots.txt for clarity."))

    bot_score = min(bot_score, 10)
    results["score"] += bot_score

    # --- Check 7: Googlebot / Bingbot baseline (2 pts) ---
    google_status = check_robot_access(robots_text, "Googlebot")
    bing_status = check_robot_access(robots_text, "Bingbot")
    if google_status != "blocked" and bing_status != "blocked":
        results["score"] += 2
        results["checks"].append({"label": "Googlebot & Bingbot allowed", "status": "pass",
                                   "detail": "Baseline search engine access is working."})
    else:
        results["checks"].append({"label": "Googlebot or Bingbot blocked", "status": "fail",
                                   "detail": "This blocks Google AI Overviews and Bing Copilot."})
        results["actions"].append(("critical", "Unblock Googlebot and Bingbot — they feed Google AI Overviews and Bing Copilot."))

    # --- Check 8: llms.txt (3 pts) ---
    llms_url = f"{parsed_url.scheme}://{parsed_url.netloc}/llms.txt"
    llms_text = fetch_text(llms_url)
    if llms_text and len(llms_text.strip()) > 20:
        results["score"] += 3
        results["checks"].append({"label": "llms.txt found", "status": "pass",
                                   "detail": "Provides AI-specific guidance about your site content and structure."})
    else:
        results["checks"].append({"label": "No llms.txt file", "status": "warn",
                                   "detail": "llms.txt gives AI crawlers a guided tour of your most important content."})
        results["actions"].append(("medium", "Create an llms.txt file pointing AI crawlers to your key pages (about, services, credentials, FAQs)."))

    # --- Check 9: XML Sitemap (3 pts) ---
    sitemap_found = False
    sitemap_urls = [
        f"{parsed_url.scheme}://{parsed_url.netloc}/sitemap.xml",
        f"{parsed_url.scheme}://{parsed_url.netloc}/sitemap_index.xml",
    ]
    # Check robots.txt for sitemap directive
    if robots_text:
        for line in robots_text.split("\n"):
            if line.strip().lower().startswith("sitemap:"):
                sm_url = line.split(":", 1)[1].strip()
                if sm_url and sm_url not in sitemap_urls:
                    sitemap_urls.insert(0, sm_url)

    for sm_url in sitemap_urls:
        sm_resp, _ = fetch_url(sm_url)
        if sm_resp and sm_resp.status_code == 200 and ("</urlset>" in sm_resp.text or "</sitemapindex>" in sm_resp.text):
            sitemap_found = True
            results["score"] += 3
            results["checks"].append({"label": "XML Sitemap found", "status": "pass",
                                       "detail": sm_url})
            break

    if not sitemap_found:
        results["checks"].append({"label": "No XML Sitemap found", "status": "fail",
                                   "detail": "Sitemaps help AI crawlers discover all your content."})
        results["actions"].append(("medium", "Create and submit an XML sitemap."))

    # Clamp score
    results["score"] = min(results["score"], results["max"])

    # Interpretation
    pct = results["score"] / results["max"] * 100
    if pct >= 85:
        results["interpretation"] = "Excellent — AI crawlers can access your site without barriers. Your crawl configuration is AI-ready."
    elif pct >= 65:
        results["interpretation"] = "Good — Most AI bots can access your site, but some gaps exist in your crawl configuration."
    elif pct >= 40:
        results["interpretation"] = "Fair — Several AI bots may be blocked or your crawl setup is incomplete. This limits your visibility in AI-generated answers."
    else:
        results["interpretation"] = "Poor — AI crawlers face significant barriers accessing your content. This is the #1 issue to fix before anything else."

    return results


def check_robot_access(robots_text, bot_name):
    """Parse robots.txt and return 'allowed', 'blocked', or 'unknown' for a specific bot."""
    if not robots_text:
        return "unknown"

    lines = robots_text.split("\n")
    current_agent = None
    bot_rules = []
    wildcard_rules = []

    for line in lines:
        line = line.strip()
        if line.startswith("#") or not line:
            continue
        if line.lower().startswith("user-agent:"):
            agent = line.split(":", 1)[1].strip()
            current_agent = agent
        elif current_agent and (line.lower().startswith("disallow:") or line.lower().startswith("allow:")):
            directive = "allow" if line.lower().startswith("allow:") else "disallow"
            path = line.split(":", 1)[1].strip()
            rule = (directive, path)
            if current_agent.lower() == bot_name.lower():
                bot_rules.append(rule)
            elif current_agent == "*":
                wildcard_rules.append(rule)

    # Check bot-specific rules first, then wildcard
    rules = bot_rules if bot_rules else wildcard_rules
    if not rules:
        return "unknown"

    # Check if root path is disallowed
    for directive, path in rules:
        if path == "/" and directive == "disallow":
            # Check if there's a more specific allow that overrides
            has_override = any(d == "allow" and p == "/" for d, p in rules)
            if not has_override:
                return "blocked"
        if path == "" and directive == "disallow":
            continue  # Empty disallow = allow all

    # If we found rules but none block root, it's allowed
    if bot_rules:
        return "allowed"

    # Check wildcard for blanket disallow
    for directive, path in wildcard_rules:
        if path == "/" and directive == "disallow":
            return "blocked"

    return "unknown"


# ══════════════════════════════════════════════════════════════════════════════
# DIMENSION 2: STRUCTURED DATA & SCHEMA (20 points)
# ══════════════════════════════════════════════════════════════════════════════

def audit_structured_data(soup, page_url):
    """Analyze JSON-LD and microdata structured data on the page."""
    results = {
        "score": 0,
        "max": 20,
        "checks": [],
        "interpretation": "",
        "actions": [],
        "schemas_found": [],
    }

    # Extract all JSON-LD blocks
    jsonld_scripts = soup.find_all("script", type="application/ld+json")
    all_schemas = []

    for script in jsonld_scripts:
        try:
            data = json.loads(script.string)
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        all_schemas.append(item)
            elif isinstance(data, dict):
                if "@graph" in data:
                    for item in data["@graph"]:
                        if isinstance(item, dict):
                            all_schemas.append(item)
                else:
                    all_schemas.append(data)
        except (json.JSONDecodeError, TypeError):
            continue

    # --- Check 1: Any structured data present (3 pts) ---
    if all_schemas:
        results["score"] += 3
        results["checks"].append({
            "label": f"JSON-LD structured data found ({len(all_schemas)} schema blocks)",
            "status": "pass",
            "detail": "AI systems can extract machine-readable information from your page."
        })
    else:
        results["checks"].append({
            "label": "No JSON-LD structured data found",
            "status": "fail",
            "detail": "Without structured data, AI systems must guess what your content is about."
        })
        results["actions"].append(("critical", "Add JSON-LD structured data — this is the single highest-impact improvement for AI visibility."))

    # --- Check 2-7: Specific schema types ---
    found_types = set()
    for schema in all_schemas:
        schema_type = schema.get("@type", "")
        if isinstance(schema_type, list):
            found_types.update(schema_type)
        else:
            found_types.add(schema_type)
    results["schemas_found"] = list(found_types)

    # Organization or LocalBusiness (4 pts)
    org_types = {"Organization", "LocalBusiness", "LegalService", "Attorney",
                 "MedicalBusiness", "Physician", "Corporation", "LawFirm"}
    if found_types & org_types:
        results["score"] += 4
        matched = found_types & org_types
        results["checks"].append({
            "label": f"Organization schema: {', '.join(matched)}",
            "status": "pass",
            "detail": "AI knows what your business is, where it operates, and how to describe it."
        })
        # Check completeness
        for schema in all_schemas:
            st = schema.get("@type", "")
            if (isinstance(st, str) and st in org_types) or (isinstance(st, list) and set(st) & org_types):
                has_sameas = "sameAs" in schema
                has_area = "areaServed" in schema
                has_desc = "description" in schema
                missing = []
                if not has_sameas:
                    missing.append("sameAs (social profiles)")
                if not has_area:
                    missing.append("areaServed")
                if not has_desc:
                    missing.append("description")
                if missing:
                    results["actions"].append(("medium", f"Enrich Organization schema with: {', '.join(missing)}"))
                break
    else:
        results["checks"].append({
            "label": "No Organization/LocalBusiness schema",
            "status": "fail",
            "detail": "AI systems don't have structured identity data for your business."
        })
        results["actions"].append(("critical", "Add Organization or LocalBusiness schema with name, description, areaServed, sameAs, and knowsAbout."))

    # FAQPage (3 pts)
    if "FAQPage" in found_types:
        results["score"] += 3
        results["checks"].append({
            "label": "FAQPage schema found",
            "status": "pass",
            "detail": "AI systems can extract Q&A pairs with high confidence — ideal for direct citation."
        })
    else:
        results["checks"].append({
            "label": "No FAQPage schema",
            "status": "warn",
            "detail": "FAQ schema gives AI explicit question-answer pairs to cite."
        })
        results["actions"].append(("medium", "Add FAQPage schema for your most common customer questions."))

    # Article / WebPage (3 pts)
    article_types = {"Article", "NewsArticle", "BlogPosting", "WebPage", "TechArticle"}
    if found_types & article_types:
        results["score"] += 3
        matched = found_types & article_types
        results["checks"].append({
            "label": f"Content schema: {', '.join(matched)}",
            "status": "pass",
            "detail": "AI can identify content type, author, and publication date."
        })
    else:
        results["checks"].append({
            "label": "No Article/WebPage schema",
            "status": "warn",
            "detail": "AI systems benefit from knowing if content is an article, guide, or page."
        })
        results["actions"].append(("low", "Add Article or WebPage schema with author, datePublished, and dateModified."))

    # BreadcrumbList (2 pts)
    if "BreadcrumbList" in found_types:
        results["score"] += 2
        results["checks"].append({
            "label": "BreadcrumbList schema found",
            "status": "pass",
            "detail": "AI understands your site hierarchy and content organization."
        })
    else:
        results["checks"].append({
            "label": "No BreadcrumbList schema",
            "status": "info",
            "detail": "Breadcrumbs help AI understand where a page fits in your site structure."
        })

    # Service / Product / HowTo (3 pts)
    service_types = {"Service", "Product", "HowTo", "Offer"}
    if found_types & service_types:
        results["score"] += 3
        matched = found_types & service_types
        results["checks"].append({
            "label": f"Service/Product schema: {', '.join(matched)}",
            "status": "pass",
            "detail": "AI can understand and recommend your specific services/products."
        })
    else:
        results["checks"].append({
            "label": "No Service/Product/HowTo schema",
            "status": "warn",
            "detail": "Without this, AI can't confidently describe what you offer."
        })
        results["actions"].append(("medium", "Add Service or Product schema describing your core offerings with specific details."))

    # Speakable (2 pts - bonus for AI readiness)
    if "Speakable" in found_types or any("speakable" in json.dumps(s).lower() for s in all_schemas):
        results["score"] += 2
        results["checks"].append({
            "label": "Speakable markup found",
            "status": "pass",
            "detail": "Content is marked as suitable for voice and AI extraction — advanced signal."
        })
    else:
        results["checks"].append({
            "label": "No Speakable markup",
            "status": "info",
            "detail": "Speakable markup tells AI which content is best for voice/AI answers."
        })

    # Clamp
    results["score"] = min(results["score"], results["max"])

    # Interpretation
    pct = results["score"] / results["max"] * 100
    if pct >= 85:
        results["interpretation"] = "Excellent — Your structured data is comprehensive. AI systems have rich, machine-readable information about your business, content, and services."
    elif pct >= 60:
        results["interpretation"] = "Good — You have core structured data in place, but gaps in specific schema types limit how confidently AI can cite you."
    elif pct >= 30:
        results["interpretation"] = "Fair — Basic structured data exists but critical schema types are missing. AI systems are working harder than necessary to understand your content."
    else:
        results["interpretation"] = "Poor — Little to no structured data. AI systems essentially have to guess what your business is and what you offer. This is a high-priority fix."

    return results


# ══════════════════════════════════════════════════════════════════════════════
# DIMENSION 3: CONTENT CITABILITY (20 points)
# ══════════════════════════════════════════════════════════════════════════════

def audit_content_citability(soup, page_text):
    """Evaluate whether content is structured for AI extraction and citation."""
    results = {
        "score": 0,
        "max": 20,
        "checks": [],
        "interpretation": "",
        "actions": [],
    }

    # --- Check 1: Heading hierarchy (3 pts) ---
    h1s = soup.find_all("h1")
    h2s = soup.find_all("h2")
    h3s = soup.find_all("h3")

    if len(h1s) == 1:
        results["score"] += 1
        results["checks"].append({"label": "Single H1 tag", "status": "pass", "detail": h1s[0].get_text(strip=True)[:80]})
    elif len(h1s) == 0:
        results["checks"].append({"label": "No H1 tag found", "status": "fail", "detail": "AI needs a clear page title."})
        results["actions"].append(("critical", "Add a single H1 that clearly states what this page is about."))
    else:
        results["checks"].append({"label": f"Multiple H1 tags ({len(h1s)})", "status": "warn",
                                   "detail": "Multiple H1s confuse AI about the primary topic."})
        results["actions"].append(("medium", "Use a single H1 and convert others to H2."))

    if len(h2s) >= 2:
        results["score"] += 2
        results["checks"].append({"label": f"{len(h2s)} H2 sections", "status": "pass",
                                   "detail": "Content is broken into logical sections AI can extract."})
    elif len(h2s) == 1:
        results["score"] += 1
        results["checks"].append({"label": "Only 1 H2 section", "status": "warn",
                                   "detail": "More H2 sections help AI extract specific passages."})
    else:
        results["checks"].append({"label": "No H2 sections", "status": "fail",
                                   "detail": "Without H2s, AI can't identify distinct topic sections."})
        results["actions"].append(("critical", "Add H2 headings to break content into extractable sections."))

    # --- Check 2: Answer-ready formatting (4 pts) ---
    # Check for FAQ-like patterns (Q&A), definition patterns, or direct answers
    text_lower = page_text.lower()
    answer_signals = 0

    # Lists (ol, ul with substantial content)
    lists = soup.find_all(["ol", "ul"])
    substantial_lists = [l for l in lists if len(l.find_all("li")) >= 3]
    if substantial_lists:
        answer_signals += 1
        results["checks"].append({"label": f"{len(substantial_lists)} structured lists found", "status": "pass",
                                   "detail": "AI extracts lists easily for step-by-step and comparison answers."})

    # Tables
    tables = soup.find_all("table")
    if tables:
        answer_signals += 1
        results["checks"].append({"label": f"{len(tables)} data table(s) found", "status": "pass",
                                   "detail": "Tables provide structured data AI can parse and compare."})

    # FAQ indicators
    faq_patterns = soup.find_all(["details", "summary"]) or \
                   soup.find_all(class_=re.compile(r"faq|accordion|question|qa", re.I))
    if faq_patterns:
        answer_signals += 1
        results["checks"].append({"label": "FAQ/accordion elements found", "status": "pass",
                                   "detail": "Q&A format is ideal for AI citation."})

    # Direct definitions or answer patterns in headings
    question_headings = [h for h in h2s + h3s if "?" in h.get_text() or
                         h.get_text(strip=True).lower().startswith(("what ", "how ", "why ", "when ", "who ", "can ", "does ", "is "))]
    if question_headings:
        answer_signals += 1
        results["checks"].append({"label": f"{len(question_headings)} question-style headings", "status": "pass",
                                   "detail": "Question headings map directly to how users query AI systems."})

    answer_score = min(answer_signals, 4)
    results["score"] += answer_score
    if answer_signals == 0:
        results["checks"].append({"label": "No answer-ready formatting detected", "status": "warn",
                                   "detail": "No lists, tables, FAQs, or question headings found."})
        results["actions"].append(("medium", "Add structured elements: FAQ sections, comparison tables, or numbered steps that AI can extract directly."))

    # --- Check 3: Specific claims vs. vague marketing (4 pts) ---
    # Look for numbers, statistics, specific facts
    sentences = re.split(r'[.!?]+', page_text)
    specific_claims = 0
    vague_claims = 0
    vague_phrases = ["industry-leading", "best-in-class", "world-class", "top-notch",
                     "cutting-edge", "state-of-the-art", "premier", "trusted by thousands",
                     "years of experience", "proven track record", "second to none",
                     "unmatched", "unparalleled"]

    for sent in sentences[:50]:  # Check first 50 sentences
        sent_lower = sent.lower().strip()
        if re.search(r'\d+%|\$[\d,]+|\d{4}|\d+\s+(years?|states?|clients?|cases?)', sent_lower):
            specific_claims += 1
        for phrase in vague_phrases:
            if phrase in sent_lower:
                vague_claims += 1
                break

    if specific_claims >= 5:
        results["score"] += 4
        results["checks"].append({"label": f"{specific_claims} specific/quantified claims found", "status": "pass",
                                   "detail": "AI systems cite content with specific numbers and facts more confidently."})
    elif specific_claims >= 2:
        results["score"] += 2
        results["checks"].append({"label": f"{specific_claims} specific claims found", "status": "warn",
                                   "detail": "Some specific data, but more quantified claims would improve citability."})
        results["actions"].append(("medium", "Add more specific numbers, statistics, and verifiable facts to increase AI confidence in citing your content."))
    else:
        results["checks"].append({"label": "Few or no specific claims found", "status": "fail",
                                   "detail": "AI avoids citing vague marketing language — it needs specific, verifiable facts."})
        results["actions"].append(("critical", "Replace vague marketing claims with specific numbers, dates, and verifiable facts that AI can confidently cite."))

    if vague_claims >= 3:
        results["checks"].append({"label": f"{vague_claims} vague marketing phrases detected", "status": "warn",
                                   "detail": "Phrases like 'industry-leading' carry zero weight with AI systems."})
        results["actions"].append(("medium", "Replace vague phrases with specific evidence: instead of 'years of experience', state the exact number and credentials."))

    # --- Check 4: E-E-A-T content signals (4 pts) ---
    eeat_signals = 0

    # Author attribution
    author_patterns = soup.find_all(class_=re.compile(r"author|byline|writer", re.I))
    author_meta = soup.find("meta", attrs={"name": "author"})
    author_schema = any("author" in json.dumps(s).lower() for s in
                        [json.loads(sc.string) for sc in soup.find_all("script", type="application/ld+json")
                         if sc.string] if isinstance(s, (dict, list)))
    if author_patterns or author_meta:
        eeat_signals += 1
        results["checks"].append({"label": "Author attribution found", "status": "pass",
                                   "detail": "AI values content from identifiable experts."})

    # Date published / modified
    date_meta = soup.find("meta", attrs={"property": "article:published_time"}) or \
                soup.find("meta", attrs={"property": "article:modified_time"}) or \
                soup.find("time")
    if date_meta:
        eeat_signals += 1
        results["checks"].append({"label": "Publication/modification date found", "status": "pass",
                                   "detail": "AI prioritizes recent, dated content."})

    # Source citations (links to .gov, .edu, authoritative sources)
    all_links = soup.find_all("a", href=True)
    gov_edu_links = [a for a in all_links if re.search(r'\.(gov|edu)/', a.get("href", ""))]
    authoritative_links = [a for a in all_links if re.search(
        r'(consumerfinance\.gov|ftc\.gov|irs\.gov|ncua\.gov|cfpb|congress\.gov|justice\.gov|samhsa\.gov|nih\.gov|cdc\.gov|fda\.gov)',
        a.get("href", ""), re.I)]

    if gov_edu_links or authoritative_links:
        eeat_signals += 1
        count = len(set([a.get("href") for a in gov_edu_links + authoritative_links]))
        results["checks"].append({"label": f"{count} authoritative source links (.gov/.edu)", "status": "pass",
                                   "detail": "AI trusts content that cites government and academic sources."})
    else:
        results["checks"].append({"label": "No .gov/.edu source citations", "status": "warn",
                                   "detail": "Citing authoritative sources increases AI citation confidence."})
        results["actions"].append(("medium", "Add citations to .gov, .edu, or regulatory sources (CFPB, FTC, etc.) to boost authority."))

    # Credentials / qualifications mentioned
    credential_patterns = re.search(
        r'(attorney|lawyer|licensed|board.certified|J\.?D\.?|M\.?D\.?|Ph\.?D|CPA|CFP|bar\s+admission|accredited|IAPDA|AFCC)',
        page_text, re.I)
    if credential_patterns:
        eeat_signals += 1
        results["checks"].append({"label": "Professional credentials mentioned", "status": "pass",
                                   "detail": "AI values verifiable professional qualifications."})

    eeat_score = min(eeat_signals, 4)
    results["score"] += eeat_score
    if eeat_signals == 0:
        results["actions"].append(("critical", "Add E-E-A-T signals: author name, credentials, publication date, and authoritative source citations."))

    # --- Check 5: Content depth (5 pts) ---
    word_count = len(page_text.split())
    if word_count >= 2000:
        results["score"] += 5
        results["checks"].append({"label": f"Content depth: {word_count:,} words", "status": "pass",
                                   "detail": "Comprehensive content gives AI more passages to extract and cite."})
    elif word_count >= 1000:
        results["score"] += 3
        results["checks"].append({"label": f"Content depth: {word_count:,} words", "status": "warn",
                                   "detail": "Moderate depth — consider expanding key sections."})
    elif word_count >= 300:
        results["score"] += 1
        results["checks"].append({"label": f"Content depth: {word_count:,} words", "status": "warn",
                                   "detail": "Thin content — AI prefers comprehensive resources."})
        results["actions"].append(("medium", f"Expand content depth — competitor pages likely have 1,500-3,000+ words."))
    else:
        results["checks"].append({"label": f"Very thin content: {word_count} words", "status": "fail",
                                   "detail": "Insufficient content for AI to extract meaningful passages."})
        results["actions"].append(("critical", "Significantly expand this page's content with detailed, factual information."))

    # Clamp
    results["score"] = min(results["score"], results["max"])

    pct = results["score"] / results["max"] * 100
    if pct >= 85:
        results["interpretation"] = "Excellent — Your content is well-structured for AI extraction. Clear headings, specific claims, and strong E-E-A-T signals make this highly citable."
    elif pct >= 60:
        results["interpretation"] = "Good — Content has solid foundations but specific improvements in formatting or authority signals would increase AI citation likelihood."
    elif pct >= 35:
        results["interpretation"] = "Fair — Content exists but isn't optimized for AI extraction. AI systems will struggle to find confident, citable passages."
    else:
        results["interpretation"] = "Poor — Content needs fundamental restructuring for AI citability. Focus on specific claims, clear headings, and authoritative sourcing."

    return results


# ══════════════════════════════════════════════════════════════════════════════
# DIMENSION 4: SEMANTIC CLARITY (15 points)
# ══════════════════════════════════════════════════════════════════════════════

def audit_semantic_clarity(soup, page_url, resp):
    """Check meta tags, Open Graph, canonical, language declarations, semantic HTML."""
    results = {
        "score": 0,
        "max": 15,
        "checks": [],
        "interpretation": "",
        "actions": [],
    }

    # --- Check 1: Title tag (2 pts) ---
    title = soup.find("title")
    if title and title.get_text(strip=True):
        title_text = title.get_text(strip=True)
        title_len = len(title_text)
        if 30 <= title_len <= 70:
            results["score"] += 2
            results["checks"].append({"label": f"Title tag: \"{title_text[:60]}...\"" if title_len > 60 else f"Title tag: \"{title_text}\"",
                                       "status": "pass", "detail": f"{title_len} characters — optimal length."})
        else:
            results["score"] += 1
            results["checks"].append({"label": f"Title tag: {title_len} chars", "status": "warn",
                                       "detail": f"Ideal length is 30-70 characters. Current: {title_len}."})
    else:
        results["checks"].append({"label": "No title tag", "status": "fail", "detail": "AI uses title as primary topic signal."})
        results["actions"].append(("critical", "Add a descriptive title tag."))

    # --- Check 2: Meta description (2 pts) ---
    meta_desc = soup.find("meta", attrs={"name": "description"})
    if meta_desc and meta_desc.get("content", "").strip():
        desc_text = meta_desc["content"].strip()
        desc_len = len(desc_text)
        if 120 <= desc_len <= 160:
            results["score"] += 2
            results["checks"].append({"label": "Meta description: optimal length", "status": "pass",
                                       "detail": f"{desc_len} characters."})
        else:
            results["score"] += 1
            results["checks"].append({"label": f"Meta description: {desc_len} chars", "status": "warn",
                                       "detail": "Ideal: 120-160 characters."})
    else:
        results["checks"].append({"label": "No meta description", "status": "fail",
                                   "detail": "AI uses meta descriptions as content summaries."})
        results["actions"].append(("critical", "Add a meta description that summarizes the page content."))

    # --- Check 3: Open Graph tags (2 pts) ---
    og_title = soup.find("meta", attrs={"property": "og:title"})
    og_desc = soup.find("meta", attrs={"property": "og:description"})
    og_type = soup.find("meta", attrs={"property": "og:type"})
    og_count = sum(1 for x in [og_title, og_desc, og_type] if x)
    if og_count >= 2:
        results["score"] += 2
        results["checks"].append({"label": f"Open Graph tags: {og_count}/3 present", "status": "pass",
                                   "detail": "OG tags help AI understand content type and context."})
    elif og_count == 1:
        results["score"] += 1
        results["checks"].append({"label": "Partial Open Graph tags", "status": "warn",
                                   "detail": "Add og:title, og:description, and og:type."})
    else:
        results["checks"].append({"label": "No Open Graph tags", "status": "warn",
                                   "detail": "OG tags provide additional semantic context for AI systems."})
        results["actions"].append(("low", "Add Open Graph meta tags (og:title, og:description, og:type)."))

    # --- Check 4: Canonical URL (2 pts) ---
    canonical = soup.find("link", rel="canonical")
    if canonical and canonical.get("href"):
        results["score"] += 2
        results["checks"].append({"label": "Canonical URL set", "status": "pass",
                                   "detail": canonical["href"][:80]})
    else:
        results["checks"].append({"label": "No canonical URL", "status": "warn",
                                   "detail": "Canonical tags prevent AI from seeing duplicate content."})
        results["actions"].append(("medium", "Add a canonical URL to prevent duplicate content confusion."))

    # --- Check 5: Language declaration (2 pts) ---
    html_tag = soup.find("html")
    lang = html_tag.get("lang", "") if html_tag else ""
    if lang:
        results["score"] += 2
        results["checks"].append({"label": f"Language declared: {lang}", "status": "pass",
                                   "detail": "AI knows which language and locale this content targets."})
    else:
        results["checks"].append({"label": "No language attribute on <html>", "status": "warn",
                                   "detail": "Language declaration helps AI with locale-specific answers."})
        results["actions"].append(("low", "Add lang attribute to <html> tag (e.g., lang='en')."))

    # --- Check 6: Semantic HTML usage (3 pts) ---
    semantic_elements = ["article", "section", "nav", "main", "aside", "header", "footer", "figure", "figcaption"]
    found_semantic = [el for el in semantic_elements if soup.find(el)]
    if len(found_semantic) >= 4:
        results["score"] += 3
        results["checks"].append({"label": f"Strong semantic HTML: {', '.join(found_semantic)}", "status": "pass",
                                   "detail": "Semantic elements help AI understand page structure and content roles."})
    elif len(found_semantic) >= 2:
        results["score"] += 1
        results["checks"].append({"label": f"Some semantic HTML: {', '.join(found_semantic)}", "status": "warn",
                                   "detail": "More semantic elements would improve AI understanding."})
    else:
        results["checks"].append({"label": "Minimal semantic HTML", "status": "warn",
                                   "detail": "Page relies on generic divs instead of semantic elements."})
        results["actions"].append(("low", "Use semantic HTML elements (article, section, main, nav) to clarify content structure."))

    # --- Check 7: Hreflang (2 pts bonus if applicable, otherwise skip) ---
    hreflang = soup.find_all("link", rel="alternate", hreflang=True)
    if hreflang:
        results["score"] += 2
        langs = [l.get("hreflang") for l in hreflang]
        results["checks"].append({"label": f"Hreflang tags: {', '.join(langs[:5])}", "status": "pass",
                                   "detail": "AI knows which regional version of content to cite."})

    # Clamp
    results["score"] = min(results["score"], results["max"])

    pct = results["score"] / results["max"] * 100
    if pct >= 80:
        results["interpretation"] = "Excellent — Your semantic signals are clear. AI systems can confidently identify your content's topic, language, and context."
    elif pct >= 55:
        results["interpretation"] = "Good — Core semantic signals are present but some gaps could cause AI to misinterpret content context."
    elif pct >= 30:
        results["interpretation"] = "Fair — Important semantic signals are missing. AI systems may misunderstand or undervalue your content."
    else:
        results["interpretation"] = "Poor — Critical semantic metadata is absent. AI has very limited context about what your content is and who it's for."

    return results


# ══════════════════════════════════════════════════════════════════════════════
# DIMENSION 5: AUTHORITY & TRUST SIGNALS (15 points)
# ══════════════════════════════════════════════════════════════════════════════

def audit_authority_trust(soup, page_url, parsed_url, resp):
    """Check trust indicators that influence AI citation decisions."""
    results = {
        "score": 0,
        "max": 15,
        "checks": [],
        "interpretation": "",
        "actions": [],
    }

    # --- Check 1: HTTPS (3 pts) ---
    if parsed_url.scheme == "https":
        results["score"] += 3
        results["checks"].append({"label": "HTTPS enabled", "status": "pass",
                                   "detail": "Secure connection — baseline trust signal for AI."})
    else:
        results["checks"].append({"label": "No HTTPS", "status": "fail",
                                   "detail": "AI systems significantly downweight non-HTTPS sites."})
        results["actions"].append(("critical", "Enable HTTPS — this is a fundamental trust requirement."))

    # --- Check 2: About page / Company info linkable (2 pts) ---
    all_links = soup.find_all("a", href=True)
    about_links = [a for a in all_links if re.search(r'(about|about-us|who-we-are|our-team|our-story)', a.get("href", ""), re.I)]
    if about_links:
        results["score"] += 2
        results["checks"].append({"label": "About page linked", "status": "pass",
                                   "detail": "AI can find information about who runs this site."})
    else:
        results["checks"].append({"label": "No about page link found", "status": "warn",
                                   "detail": "AI looks for 'About' pages to verify business identity."})
        results["actions"].append(("medium", "Ensure your About page is linked from the main navigation."))

    # --- Check 3: Contact information (2 pts) ---
    contact_links = [a for a in all_links if re.search(r'(contact|get-in-touch)', a.get("href", ""), re.I)]
    phone_pattern = re.search(r'(?:tel:|phone|call).*?[\d\-\(\)]{10,}', str(soup), re.I)
    if contact_links or phone_pattern:
        results["score"] += 2
        results["checks"].append({"label": "Contact information accessible", "status": "pass",
                                   "detail": "AI trusts sites with verifiable contact details."})
    else:
        results["checks"].append({"label": "No contact information found", "status": "warn",
                                   "detail": "Visible contact info is a trust signal for AI."})
        results["actions"].append(("medium", "Add visible contact information (phone, email, address)."))

    # --- Check 4: Privacy policy / Terms (2 pts) ---
    legal_links = [a for a in all_links if re.search(r'(privacy|terms|legal|disclaimer)', a.get("href", ""), re.I)]
    if legal_links:
        results["score"] += 2
        results["checks"].append({"label": "Privacy/Terms pages linked", "status": "pass",
                                   "detail": "Legal pages signal a legitimate, trustworthy business."})
    else:
        results["checks"].append({"label": "No privacy/terms links found", "status": "warn",
                                   "detail": "Legal pages are standard trust signals."})
        results["actions"].append(("low", "Add footer links to Privacy Policy and Terms of Service."))

    # --- Check 5: Author/expert bio (3 pts) ---
    author_elements = soup.find_all(class_=re.compile(r"author|byline|bio|expert|writer|reviewer", re.I))
    author_rel = soup.find_all("a", rel="author")
    person_schema = False
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string)
            if isinstance(data, dict) and data.get("@type") == "Person":
                person_schema = True
            if isinstance(data, dict) and "author" in str(data):
                person_schema = True
        except:
            pass

    if author_elements or author_rel or person_schema:
        results["score"] += 3
        results["checks"].append({"label": "Author/expert attribution found", "status": "pass",
                                   "detail": "AI weights content from identifiable experts more heavily."})
    else:
        results["checks"].append({"label": "No author/expert attribution", "status": "fail",
                                   "detail": "Without identifiable authors, AI treats content as less authoritative."})
        results["actions"].append(("critical", "Add author bios with credentials — this directly impacts AI citation decisions in YMYL topics."))

    # --- Check 6: Social proof / external validation (3 pts) ---
    social_signals = 0

    # Social media links
    social_patterns = re.compile(r'(facebook|twitter|x\.com|linkedin|instagram|youtube|bbb\.org|trustpilot|yelp)', re.I)
    social_links = [a for a in all_links if social_patterns.search(a.get("href", ""))]
    if social_links:
        social_signals += 1

    # Review/rating indicators
    review_patterns = soup.find_all(class_=re.compile(r"review|rating|testimonial|star", re.I))
    if review_patterns:
        social_signals += 1

    # Certifications / badges
    cert_patterns = re.search(r'(BBB|accredit|certified|member of|affiliated|IAPDA|ABA|licensed\s+in)', str(soup), re.I)
    if cert_patterns:
        social_signals += 1

    trust_score = min(social_signals, 3)
    results["score"] += trust_score
    if social_signals >= 2:
        results["checks"].append({"label": f"External trust signals found ({social_signals} types)", "status": "pass",
                                   "detail": "Social profiles, reviews, and certifications boost AI confidence."})
    elif social_signals == 1:
        results["checks"].append({"label": "Limited external trust signals", "status": "warn",
                                   "detail": "Add more trust signals: social profiles, reviews, certifications."})
    else:
        results["checks"].append({"label": "No external trust signals found", "status": "fail",
                                   "detail": "AI looks for third-party validation before recommending businesses."})
        results["actions"].append(("medium", "Add links to social profiles, review platforms, and professional certifications."))

    # Clamp
    results["score"] = min(results["score"], results["max"])

    pct = results["score"] / results["max"] * 100
    if pct >= 80:
        results["interpretation"] = "Excellent — Strong authority and trust signals. AI systems have confidence in recommending your site as a credible source."
    elif pct >= 55:
        results["interpretation"] = "Good — Core trust signals are present but strengthening author attribution and external validation would increase AI citation likelihood."
    elif pct >= 30:
        results["interpretation"] = "Fair — Some trust signals exist but significant gaps reduce AI's confidence in your site's credibility."
    else:
        results["interpretation"] = "Poor — Critical trust signals are missing. AI systems are unlikely to cite content without clear authority indicators."

    return results


# ══════════════════════════════════════════════════════════════════════════════
# DIMENSION 6: CONTENT ACCESSIBILITY (10 points)
# ══════════════════════════════════════════════════════════════════════════════

def audit_content_accessibility(soup, resp, page_text):
    """Check if AI systems can actually read the content (JS dependency, rendering, etc.)."""
    results = {
        "score": 0,
        "max": 10,
        "checks": [],
        "interpretation": "",
        "actions": [],
    }

    html_text = resp.text if resp else ""

    # --- Check 1: Content-to-code ratio (3 pts) ---
    if html_text:
        text_len = len(page_text)
        html_len = len(html_text)
        ratio = text_len / html_len * 100 if html_len > 0 else 0
        if ratio >= 15:
            results["score"] += 3
            results["checks"].append({"label": f"Content-to-code ratio: {ratio:.1f}%", "status": "pass",
                                       "detail": "Good ratio — content is prominent relative to markup."})
        elif ratio >= 5:
            results["score"] += 1
            results["checks"].append({"label": f"Content-to-code ratio: {ratio:.1f}%", "status": "warn",
                                       "detail": "Low ratio suggests heavy framework code or thin content."})
        else:
            results["checks"].append({"label": f"Content-to-code ratio: {ratio:.1f}%", "status": "fail",
                                       "detail": "Very low — most of the page is code, not content."})
            results["actions"].append(("medium", "Increase visible text content relative to HTML/JS code."))

    # --- Check 2: JavaScript dependency (3 pts) ---
    # Count JS files and inline scripts
    js_files = soup.find_all("script", src=True)
    inline_scripts = soup.find_all("script", src=False)
    inline_scripts = [s for s in inline_scripts if s.string and len(s.string.strip()) > 50
                      and s.get("type", "") != "application/ld+json"]

    # Check for SPA frameworks
    spa_indicators = re.search(r'(react|angular|vue|__next|__nuxt|gatsby|svelte)', html_text.lower())

    # Check if main content is in noscript or if there's a noscript warning
    noscript = soup.find("noscript")
    noscript_warning = noscript and ("javascript" in noscript.get_text().lower() if noscript.get_text() else False)

    if len(js_files) <= 10 and not spa_indicators:
        results["score"] += 3
        results["checks"].append({"label": f"Moderate JS usage ({len(js_files)} external scripts)", "status": "pass",
                                   "detail": "Content is likely server-rendered and accessible to AI crawlers."})
    elif spa_indicators:
        results["score"] += 1
        framework = spa_indicators.group(1)
        results["checks"].append({"label": f"SPA framework detected ({framework})", "status": "warn",
                                   "detail": "Some AI crawlers may not execute JavaScript — ensure server-side rendering."})
        results["actions"].append(("medium", f"Verify that key content is server-rendered (SSR/SSG) since {framework} is detected. AI crawlers often can't execute JS."))
    elif len(js_files) > 15:
        results["score"] += 1
        results["checks"].append({"label": f"Heavy JS usage ({len(js_files)} scripts)", "status": "warn",
                                   "detail": "Heavy JavaScript may slow AI crawlers or hide content."})
    else:
        results["score"] += 2

    # --- Check 3: Images with alt text (2 pts) ---
    images = soup.find_all("img")
    if images:
        with_alt = [img for img in images if img.get("alt", "").strip()]
        pct_alt = len(with_alt) / len(images) * 100 if images else 0
        if pct_alt >= 80:
            results["score"] += 2
            results["checks"].append({"label": f"Image alt text: {pct_alt:.0f}% ({len(with_alt)}/{len(images)})", "status": "pass",
                                       "detail": "AI can understand image context through alt text."})
        elif pct_alt >= 50:
            results["score"] += 1
            results["checks"].append({"label": f"Image alt text: {pct_alt:.0f}% ({len(with_alt)}/{len(images)})", "status": "warn",
                                       "detail": "Some images missing alt text."})
            results["actions"].append(("low", "Add descriptive alt text to all images."))
        else:
            results["checks"].append({"label": f"Image alt text: {pct_alt:.0f}% ({len(with_alt)}/{len(images)})", "status": "fail",
                                       "detail": "Most images lack alt text — AI can't understand visual content."})
            results["actions"].append(("medium", "Add descriptive alt text to all images."))
    else:
        results["score"] += 1  # No images isn't necessarily bad
        results["checks"].append({"label": "No images found", "status": "info", "detail": "Page has no images."})

    # --- Check 4: Page load / response (2 pts) ---
    if resp:
        status = resp.status_code
        if status == 200:
            results["score"] += 2
            # Check response time from headers if available
            content_length = resp.headers.get("content-length", "")
            results["checks"].append({"label": f"HTTP {status} OK", "status": "pass",
                                       "detail": "Page loads successfully for AI crawlers."})
        elif status in (301, 302):
            results["score"] += 1
            results["checks"].append({"label": f"HTTP {status} Redirect", "status": "warn",
                                       "detail": "Redirects add latency for AI crawlers."})
        else:
            results["checks"].append({"label": f"HTTP {status}", "status": "fail",
                                       "detail": f"Non-200 status may prevent AI from accessing content."})

    # Clamp
    results["score"] = min(results["score"], results["max"])

    pct = results["score"] / results["max"] * 100
    if pct >= 80:
        results["interpretation"] = "Excellent — Content is readily accessible to AI crawlers. Server-rendered content with good text-to-code ratio."
    elif pct >= 50:
        results["interpretation"] = "Good — Content is mostly accessible but some technical factors could hinder AI extraction."
    elif pct >= 30:
        results["interpretation"] = "Fair — Technical barriers may prevent some AI systems from accessing your full content."
    else:
        results["interpretation"] = "Poor — Significant accessibility issues. AI crawlers may not be able to read your content at all."

    return results


# ══════════════════════════════════════════════════════════════════════════════
# MAIN AUDIT ORCHESTRATOR
# ══════════════════════════════════════════════════════════════════════════════

def run_full_audit(url, progress_callback=None):
    """Run all 6 dimension audits and return consolidated results."""

    parsed_url = urlparse(url)
    base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"

    # Step 1: Fetch the page
    if progress_callback:
        progress_callback.progress(10, text="Fetching page content…")
    resp, err = fetch_url(url)
    if err or not resp:
        raise Exception(f"Could not fetch {url}: {err}")
    if resp.status_code >= 400:
        raise Exception(f"HTTP {resp.status_code} for {url}")

    html = resp.text
    soup = BeautifulSoup(html, "lxml")

    # Extract visible text
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    page_text = soup.get_text(separator=" ", strip=True)

    # Re-parse fresh soup for analysis (we decomposed tags above)
    soup = BeautifulSoup(html, "lxml")

    # Step 2: Run dimension audits
    if progress_callback:
        progress_callback.progress(25, text="Checking AI crawlability…")
    dim1 = audit_crawlability(base_url, parsed_url)

    if progress_callback:
        progress_callback.progress(40, text="Analyzing structured data…")
    dim2 = audit_structured_data(soup, url)

    if progress_callback:
        progress_callback.progress(55, text="Evaluating content citability…")
    dim3 = audit_content_citability(soup, page_text)

    if progress_callback:
        progress_callback.progress(70, text="Checking semantic clarity…")
    dim4 = audit_semantic_clarity(soup, url, resp)

    if progress_callback:
        progress_callback.progress(80, text="Assessing authority & trust…")
    dim5 = audit_authority_trust(soup, url, parsed_url, resp)

    if progress_callback:
        progress_callback.progress(90, text="Testing content accessibility…")
    dim6 = audit_content_accessibility(soup, resp, page_text)

    # Step 3: Calculate total score
    total_score = dim1["score"] + dim2["score"] + dim3["score"] + dim4["score"] + dim5["score"] + dim6["score"]
    total_max = dim1["max"] + dim2["max"] + dim3["max"] + dim4["max"] + dim5["max"] + dim6["max"]

    # Rating
    pct = total_score / total_max * 100
    if pct >= 85:
        rating = "Excellent"
        rating_color = "#16a34a"
        summary = "Your site is well-prepared for AI search engines. Minor optimizations can push you to the top."
    elif pct >= 70:
        rating = "Very Good"
        rating_color = "#22c55e"
        summary = "Strong AI visibility foundations with room for targeted improvements."
    elif pct >= 55:
        rating = "Good"
        rating_color = "#eab308"
        summary = "Solid base but meaningful gaps exist across several dimensions."
    elif pct >= 40:
        rating = "Fair"
        rating_color = "#f97316"
        summary = "Significant work needed. AI systems are likely overlooking your content."
    else:
        rating = "Poor"
        rating_color = "#ef4444"
        summary = "Major improvements required across most dimensions. AI platforms cannot effectively use your content."

    # Collect and prioritize all actions
    all_actions = []
    dim_names = [
        ("AI Crawlability", dim1),
        ("Structured Data & Schema", dim2),
        ("Content Citability", dim3),
        ("Semantic Clarity", dim4),
        ("Authority & Trust", dim5),
        ("Content Accessibility", dim6),
    ]
    for dim_name, dim in dim_names:
        for priority, action in dim.get("actions", []):
            all_actions.append({"priority": priority, "action": action, "dimension": dim_name})

    # Sort: critical > medium > low
    priority_order = {"critical": 0, "medium": 1, "low": 2}
    all_actions.sort(key=lambda x: priority_order.get(x["priority"], 3))

    if progress_callback:
        progress_callback.progress(100, text="Complete!")
        time.sleep(0.3)

    return {
        "url": url,
        "total_score": total_score,
        "total_max": total_max,
        "rating": rating,
        "rating_color": rating_color,
        "summary": summary,
        "dimensions": {
            "crawlability": dim1,
            "structured_data": dim2,
            "content_citability": dim3,
            "semantic_clarity": dim4,
            "authority_trust": dim5,
            "content_accessibility": dim6,
        },
        "top_actions": all_actions[:10],
        "all_actions": all_actions,
        "schemas_found": dim2.get("schemas_found", []),
    }
