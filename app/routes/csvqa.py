import pandas as pd
import re
from langchain_ollama import OllamaLLM
from langchain.prompts import PromptTemplate

# -----------------------------
# Load CSVs
# -----------------------------
laptops = pd.read_csv("D:\genai\csvDoc\data\laptop_data.csv")
cars = pd.read_csv("D:\genai\csvDoc\data\Car details.csv")

# -----------------------------
# Filter CSV based on question
# -----------------------------
def filter_data(df, question):
    filtered = df.copy()
    
    # Filter RAM if mentioned
    ram_match = re.search(r"(\d+)\s*gb", question.lower())
    if ram_match and "RAM" in df.columns:
        filtered = filtered[filtered["RAM"] >= int(ram_match.group(1))]

    # Filter Price if mentioned
    price_match = re.findall(r'\d+', question.replace(",", ""))
    if price_match and "Price" in df.columns:
        filtered = filtered[filtered["Price"] <= int(price_match[0])]

    return filtered.head(10)

# -----------------------------
# Determine which CSV to use
# -----------------------------
def select_csv(question):
    if any(word in question.lower() for word in ["laptop", "ram", "processor"]):
        return laptops
    elif any(word in question.lower() for word in ["car", "engine", "fuel"]):
        return cars
    else:
        return pd.concat([laptops, cars])

# -----------------------------
# Get recommendations from LLaMA 3
# -----------------------------
def get_recommendations(question):
    # Select CSV based on keywords
    df = select_csv(question)
    filtered_df = filter_data(df, question)
    context = filtered_df.to_dict(orient="records")

    # Build prompt
    prompt = f"""
You are an expert recommendation assistant.
User Question: {question}

Here are the available options:
{context}

Please provide at least 4 recommendations.
Each recommendation should be on a separate line and include reasoning.
"""
    # Initialize Ollama LLaMA3
    llm = OllamaLLM(model="llama3", n=1, max_tokens=1000)
    response = llm.invoke(prompt)

    # Split response into separate lines and remove empty lines
    recommendations = [line.strip() for line in response.split("\n") if line.strip()]

    # Return as list instead of a single string
    return recommendations, context
