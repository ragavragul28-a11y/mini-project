import os
import random
from datetime import date, timedelta
import pandas as pd

random.seed(42)
os.makedirs("data", exist_ok=True)

CAMPAIGNS = ["Education", "Health", "Relief", "Livelihood", "Water"]
NUM_DONORS = 60
START = date(2025, 1, 1)
END = date(2026, 11, 30)

# Donor pool: first 8 are corporate, the rest individuals
donor_types = {f"D-{i:03d}": ("Corporate" if i <= 8 else "Individual")
               for i in range(1, NUM_DONORS + 1)}

rows = []
for n in range(1, 121):
    donor_ref = random.choice(list(donor_types))
    dtype = donor_types[donor_ref]
    if dtype == "Corporate":
        amount = random.choice([25000, 40000, 60000])
    else:
        amount = random.choice([500, 1000, 1500, 2000, 2500, 5000])
    if n in (7, 58):
        amount = 500000  # very large corporate gifts
    campaign = random.choice(CAMPAIGNS)
    if n in (12, 44, 90):
        campaign = ""  # missing campaign
    donated_on = START + timedelta(days=random.randint(0, (END - START).days))
    rows.append({
        "donor_ref": donor_ref,
        "campaign": campaign,
        "amount": amount,
        "donated_on": donated_on.isoformat(),
        "donor_type": dtype,
    })

# Sort by date, then set first_time from each donor's real history
df = pd.DataFrame(rows).sort_values("donated_on").reset_index(drop=True)
seen = set()
first_flags = []
for ref in df["donor_ref"]:
    first_flags.append("No" if ref in seen else "Yes")
    seen.add(ref)
df["first_time"] = first_flags
df.insert(0, "donation_id", [f"DN{i:04d}" for i in range(1, len(df) + 1)])

df.to_csv("data/donations.csv", index=False)
print(f"Wrote {len(df)} rows to data/donations.csv")
