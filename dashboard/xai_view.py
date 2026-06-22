"""
CloudRouteAI — Explainable AI (XAI) Dashboard View
==================================================
Renders the XAI explanation metrics, candidate path comparisons,
rejection analyses, traffic split breakdowns, and event risk alerts.
"""

import streamlit as st
import pandas as pd
from xai_module import get_offline_xai_metrics, get_live_xai_metrics


# ─────────────────────────────────────────────────────
def _progress_bar(label, value, color_gradient, explanation):
    """Premium glowing horizontal progress bar with text."""
    gradient_css = f"linear-gradient(90deg, {color_gradient[0]} 0%, {color_gradient[1]} 100%)"
    st.markdown(f"""
    <div style="background: rgba(13, 27, 46, 0.5); padding: 1.25rem; border-radius: 0.8rem;
                border: 1px solid rgba(0, 212, 255, 0.08); margin-bottom: 1rem;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);">
        <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 0.5rem;">
            <span style="font-size: 0.9rem; color: var(--text-primary); font-weight: 600;
                         letter-spacing: 0.05em; text-transform: uppercase; font-family: var(--font-display);">{label}</span>
            <span style="font-size: 1.8rem; font-weight: 700; background: {gradient_css};
                         -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-family: var(--font-display);">{value:.1f}%</span>
        </div>
        <div style="background: rgba(5, 13, 26, 0.6); height: 8px; border-radius: 999px;
                     overflow: hidden; margin-bottom: 0.75rem;">
            <div style="background: {gradient_css}; width: {value}%; height: 100%;
                        border-radius: 999px; box-shadow: 0 0 8px {color_gradient[1]};"></div>
        </div>
        <div style="font-size: 0.85rem; color: var(--text-muted); line-height: 1.4;">
            {explanation}
        </div>
    </div>
    """, unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────
# Main XAI Dashboard
# ──────────────────────────────────────────────────────────────────
def draw_xai_tab(sim):
    """Top-level entry point called from app.py under the XAI tab."""

    current_time = sim.time_step * 2.0
    import theme_engine as te

    te.section_header("Explainable AI (XAI) Center", "Observational layer — explains routing decisions in plain English. Does not influence the routing engine.", icon="")

    st.markdown(f"""
    <div style="text-align: right; margin-top: -1rem; margin-bottom: 1.5rem;">
        <span style="color: var(--text-muted); font-size: 0.75rem; text-transform: uppercase; font-family: var(--font-display); font-weight: 600;">Simulation Time</span>
        <span style="color: var(--accent-1); font-size: 1.15rem; font-family: var(--font-display); font-weight: 700; margin-left: 0.5rem; background: rgba(0, 212, 255, 0.1); border: 1px solid rgba(0, 212, 255, 0.3); padding: 0.25rem 0.75rem; border-radius: 4px;">t = {current_time:.1f}s</span>
    </div>
    """, unsafe_allow_html=True)

    # ── Flow selector ──
    st.markdown("### Active Live Traffic Flow Selector")
    flow_id = st.selectbox(
        "Select Traffic Flow to Explain",
        ["flow_1", "flow_2"],
        format_func=lambda x: f"Flow {x[-1]}  ({sim.flows.get(x, {}).get('src')} → {sim.flows.get(x, {}).get('dst')})",
        key="xai_flow_selector",
    )

    xai_data = get_live_xai_metrics(current_time, flow_id, sim)
    if not xai_data:
        st.warning("Awaiting Telemetry — Start the Live Simulator and inject traffic first.")
        return

    # ── Historical time selector ──
    logs = sim.di_module.get_latest_logs(limit=100)
    flow_logs = [l for l in logs if l["flow_id"] == flow_id]
    if flow_logs:
        ts_options = sorted(set(l["timestamp"] for l in flow_logs), reverse=True)
        if len(ts_options) > 1:
            st.markdown("#### Decision Timeline")
            st.caption("Review past routing decisions for this flow.")
            sel_ts = st.select_slider(
                "View decision at time:",
                options=ts_options,
                value=ts_options[0],
                format_func=lambda t: f"t = {t:.0f}s",
                key="xai_time_slider",
            )
            if sel_ts != current_time:
                st.info(f"Showing cached metrics from **t = {sel_ts:.0f}s**. Live telemetry refreshes each step.")

    # ───────────────────────────────────────────────────
    # ROW 1: Active Route & Decision Summary
    # ───────────────────────────────────────────────────
    col1, col2 = st.columns([1, 1.2])

    with col1:
        st.markdown(f"""
        <div style="background: rgba(13, 27, 46, 0.5); padding: 1.5rem; border-radius: 1rem;
                    border: 1px solid rgba(0, 212, 255, 0.08); height: 100%;
                    box-shadow: 0 4px 30px rgba(0, 0, 0, 0.3);">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem;">
                <span style="font-size: 1.05rem; font-weight: 600; color: var(--text-primary); font-family: var(--font-display);">Selected Active Route</span>
            </div>
            <div style="background: rgba(5, 13, 26, 0.6); padding: 1rem; border-radius: 0.6rem;
                        border: 1px solid rgba(0, 212, 255, 0.3); font-family: var(--font-mono);
                        font-size: 1.15rem; font-weight: 700; color: var(--accent-1);
                        text-align: center; letter-spacing: 0.05em; margin-bottom: 1rem;
                        box-shadow: 0 0 15px rgba(0, 212, 255, 0.15);">
                {xai_data['selected_display_path']}
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem;">
                <div style="background: rgba(5, 13, 26, 0.4); padding: 0.75rem; border-radius: 0.5rem;
                            text-align: center; border: 1px solid rgba(0, 212, 255, 0.05);">
                    <div style="color: var(--text-muted); font-size: 0.75rem; text-transform: uppercase; font-family: var(--font-display);">Confidence</div>
                    <div style="color: var(--accent-2); font-size: 1.25rem; font-weight: 700; font-family: var(--font-display);">{xai_data['confidence']:.0f}%</div>
                </div>
                <div style="background: rgba(5, 13, 26, 0.4); padding: 0.75rem; border-radius: 0.5rem;
                            text-align: center; border: 1px solid rgba(0, 212, 255, 0.05);">
                    <div style="color: var(--text-muted); font-size: 0.75rem; text-transform: uppercase; font-family: var(--font-display);">Sustainability</div>
                    <div style="color: var(--accent-3); font-size: 1.25rem; font-weight: 700; font-family: var(--font-display);">{xai_data['sustainability']:.0f}%</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div style="background: rgba(13, 27, 46, 0.5); padding: 1.5rem; border-radius: 1rem;
                    border: 1px solid rgba(0, 212, 255, 0.08); border-left: 5px solid var(--accent-3);
                    height: 100%; box-shadow: 0 4px 30px rgba(0, 0, 0, 0.3);">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.75rem;">
                <span style="font-size: 1.05rem; font-weight: 600; color: var(--accent-3); font-family: var(--font-display);">Selection Summary Rationale</span>
            </div>
            <p style="font-size: 0.95rem; color: var(--text-primary); line-height: 1.6; margin: 0;">
                {xai_data['selection_reason']}
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ───────────────────────────────────────────────────
    # ROW 2: Confidence & Sustainability Meters
    # ───────────────────────────────────────────────────
    m_col1, m_col2 = st.columns(2)
    with m_col1:
        _progress_bar("Decision Confidence Score", xai_data["confidence"],
                       ["#00d4ff", "#7c3aed"], xai_data["confidence_expl"])
    with m_col2:
        _progress_bar("Route Sustainability Index", xai_data["sustainability"],
                       ["#00ff88", "#00d4ff"], xai_data["sustainability_expl"])

    # ───────────────────────────────────────────────────
    # ROW 3: Traffic Split Explanation (NEW!)
    # ───────────────────────────────────────────────────
    if xai_data.get("traffic_split_explanation"):
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### Traffic Split Breakdown")
        st.markdown(
            "<p style='color:var(--text-muted); font-size:0.8rem; margin-top:-0.5rem;'>"
            "Detailed view of how traffic is distributed across data centres and paths.</p>",
            unsafe_allow_html=True,
        )
        st.markdown(f"""
        <div style="background: rgba(13, 27, 46, 0.5); padding: 1.5rem; border-radius: 1rem;
                    border: 1px solid rgba(0, 212, 255, 0.08); border-left: 5px solid var(--warning);
                    box-shadow: 0 4px 30px rgba(0, 0, 0, 0.3);">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.75rem;">
                <span style="font-size: 1.05rem; font-weight: 600; color: var(--warning); font-family: var(--font-display);">Multi-Path Distribution</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(xai_data["traffic_split_explanation"])

    # ───────────────────────────────────────────────────
    # ROW 4: Metric Contributions & Rejection Analysis
    # ───────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    c_col1, c_col2 = st.columns([1.1, 0.9])

    with c_col1:
        st.markdown("### Metric Contributions to Final Decision")
        st.markdown(
            "<p style='color:var(--text-muted); font-size:0.8rem; margin-top:-0.5rem;'>"
            "Decomposition of the routing cost parameters driving this selection.</p>",
            unsafe_allow_html=True,
        )

        for metric, pct in xai_data["contributions"].items():
            bar_color = "var(--accent-1)"
            if metric == "Congestion":
                bar_color = "var(--warning)"
            elif metric == "Future Risk":
                bar_color = "var(--danger)"
            elif metric == "Routing Cost":
                bar_color = "var(--accent-2)"

            st.markdown(f"""
            <div style="margin-bottom: 0.8rem;">
                <div style="display:flex; justify-content:space-between; font-size:0.85rem;
                            color:var(--text-primary); margin-bottom:0.25rem; font-family: var(--font-display);">
                    <span style="font-weight:600;">{metric}</span>
                    <span>{pct:.1f}%</span>
                </div>
                <div style="background: rgba(5, 13, 26, 0.6); height: 6px; border-radius: 999px; overflow: hidden;">
                    <div style="background: {bar_color}; width: {pct}%; height: 100%; border-radius: 999px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with c_col2:
        st.markdown(f"""
        <div style="background: rgba(13, 27, 46, 0.5); padding: 1.5rem; border-radius: 1rem;
                    border: 1px solid rgba(0, 212, 255, 0.08); border-left: 5px solid var(--danger);
                    height: 100%; box-shadow: 0 4px 30px rgba(0, 0, 0, 0.3);">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.75rem;">
                <span style="font-size: 1.05rem; font-weight: 600; color: var(--danger); font-family: var(--font-display);">Rejected Path Rationale</span>
            </div>
            <p style="font-size: 0.95rem; color: var(--text-primary); line-height: 1.6; margin: 0;">
                {xai_data['rejected_reason']}
            </p>
        </div>
        """, unsafe_allow_html=True)

    # ───────────────────────────────────────────────────
    # ROW 5: Candidate Route Comparison Table
    # ───────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### Candidate Route Comparison")
    st.markdown(
        "<p style='color:var(--text-muted); font-size:0.8rem; margin-top:-0.5rem;'>"
        "Evaluations for all physical path candidates considered by the routing core.</p>",
        unsafe_allow_html=True,
    )

    table_rows = []
    for c in xai_data["candidates"]:
        is_sel = c["path"] == xai_data["selected_path"]
        bg_style = ("background: rgba(0, 212, 255, 0.05); border: 1px solid rgba(0, 212, 255, 0.15);"
                     if is_sel else "background: rgba(5, 13, 26, 0.2);")
        status_color = "var(--accent-3)" if is_sel else "var(--text-muted)"
        status_weight = "bold" if is_sel else "normal"
        sel_label = "Selected" if is_sel else "Bypassed"

        table_rows.append(f"""<tr style="{bg_style} border-bottom: 1px solid rgba(0,212,255,0.05);">
<td style="padding: 0.75rem 1rem; color: {status_color}; font-weight: {status_weight}; font-family: var(--font-display);">{sel_label}</td>
<td style="padding: 0.75rem 1rem; font-weight: 600; color: var(--text-primary); font-family: var(--font-display);">{c['name']}</td>
<td style="padding: 0.75rem 1rem; font-family: var(--font-mono); font-size: 0.85rem; color: var(--text-muted);">{c['display_path']}</td>
<td style="padding: 0.75rem 1rem; text-align: center; color: var(--text-primary);">{c['latency']} ms</td>
<td style="padding: 0.75rem 1rem; text-align: center; color: var(--text-primary);">{c['congestion']}%</td>
<td style="padding: 0.75rem 1rem; text-align: center; color: var(--text-primary);">{c['packet_loss']}%</td>
<td style="padding: 0.75rem 1rem; text-align: center; color: var(--warning);">{c['frs']:.2f}</td>
<td style="padding: 0.75rem 1rem; text-align: center; color: var(--danger); font-weight: 600;">+{c['penalty']:.0f}</td>
<td style="padding: 0.75rem 1rem; text-align: center; font-weight: bold; color: var(--accent-1); font-family: var(--font-display);">{c['final_score']:.1f}</td>
</tr>""")

    _header_style = 'padding: 1rem; color: var(--text-muted); font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; font-family: var(--font-display);'
    html_table = f"""<div style="overflow-x: auto; border-radius: 0.75rem; border: 1px solid rgba(0,212,255,0.08);
box-shadow: 0 4px 20px rgba(0,0,0,0.25); background: rgba(13, 27, 46, 0.4);">
<table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 0.85rem;">
<thead>
<tr style="background: rgba(5, 13, 26, 0.85); border-bottom: 1px solid rgba(0, 212, 255, 0.15);">
<th style="{_header_style}">Selection</th>
<th style="{_header_style}">Route Name</th>
<th style="{_header_style}">Topology Path</th>
<th style="{_header_style} text-align: center;">Latency</th>
<th style="{_header_style} text-align: center;">Congestion</th>
<th style="{_header_style} text-align: center;">Loss</th>
<th style="{_header_style} text-align: center;">Future Risk</th>
<th style="{_header_style} text-align: center;">Penalty</th>
<th style="{_header_style} text-align: center;">Final Score</th>
</tr>
</thead>
<tbody>
{"".join(table_rows)}
</tbody>
</table>
</div>"""
    st.markdown(html_table, unsafe_allow_html=True)

    # ───────────────────────────────────────────────────
    # ROW 6: Future Event Impact Analysis
    # ───────────────────────────────────────────────────
    st.markdown("<br>### Context-Aware Event Impact", unsafe_allow_html=True)
    event = xai_data["event"]

    if event:
        severity_label = "Low"
        severity_color = "var(--accent-1)"
        if event["severity"] >= 0.8:
            severity_label = "Critical"
            severity_color = "var(--danger)"
        elif event["severity"] >= 0.5:
            severity_label = "Moderate"
            severity_color = "var(--warning)"

        status_label = "ACTIVE" if xai_data["event_active"] else "UPCOMING"
        status_color = "var(--danger)" if status_label == "ACTIVE" else "var(--warning)"

        st.markdown(f"""
        <div style="background: rgba(13, 27, 46, 0.5); padding: 1.5rem; border-radius: 1rem;
                    border: 1px solid rgba(0, 212, 255, 0.08); border-left: 5px solid {status_color};
                    box-shadow: 0 4px 30px rgba(0, 0, 0, 0.3);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <div style="display: flex; align-items: center; gap: 0.5rem;">
                    <span style="font-weight: 700; color: var(--text-primary); font-size: 1.1rem; font-family: var(--font-display);">{event['type']} event detected</span>
                </div>
                <span style="background: rgba(239, 68, 68, 0.15); color: {status_color}; font-weight: bold;
                             font-size: 0.75rem; padding: 0.25rem 0.75rem; border-radius: 999px;
                             border: 1px solid {status_color}; letter-spacing: 0.05em; font-family: var(--font-display);">{status_label}</span>
            </div>

            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                <div style="background: rgba(5, 13, 26, 0.4); padding: 0.75rem; border-radius: 0.5rem;
                            border: 1px solid rgba(0, 212, 255, 0.05);">
                    <div style="color: var(--text-muted); font-size: 0.75rem; text-transform: uppercase; font-family: var(--font-display);">Severity</div>
                    <div style="color: {severity_color}; font-size: 1.1rem; font-weight: 700; font-family: var(--font-display);">{event['severity']:.2f} ({severity_label})</div>
                </div>
                <div style="background: rgba(5, 13, 26, 0.4); padding: 0.75rem; border-radius: 0.5rem;
                            border: 1px solid rgba(0, 212, 255, 0.05);">
                    <div style="color: var(--text-muted); font-size: 0.75rem; text-transform: uppercase; font-family: var(--font-display);">Time Info</div>
                    <div style="color: var(--text-primary); font-size: 1.1rem; font-weight: 700; font-family: var(--font-display);">
                        {'Active now' if xai_data['event_active'] else f'Starts in {xai_data["time_until_event"]:.1f}s'}
                    </div>
                </div>
                <div style="background: rgba(5, 13, 26, 0.4); padding: 0.75rem; border-radius: 0.5rem;
                            border: 1px solid rgba(0, 212, 255, 0.05);">
                    <div style="color: var(--text-muted); font-size: 0.75rem; text-transform: uppercase; font-family: var(--font-display);">Event Duration</div>
                    <div style="color: var(--text-primary); font-size: 1.1rem; font-weight: 700; font-family: var(--font-display);">{event['duration']:.1f} seconds</div>
                </div>
            </div>

            <p style="font-size: 0.9rem; color: var(--text-primary); line-height: 1.5; margin: 0 0 0.5rem 0;">
                <b>Description:</b> {event['description']}
            </p>
            <p style="font-size: 0.9rem; color: var(--text-muted); line-height: 1.5; margin: 0;">
                <b>XAI Risk Analysis:</b> The upcoming incident drives the Future Risk Score (FRS) of primary links to
                <b>{xai_data['frs']:.2f}</b>, injecting a cost penalty of <b>+{xai_data['penalty']:.0f}</b>.
                This forces the decision logic to switch routing priority in favor of alternate routes before queue buffer overflow occurs.
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background: rgba(0, 255, 136, 0.05); padding: 1.25rem; border-radius: 1rem;
                    border: 1px solid rgba(0, 255, 136, 0.2); display: flex; align-items: center;
                    gap: 0.75rem; box-shadow: 0 4px 20px rgba(0,0,0,0.15);">
            <div>
                <div style="font-weight: 700; color: var(--accent-3); font-size: 0.95rem; font-family: var(--font-display);">Stable Network State</div>
                <div style="color: var(--text-muted); font-size: 0.85rem; margin-top: 0.1rem;">
                    No upcoming future risks or scheduled events detected in the observation window.
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ───────────────────────────────────────────────────
    # ROW 7: XAI Chatbot — Statistical Q&A
    # ───────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### Network Intelligence Assistant")
    st.markdown(
        "<p style='color:var(--text-muted); font-size:0.8rem; margin-top:-0.5rem;'>"
        "Ask questions about current network statistics, routing decisions, and simulation state.</p>",
        unsafe_allow_html=True,
    )

    # Session state for chat history
    if "xai_chat_history" not in st.session_state:
        st.session_state.xai_chat_history = []

    # Chat container using native Streamlit chat API (no raw HTML)
    chat_box = st.container(height=350, border=False)
    with chat_box:
        if not st.session_state.xai_chat_history:
            st.caption("Ask about latency, packet loss, congestion, routing decisions, traffic splits, events, or model predictions. Examples: *What is the current latency?* · *Show routing status* · *Any active events?*")
        for msg in st.session_state.xai_chat_history:
            with st.chat_message("user" if msg["role"] == "user" else "assistant"):
                st.write(msg["content"])

    # Input row
    user_query = st.chat_input("e.g. What is the current packet loss?", key="xai_chat_input")

    if user_query and user_query.strip():
        st.session_state.xai_chat_history.append({"role": "user", "content": user_query.strip()})
        reply = _generate_chatbot_reply(user_query.strip(), sim, flow_id, xai_data)
        st.session_state.xai_chat_history.append({"role": "assistant", "content": reply})
        st.rerun()


# ──────────────────────────────────────────────────────────────────
# Chatbot Reply Engine — data-driven from live simulation state
# ──────────────────────────────────────────────────────────────────
def _generate_chatbot_reply(query, sim, flow_id, xai_data):
    """Parse the user's query and return a data-driven answer from the simulator."""
    q = query.lower().strip()

    # Aggregate metrics
    avg_loss, avg_util, total_thr, peak_cong = sim.get_aggregate_metrics()
    current_time = sim.time_step * 2.0
    flow = sim.flows.get(flow_id, {})
    paths_info = flow.get("paths", [])

    # ── Latency queries ──
    if any(kw in q for kw in ["latency", "delay", "response time", "rtt"]):
        if paths_info:
            telem = sim.get_path_telemetry(paths_info[0]["path"])
            path_lat = telem["latency"]
            all_lats = [ls["latency"] for ls in sim.link_states.values()]
            avg_lat = sum(all_lats) / len(all_lats) if all_lats else 0.0
            min_lat = min(all_lats) if all_lats else 0.0
            max_lat = max(all_lats) if all_lats else 0.0
            status_text = "Latency is within healthy bounds." if path_lat < 50 else "Elevated latency detected on this path."
            return (
                f"Latency Report (t = {current_time:.0f}s):\n\n"
                f"For the active path ({flow_id}), the end-to-end latency is {path_lat:.2f} ms.\n"
                f"Across the entire network, the average latency is {avg_lat:.2f} ms, ranging from {min_lat:.2f} ms to {max_lat:.2f} ms.\n"
                f"The selected route has {len(paths_info[0]['path'])-1} hops. {status_text}"
            )
        return f"There are no active paths for {flow_id}. Please start the simulator and inject traffic first."

    # ── Packet loss queries ──
    if any(kw in q for kw in ["packet loss", "loss", "drop", "dropped"]):
        if xai_data:
            sel = xai_data.get("candidates", [{}])[0]
            status = "Loss is negligible, and no queue overflow is detected." if avg_loss < 1.0 else "Packet loss is elevated. Please check for congested links or active events."
            return (
                f"Packet Loss Report (t = {current_time:.0f}s):\n\n"
                f"The network-wide average packet loss is {avg_loss:.4f}%.\n"
                f"The cumulative loss for the selected path ({flow_id}) is {sel.get('packet_loss', 0):.2f}%.\n"
                f"{status}"
            )
        return f"The average network packet loss is currently {avg_loss:.4f}%."

    # ── Congestion queries ──
    if any(kw in q for kw in ["congestion", "queue", "buffer", "utilization", "utilisation", "load"]):
        congested_links = [(k, v) for k, v in sim.link_states.items() if v["queue"] > 0.5]
        congested_links.sort(key=lambda x: x[1]["queue"], reverse=True)
        reply = (
            f"Congestion Report (t = {current_time:.0f}s):\n\n"
            f"Peak network congestion is at {peak_cong:.1f}%.\n"
            f"The overall network load (average utilization) is {avg_util:.1f}% with a total throughput of {total_thr:.2f} Mbps.\n"
        )
        if congested_links:
            reply += "\nThe most congested links (queue > 50%) are:\n"
            for (u, v), state in congested_links[:5]:
                reply += f"- Link {u} to {v}: {state['queue']*100:.1f}% queue utilization, {state['throughput']:.1f} Mbps throughput.\n"
        else:
            reply += "\nThere are currently no links above 50% queue utilization."
        return reply

    # ── Routing / path queries ──
    if any(kw in q for kw in ["routing", "route", "path", "decision", "split", "tier"]):
        status = flow.get("status", "Idle")
        reply = (
            f"Routing Status (t = {current_time:.0f}s):\n\n"
            f"Flow {flow_id} ({flow.get('src')} to {flow.get('dst')}) is currently {status}.\n"
            f"It is pushing {flow.get('volume', 0)} Mbps of traffic across {len(paths_info)} active paths.\n"
        )
        for idx, pi in enumerate(paths_info):
            telem = sim.get_path_telemetry(pi["path"])
            path_str = ' -> '.join(str(n) for n in pi['path'])
            reply += (
                f"\nPath {idx+1} ({pi.get('type', 'primary')}): {path_str}\n"
                f"This path carries {pi['weight']*100:.0f}% of the traffic with a latency of {telem['latency']:.2f} ms and an ML Cost of {telem['ml_cost']:.1f}.\n"
            )
        return reply

    # ── Event queries ──
    if any(kw in q for kw in ["event", "risk", "failure", "incident", "frs", "future risk"]):
        upcoming = sim.event_repo.get_upcoming_events(current_time)
        active = sim.event_repo.get_active_events(current_time)
        if not upcoming and not active:
            return (
                f"Event Status (t = {current_time:.0f}s):\n\n"
                f"There are no active or upcoming events detected. The network is in a stable state.\n"
                f"The Future Risk Score (FRS) for the selected path is {xai_data.get('frs', 0):.2f}."
            )
        reply = f"Event Status (t = {current_time:.0f}s):\n\n"
        if active:
            reply += f"There are {len(active)} active events:\n"
            for e in active:
                reply += f"- {e['type'].replace('_',' ').title()} (Severity: {e['severity']:.2f}, Duration: {e['duration']}s)\n"
        if upcoming:
            upcoming_only = [e for e in upcoming if e not in active]
            if upcoming_only:
                reply += f"\nThere are {len(upcoming_only)} upcoming events:\n"
                for e in upcoming_only:
                    t_until = max(0, e['start_time'] - current_time)
                    reply += f"- {e['type'].replace('_',' ').title()} starts in {t_until:.0f}s (Severity: {e['severity']:.2f})\n"
        reply += f"\nCurrently, the FRS on the selected path is {xai_data.get('frs', 0):.2f}, adding a penalty of +{xai_data.get('penalty', 0):.0f}."
        return reply

    # ── Model / ML queries ──
    if any(kw in q for kw in ["model", "ml", "prediction", "random forest", "machine learning", "cost prediction"]):
        model_loaded = sim.model is not None
        costs = [v["cost"] for v in sim.link_states.values()]
        avg_cost = sum(costs) / len(costs) if costs else 0
        min_cost = min(costs) if costs else 0
        max_cost = max(costs) if costs else 0
        loaded_str = "Yes (RandomForestRegressor)" if model_loaded else "No, using fallback formula."
        return (
            f"ML Model Status (t = {current_time:.0f}s):\n\n"
            f"Is the ML model loaded? {loaded_str}\n"
            f"Across all {len(costs)} links, the average predicted cost is {avg_cost:.2f} (ranging from {min_cost:.2f} to {max_cost:.2f}).\n"
            f"{'The model continuously predicts routing costs each simulation step using queue utilization, delay, and packet loss features.' if model_loaded else 'The fallback formula calculates cost = 10 + (queue x 1000) + (latency x 5) + (loss x 5000).'}"
        )

    # ── Confidence / sustainability queries ──
    if any(kw in q for kw in ["confidence", "sustainability", "score", "health"]):
        return (
            f"Decision Metrics (t = {current_time:.0f}s):\n\n"
            f"The routing decision confidence is {xai_data.get('confidence', 0):.1f}%. {xai_data.get('confidence_expl', '')}\n"
            f"The route sustainability index is {xai_data.get('sustainability', 0):.1f}%. {xai_data.get('sustainability_expl', '')}"
        )

    # ── Throughput queries ──
    if any(kw in q for kw in ["throughput", "bandwidth", "mbps", "capacity"]):
        top_links = sorted(sim.link_states.items(), key=lambda x: x[1]["throughput"], reverse=True)[:5]
        reply = (
            f"Throughput Report (t = {current_time:.0f}s):\n\n"
            f"The total network throughput is {total_thr:.2f} Mbps with an average link utilization of {avg_util:.1f}%.\n"
            f"The top 5 busiest links are:\n"
        )
        for (u, v), state in top_links:
            util = (state["throughput"] / state["capacity"] * 100) if state["capacity"] > 0 else 0
            reply += f"- Link {u} to {v}: {state['throughput']:.1f} / {state['capacity']:.0f} Mbps ({util:.1f}% utilization)\n"
        return reply

    # ── Summary / overview queries ──
    if any(kw in q for kw in ["summary", "overview", "status", "report", "how is", "what's happening"]):
        return (
            f"Network Summary (t = {current_time:.0f}s):\n\n"
            f"Average Packet Loss: {avg_loss:.4f}%\n"
            f"Network Load: {avg_util:.1f}%\n"
            f"Total Throughput: {total_thr:.2f} Mbps\n"
            f"Peak Congestion: {peak_cong:.1f}%\n"
            f"Decision Confidence: {xai_data.get('confidence', 0):.1f}%\n"
            f"Sustainability: {xai_data.get('sustainability', 0):.1f}%\n"
            f"Active flows: {sum(1 for f in sim.flows.values() if f.get('volume', 0) > 0)}\n"
            f"Simulation time: t = {current_time:.0f}s ({sim.time_step} steps)"
        )

    # ── Fallback ──
    return (
        f"I can answer questions about: latency, packet loss, congestion, "
        f"routing, events, model predictions, confidence, "
        f"throughput, and network summary.\n\n"
        f"Try asking: 'What is the current latency?' or 'Show routing status' or 'Any active events?'"
    )
