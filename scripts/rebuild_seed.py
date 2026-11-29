"""Rebuild derived attendee campaign seed and CSV from the original workbook."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "Attendee Dataset.xlsx"


def records(book, sheet):
    ws = book[sheet]
    headers = [cell.value for cell in ws[1]]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if any(value is not None for value in row):
            yield dict(zip(headers, row))


book = openpyxl.load_workbook(SOURCE, data_only=True, read_only=True)
marketing = list(records(book, "Daily Marketing"))
registrations = list(records(book, "Registrations"))
checkins = list(records(book, "Check-ins"))
campaign_defs = list(records(book, "Campaigns"))
latest_target = list(records(book, "Targets"))[-1]
channel_by_name = {r["campaign_name"]: r["channel"] for r in campaign_defs if r.get("campaign_name")}
rollup = defaultdict(Counter)
admitted_by_campaign = defaultdict(set)
all_admitted = set()

for row in marketing:
    name = row["campaign_name"]
    for field in ("impressions", "clicks", "reported_reach", "landing_page_sessions", "registration_starts", "marketing_spend_inr"):
        rollup[name][field] += row[field] or 0
for row in registrations:
    rollup[row["campaign_name"]]["registrations"] += 1
for row in checkins:
    if row["result"] == "admitted" and row["verification"] == "verified":
        all_admitted.add(row["person_id"])
        if row["campaign_name"]:
            admitted_by_campaign[row["campaign_name"]].add(row["person_id"])

total_spend = sum((r["marketing_spend_inr"] or 0) for r in marketing)
total_regs = len(registrations)
campaigns = []
for name, counts in rollup.items():
    spend = int(counts["marketing_spend_inr"])
    regs = int(counts["registrations"])
    campaigns.append({
        "name": name, "channel": channel_by_name[name],
        "sessions": int(counts["landing_page_sessions"]), "registrations": regs,
        "attendees": len(admitted_by_campaign[name]), "spend": spend,
        "budget": round(spend * latest_target["marketing_budget_inr"] / total_spend),
        "targetRegistrations": round(regs * latest_target["registration_goal"] / total_regs),
        "status": "Historical",
    })
campaigns[-1]["targetRegistrations"] += int(latest_target["registration_goal"]) - sum(c["targetRegistrations"] for c in campaigns)
unattributed = len(all_admitted) - sum(len(p) for p in admitted_by_campaign.values())
if unattributed:
    campaigns.append({"name": "Unattributed admissions", "channel": "unattributed", "sessions": 0,
                      "registrations": 0, "attendees": unattributed, "spend": 0, "budget": 0,
                      "targetRegistrations": 0, "status": "Unattributed"})

seed = {
    "profile": {"name": "Piyush Shakya"},
    "event": "CampusFest 2025", "sourceDate": "2025-04-20",
    "targets": {"sessions": sum(int(r["landing_page_sessions"] or 0) for r in marketing),
                "registrations": total_regs, "attendees": len(all_admitted), "spend": total_spend,
                "registrationGoal": int(latest_target["registration_goal"]),
                "attendeeGoal": int(latest_target["unique_external_visitors_goal"]),
                "budget": int(latest_target["marketing_budget_inr"])},
    "campaigns": campaigns, "tasks": [],
}
(ROOT / "data" / "seed.json").write_text(json.dumps(seed, indent=2))
with (ROOT / "data" / "campaign_metrics.csv").open("w", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["campaign", "sessions", "registrations", "unique_verified_attendees", "marketing_spend_inr",
                     "cost_per_registration_inr", "cost_per_verified_attendee_inr", "attribution_note"])
    for c in campaigns:
        writer.writerow([c["name"], c["sessions"], c["registrations"], c["attendees"], c["spend"],
                         round(c["spend"] / c["registrations"], 2) if c["registrations"] else "",
                         round(c["spend"] / c["attendees"], 2) if c["attendees"] and c["spend"] else "",
                         "No campaign attribution; excluded from campaign efficiency ranking" if c["channel"] == "unattributed" else "Observed attribution; not causal"])
print(f"Wrote {len(campaigns)} campaign rows to data/seed.json and data/campaign_metrics.csv")
