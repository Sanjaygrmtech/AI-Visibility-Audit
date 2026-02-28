"""
AI Visibility Audit — GEO Command Center
==========================================
Modules:
1. AI Visibility Audit (6 dimensions, 100 points)
2. Three-Phase Fix Framework
3. Fan-Out Query Generator (25 queries)
4. AI Permissions Checklist
5. GA4 AI Traffic Setup
6. 90-Day GEO Action Plan
"""

import streamlit as st
import json
import time
from auditor import run_full_audit
from report import render_report
from fanout import generate_fanout_queries
from planner import generate_three_phase_plan, generate_90_day_plan
from permissions import get_all_permissions

st.set_page_config(
    page_title="AI Visibility Audit — GEO Command Center",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,700&family=JetBrains+Mono:wght@400;500&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.block-container { max-width: 1100px; padding-top: 1.5rem; }
.hero-box { background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%); border: 1px solid #334155; border-radius: 16px; padding: 2rem; text-align: center; margin-bottom: 1.5rem; }
.hero-box h1 { color: #f8fafc; font-size: 2rem; font-weight: 700; margin: 0 0 0.3rem 0; letter-spacing: -0.02em; }
.hero-box p { color: #94a3b8; font-size: 0.95rem; margin: 0; }
.score-card { border-radius: 16px; padding: 2rem; text-align: center; border: 1px solid #e2e8f0; }
.score-number { font-size: 4.5rem; font-weight: 700; font-family: 'JetBrains Mono', monospace; line-height: 1; margin: 0; }
.score-label { font-size: 1.1rem; font-weight: 500; margin-top: 0.25rem; }
.score-subtitle { font-size: 0.85rem; color: #64748b; margin-top: 0.5rem; }
.dim-card { background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem; transition: box-shadow 0.2s; }
.dim-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
.dim-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem; }
.dim-name { font-weight: 600; font-size: 1rem; color: #1e293b; }
.dim-bar { height: 8px; border-radius: 4px; background: #f1f5f9; overflow: hidden; margin-bottom: 0.75rem; }
.dim-fill { height: 100%; border-radius: 4px; transition: width 0.6s ease; }
.dim-detail { font-size: 0.85rem; color: #475569; line-height: 1.6; }
.action-item { background: #fffbeb; border-left: 4px solid #f59e0b; padding: 0.75rem 1rem; border-radius: 0 8px 8px 0; margin-bottom: 0.5rem; font-size: 0.9rem; }
.action-critical { background: #fef2f2; border-left-color: #ef4444; }
.action-good { background: #f0fdf4; border-left-color: #22c55e; }
.phase-card { border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem; border: 1px solid #e2e8f0; }
.phase-1 { background: #f0fdf4; border-color: #86efac; }
.phase-2 { background: #fefce8; border-color: #fde047; }
.phase-3 { background: #eff6ff; border-color: #93c5fd; }
.milestone { background: #f0f9ff; border-left: 3px solid #3b82f6; padding: 0.5rem 0.75rem; border-radius: 0 6px 6px 0; font-size: 0.85rem; color: #1e40af; margin-top: 0.5rem; }
.query-card { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 0.6rem 1rem; margin-bottom: 0.4rem; font-size: 0.9rem; }
.footer-note { text-align: center; color: #94a3b8; font-size: 0.8rem; margin-top: 3rem; padding-bottom: 2rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-box">
    <h1>🔍 AI Visibility Audit — GEO Command Center</h1>
    <p>Audit · Plan · Optimize your AI search visibility across ChatGPT, Perplexity, Gemini & Google AI Overviews</p>
</div>
""", unsafe_allow_html=True)

# ── Tabs ─────────────────────────────────────────────────────────────────────
tab_audit, tab_phases, tab_plan, tab_fanout, tab_perms, tab_ga4 = st.tabs([
    "🔍 AI Audit",
    "🔧 Three-Phase Framework",
    "📅 90-Day Plan",
    "🔎 Fan-Out Queries",
    "🔓 AI Permissions",
    "📊 GA4 Setup",
])

# ═══════════════════ TAB 1: AI AUDIT ═════════════════════════════════════════
with tab_audit:
    col_input, col_btn = st.columns([4, 1])
    with col_input:
        url = st.text_input("Enter any website URL", placeholder="https://www.ovlg.com", label_visibility="collapsed", key="audit_url_input")
    with col_btn:
        run_audit = st.button("Run Audit", type="primary", use_container_width=True)

    if not run_audit and "results" not in st.session_state:
        st.markdown("---")
        st.markdown("### What This Tool Checks")
        st.markdown("Scores your website across **6 dimensions** (100 points) that determine AI citation likelihood.")
        dims = [
            ("🤖 AI Crawlability", "Checks robots.txt for GPTBot, ClaudeBot, PerplexityBot, Google-Extended. Also checks llms.txt and sitemap.", 20),
            ("📐 Structured Data", "Organization, FAQPage, Article, Service, BreadcrumbList, Speakable schema types.", 20),
            ("📝 Content Citability", "Heading hierarchy, answer-ready formatting, specific claims, E-E-A-T signals, content depth.", 20),
            ("🔍 Semantic Clarity", "Meta tags, Open Graph, canonical URLs, language declaration, semantic HTML.", 15),
            ("🏛️ Authority & Trust", "HTTPS, author attribution, about page, contact info, social proof, certifications.", 15),
            ("📄 Content Accessibility", "JavaScript dependency, content-to-code ratio, image alt text, HTTP status.", 10),
        ]
        for name, desc, w in dims:
            st.markdown(f"""<div class="dim-card"><div class="dim-header"><span class="dim-name">{name}</span><span style="color:#64748b;font-size:0.85rem;">{w} pts</span></div><div class="dim-detail">{desc}</div></div>""", unsafe_allow_html=True)

    if run_audit:
        if not url or not url.strip():
            st.error("Please enter a URL.")
            st.stop()
        clean_url = url.strip()
        if not clean_url.startswith(("http://", "https://")):
            clean_url = "https://" + clean_url
        with st.spinner("Running AI Visibility Audit… 15-30 seconds."):
            progress = st.progress(0, text="Fetching page…")
            try:
                results = run_full_audit(clean_url, progress_callback=progress)
                st.session_state["results"] = results
                st.session_state["audit_url"] = clean_url
                progress.empty()
            except Exception as e:
                progress.empty()
                st.error(f"Audit failed: {str(e)}")
                st.stop()

    if "results" in st.session_state:
        render_report(st.session_state["results"], st.session_state["audit_url"])

# ═══════════════════ TAB 2: THREE-PHASE FRAMEWORK ════════════════════════════
with tab_phases:
    if "results" not in st.session_state:
        st.info("⬅️ Run an AI Audit first to generate your three-phase fix framework.")
    else:
        results = st.session_state["results"]
        phases = generate_three_phase_plan(results)

        st.markdown("### 🔧 Three-Phase Fix Framework")
        st.markdown(f"Based on your score of **{results['total_score']}/100 ({results['rating']})** — prioritized by effort and impact.")

        for phase_num, phase_key, phase_label, phase_desc, phase_cls in [
            (1, "phase1", "Phase 1: Quick Wins (Week 1-2)", "Minimal effort, immediate impact. Fix these today.", "phase-1"),
            (2, "phase2", "Phase 2: Foundation Building (Week 3-6)", "Technical infrastructure and content structure.", "phase-2"),
            (3, "phase3", "Phase 3: Authority Scaling (Week 7-12)", "Content creation, citation building, competitive positioning.", "phase-3"),
        ]:
            color_emoji = "🟢" if phase_num == 1 else "🟡" if phase_num == 2 else "🔵"
            st.markdown(f"""<div class="phase-card {phase_cls}"><strong>{color_emoji} {phase_label}</strong><br><span style="font-size:0.85rem;color:#475569;">{phase_desc}</span></div>""", unsafe_allow_html=True)
            items = phases[phase_key]
            if items:
                for item in items:
                    icon = "🔴" if item["priority"] == "critical" else "🟡" if item["priority"] == "medium" else "🟢"
                    st.markdown(f"{icon} **{item['dimension']}**: {item['action']}")
            else:
                st.markdown("✅ No actions needed for this phase.")
            st.markdown("")

# ═══════════════════ TAB 3: 90-DAY PLAN ══════════════════════════════════════
with tab_plan:
    if "results" not in st.session_state:
        st.info("⬅️ Run an AI Audit first to generate your 90-day action plan.")
    else:
        results = st.session_state["results"]
        plan = generate_90_day_plan(results)

        st.markdown("### 📅 90-Day GEO Action Plan")

        col_base, col_arrow, col_target = st.columns([2, 1, 2])
        with col_base:
            st.markdown(f"""<div class="score-card" style="background:#fef2f2;border-color:#fca5a5;">
                <p class="score-number" style="color:#ef4444;font-size:2.5rem;">{plan['baseline_score']}</p>
                <p class="score-label" style="color:#ef4444;">Baseline</p></div>""", unsafe_allow_html=True)
        with col_arrow:
            st.markdown("<div style='text-align:center;padding-top:1.5rem;font-size:2rem;color:#64748b;'>→</div>", unsafe_allow_html=True)
        with col_target:
            st.markdown(f"""<div class="score-card" style="background:#f0fdf4;border-color:#86efac;">
                <p class="score-number" style="color:#16a34a;font-size:2.5rem;">{plan['target_score']}</p>
                <p class="score-label" style="color:#16a34a;">Target (90 days)</p></div>""", unsafe_allow_html=True)

        st.markdown("#### Priority Dimensions")
        for dim in plan["weakest_dimensions"]:
            pct = dim["pct"]
            c = "#ef4444" if pct < 40 else "#f97316" if pct < 60 else "#eab308"
            st.markdown(f"""<div class="dim-card"><div class="dim-header"><span class="dim-name">{dim['label']}</span>
                <span style="font-family:'JetBrains Mono',monospace;font-weight:700;color:{c};">{dim['score']}/{dim['max']}</span></div>
                <div class="dim-bar"><div class="dim-fill" style="width:{pct}%;background:{c};"></div></div>
                <div class="dim-detail">Gap: {dim['gap']} points recoverable</div></div>""", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### Week-by-Week Plan")
        current_phase = ""
        for week in plan["weeks"]:
            if week["phase"] != current_phase:
                current_phase = week["phase"]
                st.markdown(f"##### {current_phase}")
            with st.expander(f"Week {week['week']}: {week['title']}"):
                for task in week["tasks"]:
                    st.markdown(f"☐ {task}")
                st.markdown(f"""<div class="milestone">🎯 <strong>Milestone:</strong> {week['milestone']}</div>""", unsafe_allow_html=True)

# ═══════════════════ TAB 4: FAN-OUT QUERIES ══════════════════════════════════
with tab_fanout:
    st.markdown("### 🔎 Fan-Out Query Generator")
    st.markdown("Generate 25 queries people ask AI platforms — and where your brand should appear.")

    col_kw, col_biz = st.columns(2)
    with col_kw:
        seed_input = st.text_area("Seed keywords (one per line)", placeholder="debt settlement\ndebt relief attorney\ncredit card debt help", height=120)
    with col_biz:
        biz_name = st.text_input("Business name (optional)", placeholder="OVLG")
        location = st.text_input("Location (optional)", placeholder="United States")
        audience = st.text_input("Target audience (optional)", placeholder="people with $10,000+ debt")

    if st.button("Generate 25 Queries", type="primary"):
        seeds = [s.strip() for s in seed_input.strip().split("\n") if s.strip()]
        if not seeds:
            st.error("Enter at least one seed keyword.")
        else:
            result = generate_fanout_queries(seeds, biz_name, location, audience)
            st.session_state["fanout_results"] = result

    if "fanout_results" in st.session_state:
        result = st.session_state["fanout_results"]
        st.markdown("---")
        st.markdown(f"#### Top 25 Target Queries")
        st.caption(f"Generated {result['total_generated']} total from {len(result['seed_keywords'])} seeds. Top 25 balanced across categories.")

        for i, q in enumerate(result["top_25"], 1):
            st.markdown(f"""<div class="query-card"><strong>{i}.</strong> {q}</div>""", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### Full Library by Category")
        for cat_key, cat_label in result["category_labels"].items():
            queries = result["all_queries"].get(cat_key, [])
            if queries:
                with st.expander(f"{cat_label} ({len(queries)} queries)"):
                    for q in queries:
                        st.markdown(f"• {q}")

        st.markdown("---")
        st.markdown("#### How to Use These")
        st.markdown("""
1. **Test now**: Paste each into ChatGPT, Perplexity, Gemini. Does your brand appear?
2. **Map gaps**: Queries where competitors appear but you don't = content priorities.
3. **Create content**: Build pages that directly answer each gap query.
4. **Re-test monthly**: Track which queries start returning your brand.
""")
        export_text = "\n".join(f"{i+1}. {q}" for i, q in enumerate(result["top_25"]))
        st.download_button("📥 Download Queries", export_text, "ai_fanout_queries.txt", "text/plain")

# ═══════════════════ TAB 5: AI PERMISSIONS ═══════════════════════════════════
with tab_perms:
    st.markdown("### 🔓 AI Training Permissions Checklist")
    st.markdown("Enable AI platforms to discover, learn from, and cite your content.")

    perms = get_all_permissions()
    for platform_key, platform in perms.items():
        with st.expander(f"{platform['title']} — Priority: {platform['priority']}"):
            st.markdown(f"*{platform['subtitle']}*")
            for step_data in platform["steps"]:
                st.markdown(f"**{step_data['step']}**")
                st.markdown(step_data["detail"])
                if step_data.get("code"):
                    st.code(step_data["code"], language="text")
                if step_data.get("note"):
                    st.info(step_data["note"])
                st.markdown("")

# ═══════════════════ TAB 6: GA4 SETUP ════════════════════════════════════════
with tab_ga4:
    st.markdown("### 📊 GA4 AI Traffic Tracking Setup")
    st.markdown("Track visitors arriving from AI platforms. **Set up NOW** — GA4 doesn't backfill.")

    st.markdown("#### Step 1: Create AI Traffic Segment")
    st.markdown("**GA4 → Explore → New Exploration → Segments → New Session Segment**")
    st.markdown("Name: `AI Platform Traffic` | Condition: Session source matches regex:")
    st.code("chatgpt|openai|chat\\.openai\\.com|perplexity|perplexity\\.ai|gemini|bard|copilot|bing\\.com/chat|claude|anthropic|you\\.com|phind|poe\\.com|mistral|grok|meta\\.ai|deepseek")

    st.markdown("#### Step 2: Create Custom Channel Group")
    st.markdown("**GA4 → Admin → Data Display → Channel Groups → Create New**")
    st.markdown("Name: `AI Search` | Source matches regex:")
    st.code("chatgpt|openai|perplexity|claude|anthropic|copilot|gemini|bard|you\\.com|phind|poe|grok|meta\\.ai|deepseek")

    st.markdown("#### Step 3: Looker Studio Formula")
    st.code("""CASE
  WHEN REGEXP_MATCH(Session source, '(?i)(chatgpt|openai|perplexity|claude|anthropic|copilot|gemini|bard|you\\\\.com|phind|poe|grok|meta\\\\.ai|deepseek)')
  THEN "AI Platform"
  ELSE "Other"
END""", language="sql")

    st.markdown("#### AI Referral Domains (2026)")
    st.dataframe({
        "Platform": ["ChatGPT", "Perplexity", "Gemini", "AI Overviews", "Copilot", "Claude", "You.com", "Phind", "Meta AI", "Grok", "DeepSeek"],
        "Domain": ["chat.openai.com", "perplexity.ai", "gemini.google.com", "google.com*", "copilot.microsoft.com", "claude.ai", "you.com", "phind.com", "meta.ai", "grok.x.ai", "deepseek.com"],
        "Notes": ["Browsing mode", "Always sends referrer", "May show as google", "Hard to distinguish*", "Also bing.com/chat", "Web search refs", "AI search", "Dev-focused", "FB/IG AI", "X/Twitter AI", "Growing platform"],
    }, use_container_width=True, hide_index=True)

    st.warning("**Google AI Overviews** appear as regular Google organic traffic. Watch for branded search increases without campaign activity, and GA4 organic growing faster than GSC clicks. **Some AI platforms don't send referrers** — your actual AI traffic is likely higher than reported.")

# ── Footer ───────────────────────────────────────────────────────────────────
st.markdown("""<div class="footer-note">AI Visibility Audit — GEO Command Center | Free · No API keys required<br>
Built for AI search optimization across ChatGPT, Perplexity, Gemini & Google AI Overviews</div>""", unsafe_allow_html=True)
