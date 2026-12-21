"""Run with uv run streamlit run src/tma/ui/app.py."""

import os

import httpx
import pandas as pd
import streamlit as st

API = os.getenv("TMA_API_URL", "http://127.0.0.1:8000").rstrip("/")


def request(method, path, **kwargs):
    response = httpx.request(method, API + path, timeout=180, **kwargs)
    response.raise_for_status()
    return response.json()


@st.cache_data(show_spinner="Loading FD001 estimates…")
def predictions(api_url):
    response = httpx.get(api_url + "/fleet", timeout=120)
    response.raise_for_status()
    return pd.DataFrame(response.json()).sort_values("rul")


def fleet():
    st.subheader("Fleet triage")
    frame = predictions(API)
    low = frame.rul < 30
    st.caption(
        f"{low.sum()} of {len(frame)} engines have fewer than 30 predicted cycles remaining. "
        "Std measures spread across five models."
    )
    styled = frame.style.map(
        lambda v: "background-color: #ffe4ba; color: #592700" if v < 30 else "",
        subset=["rul"],
    )
    st.dataframe(
        styled,
        hide_index=True,
        height=370,
        alt=f"Lowest estimated remaining life first. {low.sum()} engines below 30 cycles.",
        column_config={
            "engine_id": "Engine",
            "rul": st.column_config.NumberColumn("RUL (cycles)", format="%.2f"),
            "std": st.column_config.NumberColumn("Std (cycles)", format="%.2f"),
        },
    )


def answer(data):
    st.markdown(data["answer"])
    for citation in data["citations"]:
        st.caption(
            f"Printed page {citation['printed_page']} · PDF page {citation['pdf_page']}"
        )
        st.text(citation["quote"])
    calls = data["tool_calls"]
    if calls:
        with st.expander(f"Tool calls ({len(calls)})"):
            for call in calls:
                state = "OK" if call["ok"] else "Error"
                st.write(f"{call['name']} · {state} · {call['latency_ms']:.0f} ms")
                st.json(call["args"])
                if call["error"]:
                    st.text(call["error"])
    if data["guardrail_events"]:
        st.caption("Guardrails · " + ", ".join(data["guardrail_events"]))


def chat():
    st.subheader("Maintenance assistant")
    history = st.session_state.setdefault("history", [])
    if st.button("New conversation", disabled=not history):
        history.clear()
        st.session_state.pop("conversation_id", None)
        st.rerun()
    with st.container(height=470):
        if not history:
            st.write(
                "Ask about an engine, compare predicted life or look up a handbook passage."
            )
            st.caption("Try “Which three engines need attention first?”")
        for question, response in history:
            with st.chat_message("user"):
                st.text(question)
            with st.chat_message("assistant"):
                answer(response)
    if prompt := st.chat_input("Ask about the FD001 fleet or handbook", max_chars=8000):
        with st.spinner("Checking the request…"):
            result = request(
                "POST",
                "/chat",
                json={
                    "message": prompt,
                    "conversation_id": st.session_state.get("conversation_id"),
                },
            )
        st.session_state.conversation_id = result["conversation_id"]
        history.append((prompt, result))
        st.rerun()


def orders():
    st.subheader("Pending work orders")
    pending = request("GET", "/work-orders?status=proposed")
    if not pending:
        st.caption("No proposals awaiting review.")
    for order in pending:
        number = order["id"]
        with st.container(border=True):
            st.write(
                f"**#{number} · {order['engine_id']}** · {order['priority'].title()} priority"
            )
            st.text(order["task"])
            st.text(order["justification"])
            with st.container(horizontal=True):
                for action in ("approve", "reject"):
                    if st.button(action.title(), key=f"{action}-{number}"):
                        decision = request("POST", f"/work-orders/{number}/{action}")
                        st.session_state.notice = (
                            f"Order #{number} {decision['status']}."
                        )
                        st.rerun()


def panel(render):
    try:
        render()
    except httpx.HTTPStatusError as exc:
        st.error(
            f"API returned HTTP {exc.response.status_code}. Check the API and refresh before trying again."
        )
    except httpx.RequestError:
        st.error(
            "No API response. Check the FastAPI service and refresh to confirm the latest status."
        )


def main():
    st.set_page_config(page_title="FD001 · Turbofan maintenance", layout="wide")
    st.title("FD001 maintenance desk")
    st.warning(
        "Research demo only. This is not an airworthiness tool. Maintenance history is synthetic."
    )
    if notice := st.session_state.pop("notice", None):
        st.success(notice)
    left, right = st.columns([3, 2], gap="large")
    with left:
        panel(chat)
    with right:
        panel(fleet)
        panel(orders)


if __name__ == "__main__":
    main()
