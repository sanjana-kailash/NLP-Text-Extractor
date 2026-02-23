import json
from typing import Any, Dict

import requests
import streamlit as st


st.set_page_config(page_title="NLP Text Extractor UI", layout="wide")
st.title("NLP Text Extractor")

api_base = st.sidebar.text_input("API Base URL", value="http://127.0.0.1:8000")
st.sidebar.caption("Run API first: python -m uvicorn src.main:app --reload --port 8000")


def render_response(data: Dict[str, Any]) -> None:
    st.subheader("Extraction Result")
    st.json(data)


tab_text, tab_file, tab_history = st.tabs(["Text", "File Upload", "History"])

with tab_text:
    text = st.text_area("Enter text", height=180)
    if st.button("Extract from Text", type="primary"):
        if not text.strip():
            st.warning("Please enter text.")
        else:
            response = requests.post(f"{api_base}/extract", json={"text": text}, timeout=60)
            if response.ok:
                render_response(response.json())
            else:
                st.error(f"Request failed: {response.status_code} - {response.text}")

with tab_file:
    files = st.file_uploader(
        "Upload .txt or .pdf files",
        type=["txt", "pdf"],
        accept_multiple_files=True,
    )
    if st.button("Extract from Files"):
        if not files:
            st.warning("Please upload at least one file.")
        elif len(files) == 1:
            file = files[0]
            payload = {"file": (file.name, file.getvalue(), file.type or "application/octet-stream")}
            response = requests.post(f"{api_base}/extract/file", files=payload, timeout=120)
            if response.ok:
                render_response(response.json())
            else:
                st.error(f"Request failed: {response.status_code} - {response.text}")
        else:
            payload = [
                ("files", (file.name, file.getvalue(), file.type or "application/octet-stream"))
                for file in files
            ]
            response = requests.post(f"{api_base}/extract/files", files=payload, timeout=180)
            if response.ok:
                st.subheader("Batch Result")
                st.json(response.json())
            else:
                st.error(f"Request failed: {response.status_code} - {response.text}")

with tab_history:
    limit = st.slider("Records to load", min_value=5, max_value=100, value=20, step=5)
    if st.button("Refresh History"):
        response = requests.get(f"{api_base}/records", params={"limit": limit}, timeout=60)
        if response.ok:
            records = response.json()
            if records:
                st.dataframe(
                    [
                        {
                            "extraction_id": item["extraction_id"],
                            "source_type": item["source_type"],
                            "source_name": item["source_name"],
                            "created_at": item["created_at"],
                        }
                        for item in records
                    ],
                    use_container_width=True,
                )
                st.caption("Latest record preview")
                st.code(json.dumps(records[0], indent=2), language="json")
            else:
                st.info("No records found.")
        else:
            st.error(f"Request failed: {response.status_code} - {response.text}")
