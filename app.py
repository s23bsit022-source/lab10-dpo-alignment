import json
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Lab 10: DPO Alignment Explorer", layout="wide")

with open("lab10_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

st.title("Lab 10: DPO Alignment Experiment Dashboard")
st.caption(f"Base Model: `{data['meta']['model']}` | Dataset: `{data['meta']['dataset']}` | {data['meta']['student_program']}")

df_scores = pd.DataFrame(data["scores"])
df_scores["Total"] = df_scores[["Helpfulness", "Relevance", "Clarity", "Instruction_Following"]].sum(axis=1)

# Top KPI Cards
summary = df_scores.groupby("Model")["Total"].mean()
c1, c2, c3 = st.columns(3)
c1.metric("Base Model Avg Score", f"{summary.get('Base', 0):.2f} / 20")
c2.metric("DPO (Beta = 0.1) Avg Score", f"{summary.get('DPO (b=0.1)', 0):.2f} / 20", f"{summary.get('DPO (b=0.1)', 0) - summary.get('Base', 0):+.2f}")
c3.metric("DPO (Beta = 0.5) Avg Score", f"{summary.get('DPO (b=0.5)', 0):.2f} / 20", f"{summary.get('DPO (b=0.5)', 0) - summary.get('Base', 0):+.2f} (Winner)")

tab1, tab2, tab3 = st.tabs(["Side-by-Side Model Outputs", "Evaluation Rubric & Charts", "DPO Training Logs"])

with tab1:
    prompt_options = {f"{p['id']} — {p['task_type']}": p["id"] for p in data["prompts"]}
    selected_label = st.selectbox("Select Evaluation Prompt:", list(prompt_options.keys()))
    pid = prompt_options[selected_label]
    item = data["results"][pid]

    st.info(f"**Prompt ({item['task_type']}):** {item['prompt']}")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.subheader("Base Model")
        st.write(item["base_response"])
    with col_b:
        st.subheader("DPO (Beta = 0.1)")
        st.write(item["dpo_01_response"])
    with col_c:
        st.subheader("DPO (Beta = 0.5)")
        st.write(item["dpo_05_response"])

with tab2:
    st.subheader("Mean Score Comparison by Criterion (1-5 Scale)")
    avg_table = df_scores.groupby("Model")[["Helpfulness", "Relevance", "Clarity", "Instruction_Following", "Total"]].mean().round(2)
    st.dataframe(avg_table, use_container_width=True)
    st.bar_chart(avg_table[["Helpfulness", "Relevance", "Clarity", "Instruction_Following"]])
    st.subheader("Detailed Per-Prompt Rubric Breakdown")
    st.dataframe(df_scores, use_container_width=True)

with tab3:
    col_l1, col_l2 = st.columns(2)
    with col_l1:
        st.subheader("Experiment A: Beta = 0.1 Logs")
        st.dataframe(pd.DataFrame(data["logs_beta_01"]), use_container_width=True)
    with col_l2:
        st.subheader("Experiment B: Beta = 0.5 Logs")
        st.dataframe(pd.DataFrame(data["logs_beta_05"]), use_container_width=True)
