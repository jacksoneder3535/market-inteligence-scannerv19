import pandas as pd
import streamlit as st


def render(frame):
    st.header("High-risk paper trading")
    st.caption("Explore volatile assets with hypothetical positions. Estimates use the last scanned quote.")
    if frame.empty: st.info("Waiting for a broad market scan."); return
    moves=pd.to_numeric(frame["1d %"],errors="coerce")
    threshold=st.slider("Minimum absolute one-day move (%)",1,50,5)
    choices=frame.loc[moves.abs().ge(threshold)&frame.Price.gt(0)].copy()
    if choices.empty: st.info("No scanned assets meet this threshold."); return
    choices["Absolute move %"]=moves.loc[choices.index].abs()
    choices=choices.sort_values("Absolute move %",ascending=False)
    st.dataframe(choices[["Asset","Market","Price","1d %","Data date"]],hide_index=True)
    idx=st.selectbox("Simulated position",choices.index,format_func=lambda i:f"{choices.at[i,'Asset']} ({choices.at[i,'Market']})")
    row=choices.loc[idx]
    amount=st.number_input("Hypothetical long position (USD)",1.,1000000.,1000.)
    move=st.slider("Stress scenario (%)",-100,100,-20)
    st.metric("Simulated profit / loss",f"${amount*move/100:,.2f}")
    st.caption("Scenario excludes fees and slippage.")
    if st.button("Record a virtual entry"):
        st.session_state.setdefault("risk_entries",[]).append({"Asset":row.Asset,"Market":row.Market,"Entry quote date":row["Data date"],"Entry":row.Price,"Paper USD":amount})
    entries=pd.DataFrame(st.session_state.get("risk_entries",[]))
    if not entries.empty:
        marked=entries.merge(frame[["Asset","Market","Price","Data date"]],on=["Asset","Market"],how="left")
        marked["Paper P/L USD"]=marked["Paper USD"]*(marked.Price/marked.Entry-1)
        st.dataframe(marked,hide_index=True)
        st.download_button("Export virtual entries",marked.to_csv(index=False),"risk_journal.csv")
