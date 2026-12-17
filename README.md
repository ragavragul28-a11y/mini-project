# NGO Donation Insight & Thank-You Writer

## Problem and Dataset Source
NGO staff need quick views of giving trends by campaign and month, plus accurate thank-you letters. The dataset is synthetic, produced by `generate_data.py`. No real donor data is included.

## AI Workflow and Prompts
The AI writes letter bodies and one board summary paragraph only. Python computes every number with pandas and inserts the exact amount and campaign after the AI responds. Full prompts, including version 1 and version 2, are in `prompts/prompts.md`.

## Model Used
openai/gpt-oss-20b via the Groq API.

## Test Results (pass / fail)
See `test-log.md`. The 12 tests are listed but have not been run yet. Record Pass or Fail for each one after running it.

## Improvement and Re-test
Change made (version 2): tightened the tone of `LETTER_PROMPT_FIRST_TIME`, asking for sincere, specific wording and no superlatives.

Re-test letter tests 4, 5, 6, 7 and 12, then record:
- Before (v1): _fill in after testing_
- After (v2): _fill in after testing_
- Did it help: _fill in after testing_

## Responsible AI Checks
- Letters use only the exact amount and campaign from the CSV.
- Any digit other than the inserted amount or donor ID rejects the letter.
- Donor IDs are masked. Only `donor_ref` is sent in prompts.
- The raw CSV is never sent to the AI.
- Review all AI output before sending.

## Running locally
1. `pip install -r requirements.txt`
2. Create `.streamlit/secrets.toml` with `GROQ_API_KEY = "your_key"` (or copy `.env.example` to `.env`)
3. `python generate_data.py`
4. `streamlit run app.py`

## Live App Link
Not deployed yet. Add your Streamlit Community Cloud URL here.
