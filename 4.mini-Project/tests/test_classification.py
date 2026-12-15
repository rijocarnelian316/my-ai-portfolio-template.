import os
import json
import pandas as pd

from dotenv import load_dotenv
from groq import Groq


# ==========================================
# 1. LOAD API KEY
# ==========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Groq API key not found in .env file")


# ==========================================
# 2. CONNECT TO GROQ
# ==========================================

client = Groq(api_key=api_key)

MODEL = "openai/gpt-oss-120b"


# ==========================================
# 3. LOAD CLASSIFICATION PROMPT
# ==========================================

with open(
    "prompts/commit_classification.txt",
    "r",
    encoding="utf-8"
) as file:

    system_prompt = file.read()


# ==========================================
# 4. LOAD COMMIT DATASET
# ==========================================

df = pd.read_csv("test_commits.csv")

selected_release = "v1.0.0"

filtered_df = df[
    df["release_tag"] == selected_release
].copy()

print(f"\nSelected release: {selected_release}")
print(f"Number of commits: {len(filtered_df)}")


# ==========================================
# 5. PREPARE COMMIT DATA FOR AI
# ==========================================

commits = filtered_df[
    ["commit_hash", "message"]
].to_dict(orient="records")

user_prompt = (
    "Classify the following Git commits.\n\n"
    + json.dumps(commits, indent=2)
)


# ==========================================
# 6. SEND REQUEST TO GROQ
# ==========================================

try:

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0
    )

    ai_response = response.choices[0].message.content

    print("\nAI RAW RESPONSE:")
    print(ai_response)


    # ==========================================
    # 7. PARSE AI JSON RESPONSE
    # ==========================================

    result = json.loads(ai_response)

    classified_commits = result["commits"]

    # ==========================================
    # 8. VALIDATE AI OUTPUT
    # ==========================================

    allowed_categories = {
        "Feature",
        "Fix",
        "Improvement",
        "Docs",
        "Chore"
    }

    original_hashes = set(filtered_df["commit_hash"])

    returned_hashes = {
        commit["commit_hash"]
        for commit in classified_commits
    }

    for commit in classified_commits:

        if commit["category"] not in allowed_categories:
            raise ValueError(
                f"Invalid category: {commit['category']}"
            )

        if commit["commit_hash"] not in original_hashes:
            raise ValueError(
                f"Unknown commit hash: {commit['commit_hash']}"
            )

    if returned_hashes != original_hashes:
        raise ValueError(
            "AI did not return exactly the original commit hashes."
        )

    # ==========================================
    # 9. DISPLAY CLASSIFICATION RESULTS
    # ==========================================

    print("\nCLASSIFICATION RESULTS")

    for commit in classified_commits:

        print(
            f"\nCommit: {commit['commit_hash']}"
            f"\nCategory: {commit['category']}"
            f"\nReason: {commit['reason']}"
        )

    print("\nSUCCESS: All commits were classified and validated!")


except json.JSONDecodeError:

    print("\nERROR: Groq returned invalid JSON.")

except Exception as error:

    print("\nCLASSIFICATION FAILED:")
    print(error)