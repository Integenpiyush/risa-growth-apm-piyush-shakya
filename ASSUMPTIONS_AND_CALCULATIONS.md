# Assumptions and exact calculations

## Source facts (selected workbook)

Source workbook: `data/Attendee Dataset.xlsx`, fictional CampusFest 2025, records through 20 April 2025. Latest revised target row is effective 15 March 2025.

| Metric | Calculation | Result |
|---|---|---:|
| Reported reach | Sum of `Daily Marketing.reported_reach` across all campaign-days; not deduplicated across channels | 668,711 |
| Landing sessions | Sum `Daily Marketing.landing_page_sessions` | 24,736 |
| Registrations | Count distinct `Registrations.registration_id` | 2,840 |
| Verified admissions | Count distinct `Check-ins.person_id` where `result = admitted` and `verification = verified` | 2,090 |
| Marketing spend | Sum `Daily Marketing.marketing_spend_inr` | ₹274,000 |
| Session → registration | 2,840 / 24,736 | 11.48% |
| Registration → verified admission | 2,090 / 2,840 | 73.59% |
| Spend / registration | ₹274,000 / 2,840 | ₹96.48 |
| Spend / verified admission | ₹274,000 / 2,090 | ₹131.10 |
| Revised registration goal | `Targets.registration_goal`, latest effective row | 3,200 |
| Revised verified visitor goal | `Targets.unique_external_visitors_goal`, latest effective row | 2,200 |
| Revised marketing budget | `Targets.marketing_budget_inr`, latest effective row | ₹300,000 |

### Campaign actuals

Spend and sessions are sums of campaign-day rows; registrations are distinct registration records; attendees are distinct person IDs within campaign after filtering to verified admitted outcomes. Cost per attendee = campaign spend / campaign unique attendees. Cost per registration = campaign spend / campaign registrations. Counts are rounded as whole records; cost values are exact division rounded to 2 decimals.

| Campaign | Sessions | Registrations | Verified attendees | Spend | Cost / registration | Cost / attendee |
|---|---:|---:|---:|---:|---:|---:|
| Organic Search | 1,893 | 290 | 215 | ₹14,000 | ₹48.28 | ₹65.12 |
| Campus Ambassadors | 3,724 | 520 | 390 | ₹42,000 | ₹80.77 | ₹107.69 |
| College Partnerships | 5,246 | 450 | 385 | ₹31,000 | ₹68.89 | ₹80.52 |
| Paid Social | 5,282 | 680 | 340 | ₹93,000 | ₹136.76 | ₹273.53 |
| Creator Partners | 4,118 | 350 | 175 | ₹59,000 | ₹168.57 | ₹337.14 |
| Student Referrals | 2,575 | 350 | 275 | ₹19,000 | ₹54.29 | ₹69.09 |
| Community Groups | 1,898 | 200 | 165 | ₹16,000 | ₹80.00 | ₹96.97 |
| **Campaign-attributed subtotal** | **24,736** | **2,840** | **1,945** | **₹274,000** |  |  |

Campaign plan defaults allocate the revised ₹300,000 budget and 3,200 registration goal in proportion to each campaign’s historical spend and registration share; rounding is adjusted to reconcile exactly. These are planning allocations, not source campaign-level targets.

145 of the 2,090 verified people have no campaign attribution in the workbook. They appear as `Unattributed admissions` in the dashboard and are excluded from campaign cost rankings because there is no source spend or channel value to divide. The remaining 1,945 campaign-attributed people plus 145 unattributed people reconcile to 2,090 unique admissions. The previous draft inflated campaign attendance by summing check-in records rather than unique attendees; this package corrects that.

### Three-slide strategy model

Historical rates: 2,840 / 24,736 = **11.48%** session-to-registration; 2,090 / 2,840 = **73.59%** registration-to-admission.

The deck sets planning conversion assumptions slightly below historical rates to allow for larger acquisition volume and changing channel mix:

- **Base:** 30,000 sessions × 10.0% = 3,000 registrations; 3,000 × 75.0% = 2,250 verified attendees. Spend cap ₹300,000; ceiling cost per attendee = ₹133.33 if fully spent.
- **Stretch:** 36,000 sessions × 10.0% = 3,600 registrations; 3,600 × 75.0% = 2,700 verified attendees. The 3,000-person venue capacity mentioned on slide 1 is a planning cap that must be confirmed.
- Bengaluru audience sizing: 12 campuses × approximately 10,000 students = approximately 120,000 potentially addressable students; 30% campaign reach = 36,000. Both campus count and enrollment are assumptions pending local verification, not workbook facts.
- Five bets allocate ₹275,000 (₹80k + ₹60k + ₹45k + ₹65k + ₹25k), leaving ₹25,000 contingency inside the ₹300k budget. Their gross registration-upside ranges are directional assumptions, overlap and are not additive forecasts. Only the modeled deduplicated funnel target is used as the goal.

Scale/change/stop thresholds are proposed operating rules, not historical findings. A successful test should show incremental verified attendance against a randomized or matched holdout before budget is scaled. Historical channel associations do not prove causal lift.

## Interpretation limits

- Reported reach is summed across channels and may double-count people.
- The input workbook is synthetic and city-neutral, and the activity is historical.
- Campaign association is first-touch/record attribution, not a causal experiment.
- Platform-level cost depends on the workbook's recorded campaign marketing spend.
- Attendance is defined as distinct verified admitted people, not admission-event rows, pending/unverified rows, or denied check-ins.
- Sponsor data is outside the selected attendee-growth track and is not used for recommendations.
