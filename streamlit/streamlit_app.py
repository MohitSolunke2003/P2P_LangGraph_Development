import streamlit as st
import requests
import json
import uuid

# Backend endpoint
BACKEND_URL = "http://localhost:8000/chat/stream"

st.set_page_config(page_title="ProcBay AI Search", layout="wide")
st.title("🔎 ProcBay AI — LangGraph + Elastic (KNN + BM25)")

# Session ID (important for future gates/resume)
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# Search input
query = st.text_input("Search for products")

# Search button
if st.button("Search"):
    if not query.strip():
        st.warning("Please enter a search query.")
    else:
        payload = {
            "session_id": st.session_state.session_id,
            "message": query
        }

        # Call backend with streaming enabled
        with requests.post(
            BACKEND_URL,
            json=payload,
            stream=True
        ) as response:

            if response.status_code != 200:
                st.error(f"Backend error: {response.status_code}")
            else:
                st.divider()

                # 🔥 THIS IS THE EVENT LOOP
                for line in response.iter_lines(decode_unicode=True):
                    if not line:
                        continue

                    if line.startswith("data: "):
                        event = json.loads(line.replace("data: ", ""))

                        # -------------------------
                        # STATUS MESSAGES
                        # -------------------------
                        if event["type"] == "status":
                            st.info(event["data"])

                        # -------------------------
                        # SIMPLE TEXT MESSAGES
                        # -------------------------
                        elif event["type"] == "text":
                            st.write(event["data"])

                        # -------------------------
                        # PRODUCT RESULTS TABLE
                        # -------------------------
                        elif event["type"] == "product_results":
                            shown = event.get("meta", {}).get("shown", 0)
                            total = event.get("meta", {}).get("total", shown)
                            st.success(f"Found {shown} products out of {total}")

                            if event["data"]:
                                st.dataframe(
                                    event["data"],
                                    use_container_width=True
                                )
                            else:
                                st.warning("No products found.")

                        # -------------------------
                        # 🔥 FILTER SUGGESTIONS (FACETS)
                        # -------------------------
                        elif event["type"] == "filter_suggestions":
                            st.subheader("🔍 Narrow your search")

                            facets = event["data"]

                            for facet_name, options in facets.items():
                                if not options:
                                    continue

                                st.markdown(f"**{facet_name.title()}**")
                                for opt in options:
                                    st.markdown(
                                        f"- {opt['value']} ({opt['count']})"
                                    )

                st.divider()




# import streamlit as st
# import requests
# import json
# import uuid

# BACKEND_URL = "http://localhost:8000/chat/stream"

# st.title("ProcBay AI - Supervisor + Intake (Postgres View Search)")

# if "session_id" not in st.session_state:
#     st.session_state.session_id = str(uuid.uuid4())

# query = st.text_input("Search products (from Postgres view):")

# if st.button("Search"):
#     payload = {"session_id": st.session_state.session_id, "message": query}

#     with requests.post(BACKEND_URL, json=payload, stream=True) as r:
#         if r.status_code != 200:
#             st.error(f"Backend error: {r.status_code}")

#         elif data["type"] == "filter_suggestions":
#             st.subheader("🔍 Narrow your search")
#             for k, options in data["data"].items():
#                 if options:
#                     st.write(f"**{k.title()}**")
#                     for o in options:
#                         st.write(f"- {o['value']} ({o['count']})")  

#         else:
#             results_table = None
#             for line in r.iter_lines(decode_unicode=True):
#                 if not line:
#                     continue
#                 if line.startswith("data: "):
#                     data = json.loads(line.replace("data: ", ""))

#                     if data["type"] == "status":
#                         st.info(data["data"])

#                     elif data["type"] == "text":
#                         st.write(data["data"])

#                     elif data["type"] == "product_results":
#                         items = data["data"]
#                         st.success(f"Found: {len(items)} items")
#                         if items:
#                             st.dataframe(items)
#                         else:
#                             st.warning("No items found.")
