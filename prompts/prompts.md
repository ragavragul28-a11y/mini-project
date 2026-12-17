# AI Prompts

## Version 1 (original)

**LETTER_PROMPT_FIRST_TIME**
Write a warm, welcoming thank-you letter body (120-150 words) to a first-time donor.
Introduce the NGO's work in general terms. Do not claim any impact.
Use these placeholders exactly, once each where natural: {donor_ref}, {amount}, {campaign}.
Do not write any other numbers, dates, or impact claims. Plain text only.

**LETTER_PROMPT_REPEAT**
Write a warm thank-you letter body (100-130 words) to a repeat donor.
Acknowledge their continued support. Do not claim any impact.
Use these placeholders exactly, once each where natural: {donor_ref}, {amount}, {campaign}.
Do not write any other numbers, dates, or impact claims. Plain text only.

**SUMMARY_PROMPT**
You are writing a monthly fundraising summary paragraph for the board.
Use ONLY the figures in the table below. Do not invent or round numbers differently.
Write one paragraph (80-120 words), plain text.

TABLE:
{table}

## Version 2 (after one change)

Change: LETTER_PROMPT_FIRST_TIME only. Tone instruction tightened. All other prompts unchanged.

**LETTER_PROMPT_FIRST_TIME**
Write a warm, welcoming thank-you letter body (120-150 words) to a first-time donor.
Tone: sincere and specific, not generic. Avoid superlatives such as "amazing" or "incredible".
Introduce the NGO's work in general terms. Do not claim any impact.
Use these placeholders exactly, once each where natural: {donor_ref}, {amount}, {campaign}.
Do not write any other numbers, dates, or impact claims. Plain text only.
