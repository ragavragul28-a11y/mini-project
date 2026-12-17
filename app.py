import os
import io
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# ---------- PROMPTS (version 1 in prompts/prompts.md; v2 changes FIRST_TIME tone) ----------
LETTER_PROMPT_FIRST_TIME = """Write a warm, welcoming thank-you letter body (120-150 words) to a first-time donor.
Introduce the NGO's work in general terms. Do not claim any impact.
Use these placeholders exactly, once each where natural: {donor_ref}, {amount}, {campaign}.
Do not write any other numbers, dates, or impact claims. Plain text only."""

LETTER_PROMPT_REPEAT = """Write a warm thank-you letter body (100-130 words) to a repeat donor.
Acknowledge their continued support. Do not claim any impact.
Use these placeholders exactly, once each where natural: {donor_ref}, {amount}, {campaign}.
Do not write any other numbers, dates, or impact claims. Plain text only."""

SUMMARY_PROMPT = """You are writing a monthly fundraising summary paragraph for the board.
Use ONLY the figures in the table below. Do not invent or round numbers differently.
Write one paragraph (80-120 words), plain text.

TABLE:
{table}"""

REQUIRED_COLS = ["donation_id", "donor_ref", "campaign", "amount",
                 "donated_on", "donor_type", "first_time"]
MODEL = "openai/gpt-oss-20b"

st.set_page_config(page_title="NGO Donation Insight", layout="wide")
st.title("NGO Donation Insight & Thank-You Writer")

# ---------- API KEY ----------
api_key = None
try:
    api_key = st.secrets.get("GROQ_API_KEY")
except Exception:
    api_key = None
if not api_key:
    api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    st.error("GROQ_API_KEY is missing. Add it to .streamlit/secrets.toml or .env.")
    st.stop()
client = Groq(api_key=api_key)


def call_llm(prompt):
    """Single entry point for Groq. Returns text or None on failure."""
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.6,
        )
        text = (resp.choices[0].message.content or "").strip()
        if not text:
            st.warning("The AI returned an empty response. Please regenerate.")
            return None
        return text
    except Exception as e:
        st.warning(f"Groq API error: {e}. Please try again.")
        return None


def format_inr(value):
    return f"₹{value:,.0f}"


# ---------- DATA INPUT ----------
st.sidebar.header("Data")
uploaded = st.sidebar.file_uploader("Upload donations.csv", type="csv")
use_sample = st.sidebar.checkbox("Use sample data")

raw_bytes = None
if uploaded is not None:
    raw_bytes = uploaded.getvalue()
elif use_sample:
    try:
        with open("data/donations.csv", "rb") as f:
            raw_bytes = f.read()
    except FileNotFoundError:
        st.error("Sample file not found. Run: python generate_data.py")
        st.stop()

if raw_bytes is None:
    st.info("Upload a CSV or tick 'Use sample data' to begin.")
    st.stop()

try:
    df = pd.read_csv(io.BytesIO(raw_bytes), dtype=str)
except pd.errors.EmptyDataError:
    st.error("The file is empty.")
    st.stop()
except Exception as e:
    st.error(f"The file could not be read: {e}")
    st.stop()

if df.empty:
    st.error("The file has no data rows.")
    st.stop()

missing = [c for c in REQUIRED_COLS if c not in df.columns]
if missing:
    st.error(f"Missing required columns: {', '.join(missing)}")
    st.stop()

# ---------- CLEANING (pandas only) ----------
df["campaign"] = df["campaign"].fillna("").str.strip().replace("", "Unspecified")
df["donated_on"] = pd.to_datetime(df["donated_on"], errors="coerce")
bad_dates = int(df["donated_on"].isna().sum())
if bad_dates:
    st.warning(f"{bad_dates} row(s) have unparseable dates and are excluded from monthly views.")

df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
bad_amounts = int(df["amount"].isna().sum())
if bad_amounts:
    st.warning(f"{bad_amounts} row(s) have invalid amounts and are excluded from totals.")

df["month"] = df["donated_on"].dt.strftime("%Y-%m")
df["valid_amount"] = df["amount"].notna() & (df["amount"] > 0)
nonpos = int((df["amount"].notna() & (df["amount"] <= 0)).sum())
if nonpos:
    st.warning(f"{nonpos} row(s) have amount = 0 or negative and are excluded from averages.")

p99 = df.loc[df["valid_amount"], "amount"].quantile(0.99) if df["valid_amount"].any() else None
df["large_gift_flag"] = ""
if p99 is not None:
    df.loc[df["valid_amount"] & (df["amount"] > p99), "large_gift_flag"] = "Above 99th percentile"

st.subheader("Data preview")
st.dataframe(df.head(50), use_container_width=True)

# ---------- FILTERS ----------
st.sidebar.header("Filters")
campaigns = sorted(df["campaign"].unique())
sel_campaigns = st.sidebar.multiselect("Campaign", campaigns, default=campaigns)
donor_types = sorted(df["donor_type"].dropna().unique())
sel_types = st.sidebar.multiselect("Donor type", donor_types, default=donor_types)

valid_dates = df["donated_on"].dropna()
if valid_dates.empty:
    st.error("No valid dates found; cannot apply a date filter.")
    st.stop()
dmin, dmax = valid_dates.min().date(), valid_dates.max().date()
date_range = st.sidebar.date_input("Date range", (dmin, dmax), min_value=dmin, max_value=dmax)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start, end = pd.Timestamp(dmin), pd.Timestamp(dmax)

fdf = df[
    df["campaign"].isin(sel_campaigns)
    & df["donor_type"].isin(sel_types)
    & (df["donated_on"] >= start) & (df["donated_on"] <= end)
].copy()

if fdf.empty:
    st.info("No donations match the current filters. Adjust the filters in the sidebar.")
    st.stop()

# ---------- COMPUTED METRICS (pandas only) ----------
valid = fdf[fdf["valid_amount"]]
total_all = valid["amount"].sum()
avg_all = valid["amount"].mean() if not valid.empty else 0
repeat_rate = (fdf["first_time"].str.strip() == "No").sum() / len(fdf) * 100

by_campaign = valid.groupby("campaign").agg(
    total=("amount", "sum"), count=("amount", "size"), average_gift=("amount", "mean")
).reset_index()
rep_by_camp = fdf.groupby("campaign")["first_time"].apply(
    lambda s: (s.str.strip() == "No").sum() / len(s) * 100
).rename("repeat_rate_pct").reset_index()
by_campaign = rep_by_camp.merge(by_campaign, on="campaign", how="left").fillna(0)

by_month = valid.dropna(subset=["month"]).groupby("month").agg(
    total=("amount", "sum"), count=("amount", "size")).reset_index()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total donations", format_inr(total_all))
c2.metric("Donations (rows)", f"{len(fdf):,}")
c3.metric("Average gift", format_inr(avg_all))
c4.metric("Repeat-donor rate", f"{repeat_rate:.1f}%")

st.subheader("Totals by campaign")
if by_campaign.empty:
    st.info("No valid campaign amounts to show.")
else:
    st.dataframe(by_campaign.round(1), use_container_width=True)
    st.bar_chart(by_campaign.set_index("campaign")["total"])

st.subheader("Totals by month")
if by_month.empty:
    st.info("No valid monthly donations to show.")
else:
    st.dataframe(by_month, use_container_width=True)
    st.line_chart(by_month.set_index("month")["total"])

flagged = fdf[fdf["large_gift_flag"] != ""]
if not flagged.empty:
    st.warning(f"{len(flagged)} very large gift(s) flagged (above 99th percentile). Totals include them.")
    st.dataframe(flagged[["donation_id", "campaign", "amount", "large_gift_flag"]])

# ---------- LETTERS ----------
st.subheader("Thank-you letters")


def build_letter(row):
    """AI writes the body; Python inserts exact facts and checks for stray digits."""
    is_first = str(row["first_time"]).strip() == "Yes"
    prompt = LETTER_PROMPT_FIRST_TIME if is_first else LETTER_PROMPT_REPEAT
    has_campaign = row["campaign"] != "Unspecified"
    if not has_campaign:
        prompt += "\nDo not name any campaign; write a neutral letter."
    amount_txt = format_inr(row["amount"])
    campaign_txt = row["campaign"] if has_campaign else "our work"

    body = call_llm(prompt)
    if body is None:
        return None
    body = (body.replace("{donor_ref}", row["donor_ref"])
                .replace("{amount}", amount_txt)
                .replace("{campaign}", campaign_txt))
    # Reject if any digit remains after removing the only allowed numbers
    leftover = body.replace(amount_txt, "").replace(row["donor_ref"], "")
    if any(ch.isdigit() for ch in leftover):
        st.warning(f"Letter for {row['donation_id']} contains numbers other than the donation amount and was rejected. Regenerate.")
        return None
    return body


valid_letters = valid.copy()
if valid_letters.empty:
    st.info("No donations with valid amounts to write letters for.")
else:
    valid_letters["label"] = valid_letters["donor_ref"] + " | " + valid_letters["donation_id"]
    choice = st.selectbox("Pick a donation", valid_letters["label"].tolist())
    row = valid_letters[valid_letters["label"] == choice].iloc[0]

    if st.button("Preview letter for selected donation"):
        letter = build_letter(row)
        if letter:
            st.text_area("Letter preview", letter, height=220)

    if st.button("Generate letters for all donations in view"):
        all_letters = []
        progress = st.progress(0.0)
        total_rows = len(valid_letters)
        for i, (_, r) in enumerate(valid_letters.iterrows()):
            text = build_letter(r)
            if text:
                all_letters.append(f"--- {r['donation_id']} | {r['donor_ref']} ---\n{text}\n")
            progress.progress((i + 1) / total_rows)
        st.session_state["letters_txt"] = "\n".join(all_letters)

    if st.session_state.get("letters_txt"):
        st.download_button("Download all letters (.txt)", st.session_state["letters_txt"],
                           file_name="thank_you_letters.txt")

# ---------- BOARD SUMMARY ----------
st.subheader("Monthly fundraising summary for the board")
if st.button("Generate board summary"):
    if by_campaign.empty and by_month.empty:
        st.info("No data to summarise after filters.")
    else:
        table_txt = "CAMPAIGN TOTALS:\n" + by_campaign.round(1).to_string(index=False)
        table_txt += "\n\nMONTHLY TOTALS:\n" + by_month.to_string(index=False)
        table_txt += (f"\n\nOVERALL: total={total_all:.0f}, average_gift={avg_all:.0f}, "
                      f"repeat_rate_pct={repeat_rate:.1f}")
        summary = call_llm(SUMMARY_PROMPT.format(table=table_txt))
        if summary:
            st.session_state["summary_txt"] = summary

if st.session_state.get("summary_txt"):
    st.write(st.session_state["summary_txt"])
    st.download_button("Download board summary (.txt)", st.session_state["summary_txt"],
                       file_name="board_summary.txt")

# ---------- RESPONSIBLE AI ----------
st.divider()
st.caption(
    "**Responsible AI note:** Letters use only the exact amount and campaign from the CSV. "
    "AI writes text only; all numbers come from pandas. Review all AI output before sending. "
    "Donor IDs are masked. Use synthetic data only."
)
