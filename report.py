"""
report.py — Render audit results in Streamlit
===============================================
Displays the score card, dimension breakdowns, check details,
and prioritized action items.
"""

import streamlit as st


# ── Color helpers ────────────────────────────────────────────────────────────

def score_color(score, max_score):
    pct = score / max_score * 100 if max_score > 0 else 0
    if pct >= 80:
        return "#16a34a"
    elif pct >= 60:
        return "#22c55e"
    elif pct >= 40:
        return "#eab308"
    elif pct >= 25:
        return "#f97316"
    else:
        return "#ef4444"


def status_icon(status):
    icons = {
        "pass": "✅",
        "fail": "❌",
        "warn": "⚠️",
        "info": "ℹ️",
    }
    return icons.get(status, "•")


def priority_class(priority):
    if priority == "critical":
        return "action-critical"
    elif priority == "low":
        return "action-good"
    return "action-item"


def priority_label(priority):
    labels = {
        "critical": "🔴 Critical",
        "medium": "🟡 Medium",
        "low": "🟢 Low Priority",
    }
    return labels.get(priority, priority)


# ── Main render ──────────────────────────────────────────────────────────────

def render_report(results, audit_url):
    """Render the full audit report in Streamlit."""

    # ── Score Card ───────────────────────────────────────────────────────
    st.markdown("---")

    col_score, col_summary = st.columns([1, 2])

    with col_score:
        color = results["rating_color"]
        bg_color = f"{color}11"
        st.markdown(f"""
<div class="score-card" style="background: {bg_color}; border-color: {color}33;">
    <p class="score-number" style="color: {color};">{results['total_score']}</p>
    <p class="score-label" style="color: {color};">{results['rating']}</p>
    <p class="score-subtitle">out of {results['total_max']} points</p>
</div>
""", unsafe_allow_html=True)

    with col_summary:
        st.markdown(f"### {results['summary']}")
        st.markdown(f"**URL audited:** `{audit_url}`")

        # Quick dimension overview
        dim_display = [
            ("🤖 Crawlability", "crawlability"),
            ("📐 Schema", "structured_data"),
            ("📝 Citability", "content_citability"),
            ("🔍 Semantic", "semantic_clarity"),
            ("🏛️ Authority", "authority_trust"),
            ("📄 Access", "content_accessibility"),
        ]

        cols = st.columns(6)
        for i, (label, key) in enumerate(dim_display):
            dim = results["dimensions"][key]
            pct = dim["score"] / dim["max"] * 100
            c = score_color(dim["score"], dim["max"])
            with cols[i]:
                st.markdown(f"""
<div style="text-align:center;">
    <div style="font-size:1.4rem; font-weight:700; color:{c}; font-family:'JetBrains Mono',monospace;">{dim['score']}/{dim['max']}</div>
    <div style="font-size:0.7rem; color:#64748b; margin-top:2px;">{label}</div>
</div>
""", unsafe_allow_html=True)

    # ── Top Priority Actions ─────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 🎯 Top Priority Actions")

    top_actions = results.get("top_actions", [])
    if top_actions:
        for action in top_actions[:7]:
            cls = priority_class(action["priority"])
            label = priority_label(action["priority"])
            st.markdown(f"""
<div class="{cls}">
    <strong>{label}</strong> — <em>{action['dimension']}</em><br>
    {action['action']}
</div>
""", unsafe_allow_html=True)
    else:
        st.markdown("""
<div class="action-good">
    🎉 No critical issues found. Your site has strong AI visibility foundations.
</div>
""", unsafe_allow_html=True)

    # ── Dimension-by-Dimension Breakdown ─────────────────────────────────
    st.markdown("---")
    st.markdown("### 📊 Dimension-by-Dimension Breakdown")

    dimensions_meta = [
        ("🤖 AI Crawlability", "crawlability", "Can AI bots access your site?"),
        ("📐 Structured Data & Schema", "structured_data", "Is your content machine-readable?"),
        ("📝 Content Citability", "content_citability", "Will AI cite your content?"),
        ("🔍 Semantic Clarity", "semantic_clarity", "Can AI understand your content's context?"),
        ("🏛️ Authority & Trust Signals", "authority_trust", "Does AI trust your site?"),
        ("📄 Content Accessibility", "content_accessibility", "Can AI read your content?"),
    ]

    for dim_label, dim_key, dim_subtitle in dimensions_meta:
        dim = results["dimensions"][dim_key]
        color = score_color(dim["score"], dim["max"])
        pct = dim["score"] / dim["max"] * 100

        with st.expander(f"{dim_label}  —  **{dim['score']}/{dim['max']}** points", expanded=False):
            # Progress bar
            st.markdown(f"""
<div class="dim-bar">
    <div class="dim-fill" style="width: {pct}%; background: {color};"></div>
</div>
""", unsafe_allow_html=True)

            # Interpretation
            st.markdown(f"**{dim['interpretation']}**")
            st.markdown(f"*{dim_subtitle}*")
            st.markdown("")

            # Individual checks
            for check in dim.get("checks", []):
                icon = status_icon(check["status"])
                st.markdown(f"{icon} **{check['label']}**")
                if check.get("detail"):
                    st.markdown(f"<span style='color:#64748b; font-size:0.85rem; margin-left:1.5rem;'>{check['detail']}</span>",
                                unsafe_allow_html=True)

            # Dimension-specific actions
            dim_actions = dim.get("actions", [])
            if dim_actions:
                st.markdown("")
                st.markdown("**Recommended actions:**")
                for priority, action in dim_actions:
                    label = priority_label(priority)
                    st.markdown(f"→ {label}: {action}")

    # ── Schema Types Found ───────────────────────────────────────────────
    schemas = results.get("schemas_found", [])
    if schemas:
        st.markdown("---")
        st.markdown("### 🏷️ Schema Types Detected")
        schema_text = ", ".join(f"`{s}`" for s in sorted(schemas))
        st.markdown(schema_text)

    # ── Full Action List ─────────────────────────────────────────────────
    all_actions = results.get("all_actions", [])
    if len(all_actions) > 7:
        st.markdown("---")
        with st.expander(f"📋 All {len(all_actions)} Recommended Actions"):
            for i, action in enumerate(all_actions, 1):
                label = priority_label(action["priority"])
                st.markdown(f"{i}. {label} — **{action['dimension']}**: {action['action']}")

    # ── Footer ───────────────────────────────────────────────────────────
    st.markdown("""
<div class="footer-note">
    AI Visibility Audit — Scores based on publicly accessible on-page signals.<br>
    Checks AI crawlability, structured data, content citability, semantic clarity, authority signals, and content accessibility.<br>
    For best results, audit individual pages (not just the homepage).
</div>
""", unsafe_allow_html=True)
