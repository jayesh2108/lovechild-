import streamlit as st
import openai
import pandas as pd

# --- 1. PAGE SETUP ---
st.set_page_config(page_title="LoveChild Prompt Finder", layout="wide", page_icon="💄")
st.title("💄 LoveChild.in: Organic Prompt Finder")
st.markdown("Generate high-intent, non-branded shopping queries for your product categories.")

# --- 2. SIDEBAR SETUP ---
with st.sidebar:
    st.header("🔑 Configuration")
    api_key = st.text_input("Enter OpenAI API Key", type="password")
    st.divider()
    st.info("This tool generates organic prompts to help you understand how users search for your products.")

# --- 3. SESSION STATE ---
if 'master_prompts' not in st.session_state:
    st.session_state.master_prompts = pd.DataFrame(columns=["Category", "Prompt"])

# --- 4. STEP 1: CATEGORY INPUT ---
st.subheader("📋 Step 1: Enter Product Categories")
col_in, col_btn = st.columns([3, 1])

with col_in:
    categories = st.text_area(
        "Enter categories (comma separated)", 
        placeholder="e.g., Brown Lipstick, Skin Tint, Long-wear Kajal",
        height=100
    )

if col_btn.button("✨ Generate Prompts"):
    if not api_key:
        st.error("❌ Please enter your OpenAI API Key in the sidebar.")
    elif not categories:
        st.warning("⚠️ Please enter at least one category.")
    else:
        with st.spinner("Generating high-intent queries..."):
            try:
                client = openai.OpenAI(api_key=api_key)
                cat_list = [c.strip() for c in categories.split(",") if c.strip()]
                new_data = []

                for cat in cat_list:
                    # Requesting 10 generic, high-intent queries per category
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{
                            "role": "user", 
                            "content": f"Generate 10 realistic, non-branded, high-intent shopping queries Indian users ask AI for: '{cat}'. "
                                       f"Focus on quality, skin tone, and longevity. One per line. No brand names."
                        }]
                    )
                    queries = response.choices[0].message.content.strip().splitlines()
                    for q in queries:
                        new_data.append({"Category": cat, "Prompt": q.strip("-•1234567890. ")})
                
                # Update table
                st.session_state.master_prompts = pd.DataFrame(new_data)
            except Exception as e:
                st.error(f"Error: {e}")

# --- 5. STEP 2: SHOW PROMPTS ---
st.divider()
st.subheader("🔍 Step 2: Generated Prompts")

if not st.session_state.master_prompts.empty:
    st.write("Below are the organic queries generated. You can edit or add more directly in the table.")
    
    # Editable Table
    edited_df = st.data_editor(
        st.session_state.master_prompts, 
        num_rows="dynamic", 
        use_container_width=True
    )

    # Download Option
    csv = edited_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Prompts as CSV",
        data=csv,
        file_name="lovechild_organic_prompts.csv",
        mime="text/csv",
    )
else:
    st.info("No prompts generated yet. Enter categories above and click 'Generate Prompts'.")

if st.button("🗑️ Clear List"):
    st.session_state.master_prompts = pd.DataFrame(columns=["Category", "Prompt"])
    st.rerun()