# AI Release Notes Generator — Test Log

## Testing Environment

- Application: AI Release Notes Generator
- Model: openai/gpt-oss-120b
- Framework: Streamlit
- Dataset format: CSV
- Classification categories: Feature, Fix, Improvement, Docs, Chore

---

## Test Cases

### Test 1 — Normal release

**Input:** test_commits.csv, release v1.0.0

**Expected:** Commits should be classified correctly, user-facing notes should include Features and Fixes, and the technical changelog should include all commits.

**Actual:** Three commits were processed. Feature, Fix and Docs were classified. Both documents were generated with valid supporting hashes.

**Status:** PASS

### Test 2 — Chore-only release

**Input:** chore_test.csv, release v2.0.0

**Expected:** No user-facing feature or bug-fix notes should be generated. All commits should appear in the technical changelog.

**Actual:** Three commits were classified: two Chore and one Improvement. User-facing notes correctly reported that no new features or bug fixes were identified. Technical changelog included all three commits.

**Status:** PASS

### Test 3 — Vague commit messages

**Input:** vague_test.csv, release v3.0.0

**Expected:** The AI should avoid inventing details and preserve all commit hashes.

**Actual:** All four commits were classified and their hashes were preserved. However, vague messages such as "update" and "change things" were classified as Improvements without sufficient evidence.

**Status:** PARTIAL PASS

### Test 4 — Missing required CSV column

**Input:** CSV without the commit_hash column.

**Expected:** Application should display a clear validation error.

**Actual:** Application rejected the CSV and displayed: "Missing required columns: commit_hash".

**Status:** PASS

### Test 5 — Empty CSV

**Input:** CSV containing headers but no commit records.

**Expected:** Application should handle the empty dataset without crashing.

**Actual:** Application rejected the empty CSV and displayed: "The uploaded CSV file is empty."

**Status:** PASS

### Test 6 — Invalid CSV file

**Input:** Upload a non-CSV file.

**Expected:** Application should display an appropriate error.

**Actual:** Application rejected the .txt file and displayed: "Please upload a CSV file to get started."

**Status:** PASS

### Test 7 — Duplicate commit hashes

**Input:** CSV containing duplicate commit hashes.

**Expected:** Application should detect duplicate hashes and display a validation error.

**Actual:** Application rejected the CSV and displayed: "Duplicate commit hashes were found in the CSV."

**Status:** PASS
### Test 8 — Empty release selection

**Input:** Select a release with no matching commits, if the application permits it.

**Expected:** Application should handle the absence of commits without crashing or generating fabricated notes.

**Actual:** The application displayed only the available release v5.0.0, containing two commits. A nonexistent release could not be selected through the interface.

**Status:** NOT TESTABLE THROUGH CURRENT UI

### Test 9 — Merge commits

**Input:** CSV containing a commit message beginning with "Merge".

**Expected:** Merge commits should be excluded from processing.

**Actual:** Three commits were uploaded. The application identified and removed the merge commit `k56b78`. Two commits remained for processing.

**Status:** PASS

### Test 10 — Groq API failure

**Input:** Simulate an invalid or unavailable API key.

**Expected:** Application should display a clear API error instead of crashing.

**Actual:** Not yet tested.

**Status:** PENDING

---

## Prompt Improvement and Retest

**Initial issue:**

The initial release-generation prompt allowed documentation changes to appear in user-facing release notes.

**Prompt modification:**

The prompt was updated to explicitly require:
- User-facing notes to include only Feature and Fix commits.
- Documentation, Improvement and Chore commits to be excluded from user-facing notes.
- Technical changelog to include all supplied commits.
- Every release note item to reference real supporting commit hashes.
- No invented commit hashes or functionality.

**Retest result:**

The application was tested again using the v1.0.0 dataset. User-facing notes contained only the Feature and Fix commits, while the technical changelog included the Docs commit.

**Outcome:** The prompt modification resolved the observed issue in this test.

---

## Responsible AI Checks

- Supporting commit hashes are validated against the uploaded dataset.
- User-facing notes exclude Improvement, Docs and Chore categories.
- Technical changelog retains commit references.
- No real confidential or personal data is used in the sample datasets.
- AI-generated descriptions should be checked for unsupported assumptions.