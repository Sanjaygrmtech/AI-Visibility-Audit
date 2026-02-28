# GA4 AI Traffic Tracking — Setup Guide
## Track Visitors Arriving from AI Platforms

### Step 1: Create a Custom Segment in GA4 Explorations

Go to: GA4 → Explore → Create New Exploration → Click "Segments" → New Segment → Session Segment

**Segment Name:** `AI Platform Traffic`

**Condition:** Session source matches regex:

```
chatgpt|openai|chat\.openai\.com|perplexity|perplexity\.ai|gemini|bard|copilot|bing\.com/chat|claude|anthropic|you\.com|phind|poe\.com|mistral|grok|meta\.ai|deepseek
```

### Step 2: Create a Second Segment for AI Referral Traffic

**Segment Name:** `AI Referral Sessions`

**Condition:** Add these as OR conditions:

| Condition | Dimension | Match Type | Value |
|-----------|-----------|------------|-------|
| 1 | Session source | matches regex | `chatgpt\|openai\|perplexity\|claude\|anthropic\|copilot\|gemini\|bard\|you\.com\|phind\|poe\|grok\|meta\.ai\|deepseek` |
| 2 | Session medium | exactly matches | `referral` |
| 3 | Page referrer | matches regex | `chat\.openai\.com\|perplexity\.ai\|gemini\.google\.com\|copilot\.microsoft\.com\|claude\.ai\|you\.com\|phind\.com\|poe\.com` |

### Step 3: Create GA4 Custom Report

Go to: GA4 → Reports → Library → Create New Report

**Dimensions:**
- Session source
- Session medium  
- Landing page

**Metrics:**
- Sessions
- Engaged sessions
- Engagement rate
- Conversions (or Key events)
- Average engagement time

**Filter:** Apply the AI Platform Traffic segment

### Step 4: Set Up a Custom Channel Group

Go to: GA4 → Admin → Data Display → Channel Groups → Create New

**Channel Name:** `AI Search`

**Conditions (OR logic):**
- Source matches regex: `chatgpt|openai|perplexity|claude|anthropic|copilot|gemini|bard|you\.com|phind|poe|grok|meta\.ai|deepseek`
- Medium matches regex: `referral|organic`
- AND Source matches regex: `chat\.openai|perplexity|claude|copilot|gemini`

### Step 5: Looker Studio Dashboard (Optional)

If you use Looker Studio, create a calculated field:

```
CASE
  WHEN REGEXP_MATCH(Session source, '(?i)(chatgpt|openai|perplexity|claude|anthropic|copilot|gemini|bard|you\\.com|phind|poe|grok|meta\\.ai|deepseek)')
  THEN "AI Platform"
  ELSE "Other"
END
```

### Known AI Referral Domains (Updated Feb 2026)

| Platform | Referral Domain | Notes |
|----------|----------------|-------|
| ChatGPT | chat.openai.com | Browsing mode referrals |
| Perplexity | perplexity.ai | Always sends referrer |
| Google Gemini | gemini.google.com | May appear as google referral |
| Google AI Overviews | google.com | Hard to distinguish from regular Google — look for "ai_overview" in URL params |
| Bing Copilot | copilot.microsoft.com | Also bing.com/chat |
| Claude | claude.ai | Web search referrals |
| You.com | you.com | AI search engine |
| Phind | phind.com | Developer-focused AI search |
| Meta AI | meta.ai | Facebook/Instagram AI |
| Grok | x.com, grok.x.ai | X/Twitter AI |
| DeepSeek | deepseek.com | Growing AI platform |

### Important Notes

1. **Google AI Overviews** are the hardest to track — they often show as regular Google organic traffic. Watch for:
   - Increased branded search without corresponding campaign activity
   - Landing pages that get traffic but aren't ranking in traditional SERPs
   - The GA4 "Google organic" bucket growing faster than GSC click data explains

2. **Some AI platforms don't send referrer headers** — especially when summarizing content without linking. This means your AI traffic is likely HIGHER than what GA4 shows.

3. **Set up these segments ASAP** — GA4 doesn't backfill custom segments. You'll only see data from the date you create them forward.

4. **Review weekly** — AI referral patterns change fast. New platforms emerge, existing ones change how they send referrers.
