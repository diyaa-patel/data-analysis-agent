import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import anthropic
from dotenv import load_dotenv
import os
import traceback

# Load API key
load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Page setup
st.set_page_config(page_title="Data Analysis Agent", page_icon="🤖", layout="wide")
st.title("🤖 Data Analysis Agent")
st.caption("Upload a CSV dataset and ask questions about it in plain English.")

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "df" not in st.session_state:
    st.session_state.df = None

# File upload
uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file is not None:
    st.session_state.df = pd.read_csv(uploaded_file)
    st.success(f"Dataset loaded — {st.session_state.df.shape[0]} rows, {st.session_state.df.shape[1]} columns")
    with st.expander("Preview dataset"):
        st.dataframe(st.session_state.df.head(10))

# Chat interface
if st.session_state.df is not None:
    st.divider()
    st.subheader("Ask the agent anything about your data")

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input
    if prompt := st.chat_input("Ask a question about your data..."):

        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        df = st.session_state.df

        data_context = f"""You are a data analysis agent. You have access to a dataset with the following properties:

Shape: {df.shape[0]} rows, {df.shape[1]} columns
Columns: {df.columns.tolist()}
Data types: {df.dtypes.to_dict()}
Sample data (first 5 rows):
{df.head().to_string()}

Basic statistics:
{df.describe().to_string()}

Missing values per column:
{df.isnull().sum().to_dict()}

The user is asking: {prompt}

Your job is to:
1. Understand what the user wants to know
2. Write Python pandas code to answer their question
3. Explain your findings in plain English that a non-technical engineer could understand

IMPORTANT RULES:
- Always store your final result in a variable called 'result'
- If creating a plot, use matplotlib and call plt.tight_layout() at the end
- The dataframe is available as 'df'
- Write clean simple code
- After the code write a clear explanation of what you found

Format your response EXACTLY like this:
CODE:
```python
# your code here
```
EXPLANATION:
Your plain English explanation here."""

        with st.chat_message("assistant"):
            with st.spinner("Agent is thinking..."):
                try:
                    response = client.messages.create(
                        model="claude-sonnet-4-6",
                        max_tokens=1000,
                        messages=[
                            {"role": "user", "content": data_context}
                        ]
                    )

                    response_text = response.content[0].text

                    if "CODE:" in response_text and "EXPLANATION:" in response_text:
                        code_part = response_text.split("CODE:")[1].split("EXPLANATION:")[0].strip()
                        explanation_part = response_text.split("EXPLANATION:")[1].strip()

                        code_part = code_part.replace("```python", "").replace("```", "").strip()

                        exec_globals = {"df": df, "pd": pd, "plt": plt, "sns": sns}
                        exec(code_part, exec_globals)

                        st.markdown(explanation_part)

                        if "result" in exec_globals:
                            result = exec_globals["result"]
                            if isinstance(result, pd.DataFrame):
                                st.dataframe(result)
                            elif isinstance(result, pd.Series):
                                st.dataframe(result.reset_index())
                            else:
                                st.info(f"Result: {result}")

                        if plt.get_fignums():
                            st.pyplot(plt.gcf())
                            plt.clf()

                        with st.expander("See the code the agent ran"):
                            st.code(code_part, language="python")

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": explanation_part
                        })

                    else:
                        st.markdown(response_text)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response_text
                        })

                except Exception as e:
                    st.error(f"Something went wrong: {str(e)}")
                    st.code(traceback.format_exc())

else:
    st.info("👆 Upload a CSV file to get started")

# Sidebar
with st.sidebar:
    st.header("💡 Example questions")
    st.markdown("""
    Once you upload a dataset try asking:
    - *What are the main trends in this data?*
    - *Show me a histogram of [column name]*
    - *What is the average [column name] by [other column]?*
    - *Are there any missing values?*
    - *Which column has the highest correlation with [target]?*
    - *Show me the top 10 rows sorted by [column]*
    - *What are the outliers in this dataset?*
    """)

    if st.session_state.df is not None:
        st.divider()
        st.header("📊 Dataset info")
        st.write(f"**Rows:** {st.session_state.df.shape[0]}")
        st.write(f"**Columns:** {st.session_state.df.shape[1]}")
        st.write("**Column names:**")
        for col in st.session_state.df.columns:
            st.write(f"- {col}")