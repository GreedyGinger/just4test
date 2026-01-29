import streamlit as st
import pandas as pd
import openai

st.title("🕵️‍♀️ Competitor Intelligence Digest PoC")

# Upload
prev_csv = st.file_uploader("Upload LAST week's CSV", type="csv")
curr_csv = st.file_uploader("Upload THIS week's CSV", type="csv")

if prev_csv and curr_csv:
    prev_df = pd.read_csv(prev_csv)
    curr_df = pd.read_csv(curr_csv)

    st.success("Files loaded successfully!")

    # Normalize key fields
    key_cols = ['Link Description & Docs / Key Links', 'Target Market', 'Positioning / Strategy', 'Recent Developments / Highlights']
    prev_df = prev_df.rename(columns=lambda x: x.strip())
    curr_df = curr_df.rename(columns=lambda x: x.strip())

    # Detect differences
    merged = curr_df.merge(prev_df, on="Link Description & Docs / Key Links", how="outer", indicator=True)
    changes = merged[merged['_merge'] != 'both']

    if not changes.empty:
        st.write("### 🚨 Detected Changes")
        st.dataframe(changes)

        # AI-powered summarization (pseudo)
        openai.api_key = st.secrets["OPENAI_API_KEY"]
        context = "\n".join([
            f"{row['Link Description & Docs / Key Links']}: {row.get('Recent Developments / Highlights', '')}"
            for _, row in changes.iterrows()
        ])

        with st.spinner("Generating weekly competitor digest..."):
            summary = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an analyst summarizing weekly EdTech competitor updates."},
                    {"role": "user", "content": f"Summarize key changes below as a weekly digest:\n{context}"}
                ]
            )
        st.markdown(summary.choices[0].message.content)
    else:
        st.info("No meaningful changes detected this week.")
