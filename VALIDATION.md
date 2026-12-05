# ScholarDesk validation

Date: 2026-12-05 · Windows · Python 3.11

## Verified locally

- Installed the pinned development requirements into an isolated environment. Fixed the `uvloop` requirement to skip Windows.
- Non-live suite: **184 passed, 4 live tests deselected**, 24 dependency-deprecation warnings, 48.19 seconds.
- Dependency consistency: all 199 installed packages compatible.
- Python compilation of application, frontend and tests passed.
- New revision modules and tests passed targeted Ruff checks.
- Browser inspected the redesigned overview at desktop width and Revision Shelf at 390 × 844. Mobile document width was 390 px, with no horizontal overflow.
- Live local API root/health responded correctly with ScholarDesk branding. Gemini/email configuration was reported absent.
- Preserved the MIT notice, added a modification copyright for Rahul J, and credited the redesign/additions accurately.
- Found no configured key patterns in the inspected candidate source. No real credentials were included.

## Fixes beyond visual changes

- Added revision bookmarks with search, deduplication, removal and Markdown export.
- Added quiz-attempt export and a list of incorrect/unanswered MCQs to revisit.
- Preserved both dictionary and string-form backend citations in exports.
- Corrected a quiz-scoring edge case where missing answers and missing keys could compare equal.
- Cleared quiz input widgets when retaking an attempt.
- Fixed a broken human-approval test fixture referencing an uncreated document.
- Corrected package discovery to include application subpackages and frontend.
- Removed the inherited personal sender fallback from the n8n template.

## Not verified

No real Gemini key, Gmail SMTP/IMAP credentials or live n8n instance was used. Live LLM generation, embeddings, delivery and inbox receipt remain unverified for this adaptation. Four live tests were explicitly deselected rather than passed. UI tests use a fake backend where appropriate; they do not establish model-answer quality.

Inherited live evidence files, screenshots, private/runtime data and logs are not included in this release. No claim is made that prior run evidence belongs to Rahul J's demonstration.

GitHub Actions is configured; inspect its run on the published commit for remote CI status.
