import streamlit as st
from dash_utils import to_display, get_routing_description
import theme_engine as te

def draw_routing_decisions(routing_data, current_timestamp):
    """Display routing decisions as a modern activity feed."""
    st.markdown("### Routing Intelligence Feed")
    
    if not routing_data:
        st.info("No intelligence logs available for this session.")
        return

    # Handle both static dict and live list
    if isinstance(routing_data, dict):
        decisions = routing_data.get("decisions", [])
    elif isinstance(routing_data, list):
        decisions = routing_data
    else:
        st.info("Awaiting initial telemetry analysis...")
        return
        
    # Filter by timestamp if we are in static mode (live decisions already contain history up to current step)
    if isinstance(routing_data, dict):
        visible_decisions = [d for d in decisions if d["timestamp"] <= current_timestamp]
    else:
        visible_decisions = decisions

    if not visible_decisions:
        st.info("Awaiting initial telemetry analysis...")
        return
        
    # Container for feed items
    for dec in reversed(visible_decisions):
        # Check if this is a live decision log
        if "routing_metrics" in dec:
            ts = dec["timestamp"]
            flow_id = dec["flow_id"].upper()
            routing_tier = dec["routing_metrics"]["routing_tier"]
            confidence = dec["confidence_metrics"]["decision_confidence"] * 100
            sustainability = dec["confidence_metrics"]["route_sustainability_score"] * 100
            
            # Formulate description and styling based on tier
            if "Tier 3" in routing_tier:
                status_color = te.COLORS["danger"]
                badge_text = "CROSS-DC SPLIT"
                desc = f"Flow <b>{flow_id}</b> has initiated a global Cross-Datacenter spillover. Traffic is split to external datacenters to avoid severe link congestion or scheduled event disruption. Decision Confidence: <b>{confidence:.1f}%</b>."
            elif "Tier 2" in routing_tier:
                status_color = te.COLORS["warning"]
                badge_text = "SIBLING LOAD BALANCE"
                desc = f"Flow <b>{flow_id}</b> has split traffic due to moderate link congestion. Distributing load across primary and sibling leaf nodes. Route sustainability is at <b>{sustainability:.1f}%</b>."
            else:
                status_color = te.COLORS["success"]
                badge_text = "OPTIMAL PATH"
                desc = f"Flow <b>{flow_id}</b> is routing optimally via primary path with <b>{confidence:.1f}%</b> decision confidence."

            # Build detailed path representation
            active_paths = dec["routing_metrics"].get("active_paths", [])
            path_lines = []
            for p in active_paths:
                p_str = " → ".join(map(str, p["path"]))
                path_lines.append(
                    f"<div style='margin-bottom: 0.2rem;'>"
                    f"<span style='color: var(--accent-1); font-weight: 600;'>{p['type'].upper()} ({p['percent']}%):</span> "
                    f"<span style='font-family: var(--font-mono); font-size: 0.8rem;'>{p_str}</span> "
                    f"<span style='color: var(--text-muted); font-size: 0.75rem; margin-left: 0.5rem;'>[Latency: {p['latency']:.1f}ms | Cost: {p['ml_cost']:.1f}]</span>"
                    f"</div>"
                )
            path_str = "\n".join(path_lines)
            
        else:
            # Static decision log format
            ts = dec["timestamp"]
            action = dec["action"]
            path_str = " → ".join(map(str, to_display(dec["current_path"])))
            
            status_color = te.COLORS["accent_1"] # Stable / Blue
            badge_text = "STABLE"
            
            if action in ["REROUTED", "IMMEDIATE_FAILOVER"]:
                status_color = te.COLORS["danger"]
                badge_text = "REROUTE"
            elif action == "LINK_FAILED_AT_START":
                status_color = te.COLORS["danger"]
                badge_text = "FAILURE"
            elif action == "THRESHOLD_BREACHED_NO_BETTER_PATH":
                status_color = te.COLORS["warning"]
                badge_text = "CONGESTION"

            desc = get_routing_description(dec)
            path_str = f"<div style='font-family: var(--font-mono); font-size: 0.85rem; color: var(--accent-1);'>{path_str}</div>"

        st.markdown(f"""
        <div class="cn-glass-panel" style="margin-bottom: 1rem; border-left: 4px solid {status_color}; border-top: 1px solid rgba(0, 212, 255, 0.05); border-right: 1px solid rgba(0, 212, 255, 0.05); border-bottom: 1px solid rgba(0, 212, 255, 0.05); padding: 1rem; border-radius: 10px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                <span style="font-weight: 700; color: {status_color}; font-size: 0.9rem; font-family: var(--font-display);">{badge_text}</span>
                <span style="color: var(--text-muted); font-size: 0.8rem; font-family: var(--font-display);">t = {ts:.1f}s</span>
            </div>
            <div style="font-size: 0.9rem; color: var(--text-primary); margin-bottom: 0.75rem;">
                {desc}
            </div>
            <div style="padding-top: 0.75rem; border-top: 1px solid rgba(255,255,255,0.05);">
                {path_str}
            </div>
        </div>
        """, unsafe_allow_html=True)



