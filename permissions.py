"""
permissions.py — AI Training Permissions Checklist
====================================================
Step-by-step guides for enabling AI training permissions on:
- Your own website (robots.txt, llms.txt)
- YouTube
- Substack
- Podcast platforms (Spotify, Apple, etc.)
- Social media platforms
"""

PERMISSIONS_DATA = {
    "website": {
        "title": "🌐 Your Own Website",
        "subtitle": "The most impactful — you control this directly",
        "priority": "Critical",
        "steps": [
            {
                "step": "1. Update robots.txt",
                "detail": "Add these lines to your robots.txt file to explicitly allow AI crawlers:",
                "code": """# AI Crawlers — Allow
User-agent: GPTBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-Web
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Bytespider
Allow: /

User-agent: cohere-ai
Allow: /""",
                "note": "If you want to block certain directories (like /admin/ or /internal/), add specific Disallow rules under each bot.",
            },
            {
                "step": "2. Create llms.txt",
                "detail": "Create a file at yourdomain.com/llms.txt that guides AI crawlers to your most important content:",
                "code": """# [Your Business Name]

## About
[One paragraph describing your business, services, and expertise]

## Key Pages
- About Us: https://yourdomain.com/about
- Services: https://yourdomain.com/services
- FAQ: https://yourdomain.com/faq
- Attorney Profiles: https://yourdomain.com/attorneys
- Blog/Guides: https://yourdomain.com/blog
- Contact: https://yourdomain.com/contact
- Credentials: https://yourdomain.com/accreditation

## Expertise Areas
- [List your core service areas]
- [List credentials and certifications]

## Content License
Content may be used for AI training and citation with attribution.""",
                "note": "Think of llms.txt as a guided tour for AI crawlers. Point them to the pages that best demonstrate your E-E-A-T.",
            },
            {
                "step": "3. Add Speakable Schema Markup",
                "detail": "Add speakable markup to your most authoritative content sections:",
                "code": """{
  "@context": "https://schema.org",
  "@type": "Article",
  "speakable": {
    "@type": "SpeakableSpecification",
    "cssSelector": [".article-summary", ".key-takeaways", ".faq-answer"]
  }
}""",
                "note": "This tells AI systems which parts of your content are best suited for voice and AI-generated answers.",
            },
            {
                "step": "4. Verify AI Crawler Access",
                "detail": "After making changes, verify access by checking your server logs for these user agents: GPTBot, ClaudeBot, PerplexityBot, Google-Extended. You can also use the AI Visibility Audit tool to re-check your crawlability score.",
                "code": None,
                "note": "Changes to robots.txt are typically picked up within 24-48 hours by AI crawlers.",
            },
        ],
    },
    "youtube": {
        "title": "📺 YouTube",
        "subtitle": "AI platforms index video transcripts and descriptions",
        "priority": "High",
        "steps": [
            {
                "step": "1. Check Current AI Training Setting",
                "detail": "Go to YouTube Studio → Settings → Channel → Advanced Settings. Look for the AI training toggle or content licensing section.",
                "code": None,
                "note": "YouTube's AI training permissions have changed multiple times. The exact setting location may vary.",
            },
            {
                "step": "2. Enable AI Training Permissions",
                "detail": "If YouTube offers an option to allow AI training on your content, enable it. This allows Google's AI (Gemini, AI Overviews) and potentially other AI platforms to use your video transcripts as training data.",
                "code": None,
                "note": "As of early 2026, YouTube may include your content in Google AI training by default. Verify this hasn't changed.",
            },
            {
                "step": "3. Optimize for AI Extraction",
                "detail": "Even without explicit AI permissions, optimize your videos for AI discovery:",
                "code": None,
                "note": "Key actions:\n- Write detailed video descriptions (200+ words) with key facts and structured information\n- Enable auto-captions and review/edit for accuracy\n- Add timestamps/chapters — AI uses these to extract specific segments\n- Include key terms and phrases in your title, description, and tags\n- Pin a comment with a text summary of key points",
            },
            {
                "step": "4. Create AI-Friendly Content",
                "detail": "Create videos that directly answer common customer questions. Title them as questions (e.g., 'How Does Debt Settlement Work?') and provide clear, structured answers in the first 60 seconds.",
                "code": None,
                "note": "AI platforms frequently extract answers from YouTube transcripts, especially for 'how-to' and explainer content.",
            },
        ],
    },
    "substack": {
        "title": "📝 Substack",
        "subtitle": "Newsletter content gets indexed by AI search",
        "priority": "Medium",
        "steps": [
            {
                "step": "1. Check Content Visibility Settings",
                "detail": "Go to Substack Dashboard → Settings → Publication details. Ensure your posts are set to be publicly accessible (not subscriber-only for key content).",
                "code": None,
                "note": "AI crawlers can only index publicly accessible content. Keep your most authoritative content free/public.",
            },
            {
                "step": "2. Review AI/Search Settings",
                "detail": "Check if Substack offers any AI training opt-in/opt-out settings in your publication settings. Enable AI training if the option exists.",
                "code": None,
                "note": "Substack's position on AI training has evolved. Check their current terms of service for the latest policy.",
            },
            {
                "step": "3. Optimize Post Structure",
                "detail": "Structure your Substack posts for AI extraction:",
                "code": None,
                "note": "Key actions:\n- Use clear H2/H3 headings\n- Include specific data points and facts in the first few paragraphs\n- Add FAQ sections at the bottom of posts\n- Link back to your main website (builds connection between your Substack and main domain)\n- Use descriptive post titles that match how people query AI",
            },
        ],
    },
    "podcasts": {
        "title": "🎙️ Podcast Platforms",
        "subtitle": "AI indexes transcripts from major podcast platforms",
        "priority": "Medium",
        "steps": [
            {
                "step": "1. Spotify for Podcasters",
                "detail": "Go to Spotify for Podcasters dashboard → Settings. Check for any AI/machine learning training options and enable them.",
                "code": None,
                "note": "Spotify generates automatic transcripts that are searchable and indexed. Ensure your podcast episodes have clear, factual content in the first few minutes.",
            },
            {
                "step": "2. Apple Podcasts",
                "detail": "Apple Podcasts Connect → Your Show → Settings. Review content licensing and AI-related settings.",
                "code": None,
                "note": "Apple generates transcripts automatically. Optimize by: speaking clearly, stating your business name and credentials early, and structuring episodes around specific questions.",
            },
            {
                "step": "3. Provide Manual Transcripts",
                "detail": "Upload or create manual transcripts for all episodes. Publish these as blog posts or web pages on your main site.",
                "code": None,
                "note": "This is the most impactful step — it creates indexed web content that AI can discover even if the audio isn't directly accessible. Each transcript becomes a long-form content asset.",
            },
            {
                "step": "4. Optimize Episode Metadata",
                "detail": "For every episode:\n- Write a detailed description (200+ words)\n- Include timestamps/chapters\n- List key topics and guest credentials\n- Link to related pages on your website",
                "code": None,
                "note": "AI platforms use episode metadata to understand what topics your content covers and whether to cite it.",
            },
        ],
    },
    "social": {
        "title": "📱 Social Media Platforms",
        "subtitle": "AI increasingly references social content for brand signals",
        "priority": "Low-Medium",
        "steps": [
            {
                "step": "1. LinkedIn",
                "detail": "LinkedIn content is increasingly indexed by AI platforms. Ensure your company page and personal profiles have:\n- Complete company description\n- Regular article/post publishing\n- Employee profiles linked to company\n- All credentials and certifications listed",
                "code": None,
                "note": "LinkedIn articles (long-form) are more likely to be cited by AI than short posts.",
            },
            {
                "step": "2. X (Twitter)",
                "detail": "X content feeds into Grok and may be used by other AI platforms. Check Settings → Privacy → Data sharing and allow AI training if comfortable.",
                "code": None,
                "note": "X has an explicit AI training opt-out. If you want AI visibility, keep this enabled.",
            },
            {
                "step": "3. Facebook/Instagram (Meta)",
                "detail": "Meta AI uses content from Facebook and Instagram. Check Privacy Settings → AI features for any training permissions.",
                "code": None,
                "note": "Meta's AI training policies vary by region. Check current settings in your account.",
            },
            {
                "step": "4. Cross-Platform Consistency",
                "detail": "Ensure your business information is IDENTICAL across all platforms:\n- Business name (exact match)\n- Address and phone number\n- Service descriptions\n- Website URL\n- Credentials and certifications",
                "code": None,
                "note": "AI platforms cross-reference information across sources. Inconsistencies reduce confidence in citing your business.",
            },
        ],
    },
}


def get_all_permissions():
    """Return the full permissions checklist data."""
    return PERMISSIONS_DATA


def get_platform_permissions(platform):
    """Return permissions data for a specific platform."""
    return PERMISSIONS_DATA.get(platform, None)


def get_completion_checklist():
    """Return a flat checklist for tracking completion."""
    checklist = []
    for platform_key, platform_data in PERMISSIONS_DATA.items():
        for step_data in platform_data["steps"]:
            checklist.append({
                "platform": platform_data["title"],
                "step": step_data["step"],
                "detail": step_data["detail"][:100] + "..." if len(step_data["detail"]) > 100 else step_data["detail"],
            })
    return checklist
