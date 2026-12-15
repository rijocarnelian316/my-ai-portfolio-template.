import os
import json
import pandas as pd
import streamlit as st

from groq import Groq
from dotenv import load_dotenv


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Release Notes Generator",
    page_icon="📝",
    layout="wide"
)

st.title("📝 AI Release Notes Generator")

st.write(
    "Transform your Git commit history into clear, "
    "structured release notes using AI."
)

st.divider()


# ============================================================
# 2. CONFIGURATION
# ============================================================

MODEL = "openai/gpt-oss-120b"

ALLOWED_CATEGORIES = {
    "Feature",
    "Fix",
    "Improvement",
    "Docs",
    "Chore"
}

REQUIRED_COLUMNS = [
    "commit_hash",
    "author",
    "date",
    "message",
    "files_changed",
    "release_tag"
]


# ============================================================
# 3. LOAD GROQ API KEY
# ============================================================

load_dotenv()


def get_groq_client():

    api_key = None

    # First check Streamlit Cloud secrets
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except Exception:
        pass

    # Otherwise use local .env file
    if not api_key:
        api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "Groq API key not found. "
            "Add GROQ_API_KEY to your .env file."
        )

    return Groq(api_key=api_key)


# ============================================================
# 4. LOAD PROMPTS
# ============================================================

# Get the directory containing this app.py file.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Build the absolute path to the prompts folder.
PROMPTS_DIR = os.path.join(BASE_DIR, "prompts")


def load_prompt(filename):

    prompt_path = os.path.join(
        PROMPTS_DIR,
        filename
    )

    if not os.path.isfile(prompt_path):
        raise FileNotFoundError(
            f"Prompt file not found: {prompt_path}"
        )

    with open(
        prompt_path,
        "r",
        encoding="utf-8"
    ) as file:

        return file.read()


# ============================================================
# 5. HELPER FUNCTION: PARSE AI JSON
# ============================================================

def parse_json_response(response_text):

    response_text = response_text.strip()

    # Remove Markdown code fences if returned by the model
    if response_text.startswith("```"):

        lines = response_text.splitlines()

        if lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        response_text = "\n".join(lines)

    return json.loads(response_text)


# ============================================================
# 6. AI COMMIT CLASSIFICATION
# ============================================================

def classify_commits(client, commits):

    system_prompt = load_prompt(
        "commit_classification.txt"
    )

    user_prompt = (
        "Classify the following Git commits.\n\n"
        + json.dumps(commits, indent=2)
    )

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

    if not ai_response:
        raise ValueError(
            "The AI returned an empty classification response."
        )

    result = parse_json_response(ai_response)

    if not isinstance(result, dict):
        raise ValueError("Invalid classification response.")

    classified_commits = result.get("commits")

    if not isinstance(classified_commits, list):
        raise ValueError(
            "AI response does not contain a valid commits list."
        )

    return classified_commits


# ============================================================
# 7. VALIDATE CLASSIFICATION RESULTS
# ============================================================

def validate_classifications(original_commits, classified_commits):

    original_hashes = {
        str(commit["commit_hash"]).strip()
        for commit in original_commits
    }

    returned_hashes = []

    for commit in classified_commits:

        if not isinstance(commit, dict):
            raise ValueError("Invalid commit entry from AI.")

        commit_hash = str(
            commit.get("commit_hash", "")
        ).strip()

        category = commit.get("category")

        if not commit_hash:
            raise ValueError("AI returned a commit without a hash.")

        if category not in ALLOWED_CATEGORIES:
            raise ValueError(
                f"Invalid category returned: {category}"
            )

        if commit_hash not in original_hashes:
            raise ValueError(
                f"AI invented an unknown commit hash: {commit_hash}"
            )

        if commit_hash in returned_hashes:
            raise ValueError(
                f"AI returned duplicate commit hash: {commit_hash}"
            )

        returned_hashes.append(commit_hash)

    if set(returned_hashes) != original_hashes:

        raise ValueError(
            "Some original commits were omitted by the AI."
        )

    return True


# ============================================================
# 8. GENERATE RELEASE NOTES
# ============================================================

def generate_release_notes(client, classified_commits):

    system_prompt = load_prompt(
        "release_notes.txt"
    )

    user_prompt = (
        "Generate user-facing release notes and a technical "
        "changelog from the following classified commits.\n\n"
        + json.dumps(classified_commits, indent=2)
    )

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

        temperature=0.2
    )

    ai_response = response.choices[0].message.content

    if not ai_response:
        raise ValueError(
            "The AI returned an empty release notes response."
        )

    result = parse_json_response(ai_response)

    if not isinstance(result, dict):
        raise ValueError("Invalid release notes response.")

    return result


# ============================================================
# 9. VALIDATE RELEASE NOTE TRACEABILITY
# ============================================================

def validate_release_notes(
    notes,
    classified_commits
):

    original_hashes = {
        str(commit["commit_hash"]).strip()
        for commit in classified_commits
    }

    categories_by_hash = {
        str(commit["commit_hash"]).strip():
        commit["category"]
        for commit in classified_commits
    }

    user_notes = notes.get("user_release_notes")
    technical_notes = notes.get("technical_changelog")

    if not isinstance(user_notes, list):
        raise ValueError("Invalid user release notes format.")

    if not isinstance(technical_notes, list):
        raise ValueError("Invalid technical changelog format.")

    # Validate user-facing notes
    for item in user_notes:

        if not isinstance(item, dict):
            raise ValueError("Invalid user release note item.")

        hashes = item.get("commit_hashes")

        if not isinstance(hashes, list) or not hashes:
            raise ValueError(
                "A user release note has no supporting commit hashes."
            )

        for commit_hash in hashes:

            if commit_hash not in original_hashes:
                raise ValueError(
                    f"Unknown hash in user notes: {commit_hash}"
                )

            if categories_by_hash[commit_hash] not in {
                "Feature",
                "Fix"
            }:
                raise ValueError(
                    "User-facing notes must only reference "
                    "Feature or Fix commits."
                )

    # Validate technical changelog
    for item in technical_notes:

        if not isinstance(item, dict):
            raise ValueError("Invalid technical changelog item.")

        hashes = item.get("commit_hashes")

        if not isinstance(hashes, list) or not hashes:
            raise ValueError(
                "A technical changelog item has no commit hashes."
            )

        for commit_hash in hashes:

            if commit_hash not in original_hashes:
                raise ValueError(
                    f"Unknown hash in technical changelog: {commit_hash}"
                )

    return True


# ============================================================
# 10. CREATE MARKDOWN DOWNLOADS
# ============================================================

def create_user_markdown(release, notes):

    markdown = [
        f"# Release Notes — {release}",
        "",
        "## What's New",
        ""
    ]

    user_notes = notes.get(
        "user_release_notes",
        []
    )

    if not user_notes:

        markdown.append(
            "No new features or bug fixes were identified."
        )

    else:

        for item in user_notes:

            markdown.append(
                f"### {item['title']}"
            )

            markdown.append(
                item["description"]
            )

            markdown.append(
                "**Supporting commits:** "
                + ", ".join(item["commit_hashes"])
            )

            markdown.append("")

    return "\n".join(markdown)


def create_technical_markdown(release, notes):

    markdown = [
        f"# Technical Changelog — {release}",
        ""
    ]

    technical_notes = notes.get(
        "technical_changelog",
        []
    )

    for category in ALLOWED_CATEGORIES:

        markdown.append(f"## {category}")

        matching_items = [
            item
            for item in technical_notes
            if item.get("category") == category
        ]

        if not matching_items:

            markdown.append("No changes recorded.")
            markdown.append("")

            continue

        for item in matching_items:

            hashes = ", ".join(
                item["commit_hashes"]
            )

            markdown.append(
                f"- {item['description']} "
                f"(`{hashes}`)"
            )

        markdown.append("")

    return "\n".join(markdown)


# ============================================================
# 11. CSV FILE UPLOAD
# ============================================================

st.header("1. Upload Commit History")

uploaded_file = st.file_uploader(
    "Upload your commits CSV file",
    type=["csv"]
)


if uploaded_file is not None:

    try:

        df = pd.read_csv(uploaded_file)

        # ----------------------------------------------------
        # Validate CSV
        # ----------------------------------------------------

        if df.empty:

            st.error("The uploaded CSV file is empty.")

            st.stop()

        missing_columns = [
            column
            for column in REQUIRED_COLUMNS
            if column not in df.columns
        ]

        if missing_columns:

            st.error(
                "Missing required columns: "
                + ", ".join(missing_columns)
            )

            st.stop()

        if df[REQUIRED_COLUMNS].isnull().any().any():

            st.error(
                "The CSV contains missing values in required columns."
            )

            st.stop()

        df["commit_hash"] = (
            df["commit_hash"].astype(str).str.strip()
        )

        if df["commit_hash"].duplicated().any():

            st.error(
                "Duplicate commit hashes were found in the CSV."
            )

            st.stop()

        st.success("CSV uploaded successfully!")

        # ----------------------------------------------------
        # Dataset preview
        # ----------------------------------------------------

        st.subheader("Dataset Preview")

        st.dataframe(
            df.head(10),
            use_container_width=True
        )

        st.write(
            f"**Total commits:** {len(df)}"
        )

        st.divider()

        # ====================================================
        # 12. SELECT RELEASE VERSION
        # ====================================================

        st.header("2. Select Release Version")

        releases = sorted(
            df["release_tag"].dropna().unique()
        )

        if not releases:

            st.warning(
                "No release versions found in the dataset."
            )

            st.stop()

        selected_release = st.selectbox(
            "Choose a release version:",
            releases
        )

        filtered_df = df[
            df["release_tag"] == selected_release
        ].copy()

        st.success(
            f"Selected release: {selected_release}"
        )

        st.write(
            f"**Commits in this release:** {len(filtered_df)}"
        )

        # ====================================================
        # 13. REMOVE MERGE COMMITS
        # ====================================================

        filtered_df = filtered_df[
            ~filtered_df["message"]
            .astype(str)
            .str.strip()
            .str.lower()
            .str.startswith("merge")
        ].copy()

        st.header("3. Processed Commits")

        st.write(
            f"**Commits after removing merge commits:** "
            f"{len(filtered_df)}"
        )

        st.dataframe(
            filtered_df,
            use_container_width=True
        )

        if filtered_df.empty:

            st.warning(
                "No commits remain after filtering."
            )

            st.stop()

        st.divider()

        # ====================================================
        # 14. GENERATE AI RELEASE DOCUMENTATION
        # ====================================================

        st.header("4. Generate Release Documentation")

        if st.button(
            "🚀 Generate Release Notes",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Connecting to Groq and classifying commits..."
                ):

                    client = get_groq_client()

                    commits = filtered_df[
                        ["commit_hash", "message"]
                    ].to_dict(orient="records")

                    classified_commits = classify_commits(
                        client,
                        commits
                    )

                    validate_classifications(
                        commits,
                        classified_commits
                    )

                st.success(
                    "All commits classified and validated!"
                )

                # ------------------------------------------------
                # Category breakdown using Pandas
                # ------------------------------------------------

                category_df = pd.DataFrame(
                    classified_commits
                )

                category_counts = (
                    category_df["category"]
                    .value_counts()
                    .reindex(
                        sorted(ALLOWED_CATEGORIES),
                        fill_value=0
                    )
                )

                st.subheader("Commit Category Breakdown")

                st.bar_chart(category_counts)

                st.dataframe(
                    category_counts.rename("Commit Count"),
                    use_container_width=True
                )

                # ------------------------------------------------
                # Generate release notes
                # ------------------------------------------------

                with st.spinner(
                    "Generating user-facing and technical notes..."
                ):

                    notes = generate_release_notes(
                        client,
                        classified_commits
                    )

                    validate_release_notes(
                        notes,
                        classified_commits
                    )

                st.success(
                    "Release notes generated and traceability validated!"
                )

                # ------------------------------------------------
                # User-facing release notes
                # ------------------------------------------------

                st.divider()

                st.header("5. User-Facing Release Notes")

                user_notes = notes.get(
                    "user_release_notes",
                    []
                )

                if not user_notes:

                    st.info(
                        "No new features or bug fixes were identified."
                    )

                for item in user_notes:

                    st.subheader(item["title"])

                    st.write(item["description"])

                    st.caption(
                        "Supporting commits: "
                        + ", ".join(item["commit_hashes"])
                    )

                # ------------------------------------------------
                # Technical changelog
                # ------------------------------------------------

                st.divider()

                st.header("6. Technical Changelog")

                technical_notes = notes.get(
                    "technical_changelog",
                    []
                )

                for category in sorted(ALLOWED_CATEGORIES):

                    matching_items = [
                        item
                        for item in technical_notes
                        if item.get("category") == category
                    ]

                    if matching_items:

                        st.subheader(category)

                        for item in matching_items:

                            st.write(
                                "- "
                                + item["description"]
                            )

                            st.caption(
                                "Commit hashes: "
                                + ", ".join(
                                    item["commit_hashes"]
                                )
                            )

                # ------------------------------------------------
                # Download Markdown files
                # ------------------------------------------------

                user_markdown = create_user_markdown(
                    selected_release,
                    notes
                )

                technical_markdown = create_technical_markdown(
                    selected_release,
                    notes
                )

                st.divider()

                st.header("7. Download Release Documentation")

                col1, col2 = st.columns(2)

                with col1:

                    st.download_button(
                        label="⬇️ Download User Release Notes",
                        data=user_markdown,
                        file_name=f"{selected_release}_release_notes.md",
                        mime="text/markdown"
                    )

                with col2:

                    st.download_button(
                        label="⬇️ Download Technical Changelog",
                        data=technical_markdown,
                        file_name=f"{selected_release}_technical_changelog.md",
                        mime="text/markdown"
                    )

            except Exception as error:

                st.error(
                    f"Release generation failed: {error}"
                )


    # ========================================================
    # 15. ERROR HANDLING
    # ========================================================

    except pd.errors.EmptyDataError:

        st.error(
            "The uploaded CSV file contains no data."
        )

    except pd.errors.ParserError:

        st.error(
            "Unable to read the CSV file. Check its format."
        )

    except Exception as error:

        st.error(
            f"An unexpected error occurred: {error}"
        )


else:

    st.info(
        "Please upload a CSV file to get started."
    )