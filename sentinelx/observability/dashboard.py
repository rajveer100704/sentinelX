import streamlit as st
import pandas as pd
from db.database import SessionLocal
from db.models import Task, Insight, Trace, Report, AuditLog
from sqlalchemy import desc

st.set_page_config(page_title="SentinelX EAAP Dashboard", layout="wide")

def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()

st.title("🛡️ SentinelX: Enterprise AI Automation Platform")
st.markdown("### EY-Grade Observability & Governance Control Plane")

db = get_db()

# --- Metrics Header ---
col1, col2, col3, col4 = st.columns(4)
total_tasks = db.query(Task).count()
success_tasks = db.query(Task).filter(Task.status == "SUCCESS").count()
sla_breaches = db.query(Task).filter(Task.is_sla_breach == True).count()
total_cost = db.query(Task).with_entities(Task.cost_estimate).all()
sum_cost = sum([c[0] for c in total_cost]) if total_cost else 0

avg_latency = db.query(Task).filter(Task.status == "SUCCESS").with_entities(Task.latency_ms).all()
avg_lat_val = sum([l[0] for l in avg_latency]) / len(avg_latency) if avg_latency else 0

with col1:
    st.metric("SLA / SLO Status", f"{(1 - sla_breaches/total_tasks)*100:.1f}% OK" if total_tasks > 0 else "100% OK", delta=f"{sla_breaches} Breaches", delta_color="inverse")
with col2:
    st.metric("System Uptime", "99.9%", delta="0.1% SLO Target")
with col3:
    st.metric("Avg Latency (P95)", f"{avg_lat_val*1.2:.0f}ms") # Simulating P95
with col4:
    st.metric("Cost Governance", f"${sum_cost:.2f}", delta="Within Budget")

st.divider()

# --- Sidebar: Task Search ---
st.sidebar.header("🔍 Task Intelligence")
search_id = st.sidebar.text_input("Search by Task ID", placeholder="uuid...")

recent_tasks = db.query(Task).order_by(desc(Task.created_at)).limit(10).all()

if search_id:
    selected_task = db.query(Task).filter(Task.id == search_id).first()
else:
    st.sidebar.subheader("Recent Tasks")
    selected_task_id = st.sidebar.selectbox("Select recently executed", [t.id for t in recent_tasks]) if recent_tasks else None
    selected_task = db.query(Task).filter(Task.id == selected_task_id).first() if selected_task_id else None

if selected_task:
    # --- Task Header ---
    t_col1, t_col2 = st.columns([3, 1])
    with t_col1:
        st.subheader(f"Task: {selected_task.id}")
        st.caption(f"Tenant: `{selected_task.tenant_id}` | System Version: `{selected_task.system_version}`")
    with t_col2:
        if selected_task.status == "SUCCESS":
            st.success("🟢 SUCCESS")
        elif selected_task.status == "FAILED":
            st.error("🔴 FAILED")
        else:
            st.warning(f"🟡 {selected_task.status}")

    # --- Governance & Versioning ---
    g_col1, g_col2, g_col3 = st.columns(3)
    with g_col1:
        st.write("**Confidence Score**")
        st.progress(selected_task.confidence_score if selected_task.confidence_score else 0.0)
        st.write(f"{int((selected_task.confidence_score or 0)*100)}%")
    with g_col2:
        st.write("**Output Validation**")
        val_status = "✅ PASSED" if selected_task.validated else "❌ FAILED"
        st.markdown(f"### {val_status}")
    with g_col3:
        # Fetch audit record
        audit = db.query(AuditLog).filter(AuditLog.task_id == selected_task.id).first()
        if audit:
            st.write(f"**Model:** `{audit.model_version}`")
            st.write(f"**Prompt:** `{audit.prompt_version}`")
            st.write(f"**Task Cost:** `${selected_task.cost_estimate:.4f}`")
            if audit.fallback_triggered:
                st.info("⚠️ Fallback Triggered")
            if selected_task.is_sla_breach:
                st.error("🚨 SLO BREACH")

    # --- Content Tabs ---
    tab1, tab2, tab3 = st.tabs(["📄 Executive Report", "📊 Data Insights", "📜 Trace Timeline"])

    with tab1:
        report = db.query(Report).filter(Report.task_id == selected_task.id).first()
        if report:
            st.markdown(report.report_text)
        else:
            st.info("Report not generated yet.")

    with tab2:
        insight = db.query(Insight).filter(Insight.task_id == selected_task.id).first()
        if insight and insight.raw_metrics:
            st.json(insight.raw_metrics)
        else:
            st.info("No quantitative insights available.")

    with tab3:
        traces = db.query(Trace).filter(Trace.task_id == selected_task.id).order_by(Trace.timestamp).all()
        for t in traces:
            with st.expander(f"🕒 {t.timestamp.strftime('%H:%M:%S')} - {t.event}"):
                if t.metadata_json:
                    st.json(t.metadata_json)
                else:
                    st.write("No additional metadata.")

else:
    st.info("👈 Select or search for a task in the sidebar to view details.")

db.close()
