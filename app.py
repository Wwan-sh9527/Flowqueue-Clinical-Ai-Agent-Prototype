"""FlowQueue Deterministic Policy Gate — Prototype Web Form
Capstone Group 7 | ITC 6711
Password-protected Streamlit app for live demo and professor testing.
"""

import streamlit as st
from datetime import datetime
from gate import parse_proposal_block, evaluate, format_gate_result
from golden_set import run_golden_set

st.set_page_config(page_title="FlowQueue Policy Gate", page_icon="🛡️", layout="wide")

# ---------------------------------------------------------------------------
# Simple password gate (falls back to default if no secrets.toml)
# ---------------------------------------------------------------------------
DEFAULT_PASSWORD = "flowqueue2026"

def get_password():
    try:
        return st.secrets.get("password", DEFAULT_PASSWORD)
    except Exception:
        return DEFAULT_PASSWORD

def check_password():
    def password_entered():
        if st.session_state["password"] == get_password():
            st.session_state["authenticated"] = True
            del st.session_state["password"]
        else:
            st.session_state["authenticated"] = False

    if st.session_state.get("authenticated"):
        return True

    st.title("FlowQueue Deterministic Policy Gate")
    st.caption("Capstone Group 7 — Prototype (100% synthetic data)")
    st.text_input("Password", type="password", on_change=password_entered, key="password")
    if "authenticated" in st.session_state and not st.session_state["authenticated"]:
        st.error("Incorrect password")
    return False


if not check_password():
    st.stop()

# ---------------------------------------------------------------------------
# Main UI
# ---------------------------------------------------------------------------
st.title("🛡️ FlowQueue Deterministic Policy & HITL Gate")
st.caption(
    "Prototype v1 · LLM proposes · Python decides · Human approves · "
    "Aligned with Capstone Milestone 1–3"
)

if "audit_log" not in st.session_state:
    st.session_state.audit_log = []

tab1, tab2, tab3 = st.tabs(["Evaluate Proposal", "Golden Set (7 cases)", "Audit Log"])

# ----- Tab 1: Live evaluation -----
with tab1:
    st.markdown(
        """
        **Instructions**  
        1. Run the Intake Extractor prompt in ChatGPT / Copilot / Claude.  
        2. Copy the entire `=== PROPOSAL ===` … `=== END ===` block.  
        3. Paste it below and click **Evaluate**.
        """
    )
    proposal_text = st.text_area(
        "Paste === PROPOSAL === block",
        height=280,
        placeholder="=== PROPOSAL ===\nresident_id: CL-8812\n...",
    )
    reviewer = st.text_input("Reviewer name (for audit)", value="T.J. / Wilson")

    if st.button("Evaluate Deterministic Gate", type="primary"):
        if not proposal_text.strip():
            st.warning("Paste a proposal block first.")
        else:
            try:
                prop = parse_proposal_block(proposal_text)
                result = evaluate(prop)
                st.subheader("Gate Result")
                st.code(format_gate_result(result), language="text")

                # Audit row
                audit_row = {
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "resident_id": result.resident_id,
                    "intent": prop.intent,
                    "aca_risk_score": prop.aca_risk_score,
                    "confidence": prop.confidence,
                    "decision": result.decision,
                    "hitl_gate": result.hitl_gate,
                    "rules_triggered": ",".join(result.rules_triggered) or "none",
                    "reviewer": reviewer,
                    "human_decision": "PENDING",
                }
                st.session_state.audit_log.append(audit_row)

                if result.decision == "EXECUTE":
                    st.success("All rules PASS → EXECUTE (low-risk roster action only)")
                else:
                    st.warning(f"HOLD FOR HUMAN → {result.hitl_gate}")

                st.info(
                    "In production this gate is the Backend Proxy that holds the sole myEvolv write key. "
                    "The LLM never writes."
                )
            except Exception as e:
                st.error(f"Parse or evaluation error: {e}")

# ----- Tab 2: Golden Set -----
with tab2:
    st.markdown("**7-case Golden Set** — consistency check against expected outcomes (Capstone Milestone 3).")
    if st.button("Run Golden Set"):
        results, consistent, total = run_golden_set()
        st.metric("Consistency", f"{consistent}/{total}")
        for r in results:
            icon = "✅" if r["consistent"] else "❌"
            st.write(f"{icon} **{r['case_id']}** — {r['description']}")
            st.caption(f"Got: {r['decision']} / {r['hitl_gate']}  |  Expected: {r['expected']}")
        if consistent == total:
            st.success("Golden Set: 7/7 consistent")
        else:
            st.error("Discrepancies found — review rules")

# ----- Tab 3: Audit Log -----
with tab3:
    st.markdown("**Immutable-style audit log** (session-local for prototype)")
    if st.session_state.audit_log:
        st.dataframe(st.session_state.audit_log, use_container_width=True)
        if st.button("Clear audit log"):
            st.session_state.audit_log = []
            st.rerun()
    else:
        st.info("No evaluations yet. Run a proposal on the first tab.")

st.divider()
st.caption(
    "FlowQueue Prototype · Capstone Group 7 · All data synthetic · "
    "Deterministic Python gate · No autonomous clinical writes"
)
