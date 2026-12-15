# 📝 AI Release Notes Generator

An AI-powered application that transforms Git commit history into clear, structured release documentation.

Built using Python, Streamlit, Pandas and the Groq API.

**App URL** : https://my-ai-portfolio-template-udyctp54krb9ky6pj53zba.streamlit.app/

## 1. Problem Statement

Software projects generate numerous Git commits during development. Manually reviewing these commits and preparing release notes can be time-consuming.

This application automates the process by classifying commits, generating user-facing release notes and producing a technical changelog.

## 2. Features

- Upload Git commit history through CSV files.
- Preview uploaded commit data.
- Validate required CSV columns and detect duplicate commit hashes.
- Filter commits by release version.
- Remove merge commits.
- Classify commits into five categories:
  - Feature
  - Fix
  - Improvement
  - Docs
  - Chore
- Generate user-facing release notes.
- Generate a technical changelog with commit references.
- Display a category breakdown chart.
- Download both documents as Markdown files.
- Validate supporting commit hashes against the uploaded dataset.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | User interface |
| Pandas | Dataset processing and analysis |
| Groq API | AI-powered commit classification and documentation |
| openai/gpt-oss-120b | Language model |
| python-dotenv | Environment variable management |

## 4. Dataset

The application accepts CSV files containing the following columns:

| Column | Description |
|---|---|
| commit_hash | Unique commit identifier |
| author | Commit author |
| date | Commit date |
| message | Git commit message |
| files_changed | Number of files changed |
| release_tag | Associated release version |

Sample datasets used during development contain synthetic commit data.

The application requires at least these six columns.

## 5. AI Workflow

The application follows this workflow:

1. Upload the Git commit history CSV.
2. Validate the dataset.
3. Select a release version.
4. Filter commits using Pandas.
5. Remove merge commits.
6. Send relevant commit information to the Groq API.
7. Classify commits into predefined categories.
8. Validate AI-generated classifications and commit references.
9. Generate user-facing release notes and a technical changelog.
10. Display the category breakdown and provide Markdown downloads.

## 6. Prompt Engineering

The project uses separate prompt files:

- `prompts/commit_classification.txt`
- `prompts/release_notes.txt`

The classification prompt instructs the model to categorize commits into the five predefined categories and preserve commit hashes.

The release-generation prompt separates user-facing documentation from technical documentation.

User-facing notes include only Features and Fixes. The technical changelog includes all classified categories.

### Prompt Improvement

During testing, the initial release-generation prompt allowed documentation changes to appear in user-facing release notes.

The prompt was modified to explicitly restrict user-facing notes to Feature and Fix categories while requiring all commits to appear in the technical changelog.

The application was retested using the same dataset. The observed issue was resolved.

## 7. Testing

Testing was performed using synthetic CSV datasets and API failure scenarios.

The test log is available in `test-log.md`.

Test coverage includes:

- Normal release generation
- Chore-only releases
- Vague commit messages
- Missing required columns
- Empty CSV files
- Invalid file uploads
- Duplicate commit hashes
- Empty release selection
- Merge commit filtering
- Groq API authentication failure

Some limitations were identified during testing:

- Vague commit messages can lead to uncertain classifications.
- Empty releases cannot currently be selected through the application's release dropdown.

See `test-log.md` for actual test results.

## 8. Responsible AI

- Commit references are validated against the uploaded dataset.
- AI-generated descriptions should be checked for unsupported assumptions.
- User-facing release notes exclude documentation, maintenance and improvement categories.
- API credentials are stored in environment variables rather than hardcoded in source files.
- Sample datasets use synthetic data.
- The application should not be used with confidential commit information unless its handling has been reviewed.

## 9. Project Structure

```text
release-notes-generator/
│
├── prompts/
│   ├── commit_classification.txt
│   └── release_notes.txt
│
├── data/
│   └── commits.csv
│
├── app.py
├── requirements.txt
├── test-log.md
├── .env.example
├── .gitignore
└── README.md
```

## 10. Installation and Execution

### Prerequisites

- Python 3.10 or later
- Git
- Groq API key

### Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd release-notes-generator
```

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure the API key

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never upload your actual `.env` file to GitHub.

### Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 11. Deployment

The application is intended for deployment using Streamlit Community Cloud.

The Groq API key should be configured through the application's Streamlit Secrets settings.

**Live Application:** To be added after deployment.

## 12. Future Improvements

- Improve handling of vague commit messages.
- Introduce more robust uncertainty detection.
- Support direct GitHub repository integration.
- Improve validation of technical changelog completeness.
- Add automated unit tests.
- Support additional release documentation formats.

## 13. Author

Developed as an academic project demonstrating Python application development, data processing, prompt engineering and AI integration.
