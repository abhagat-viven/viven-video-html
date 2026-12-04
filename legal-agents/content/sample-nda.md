# Sample NDA and mocked data (all fictional)

Everything on screen in the Agents film comes from this file: the NDA, the readout, Adv. Neha's review, the payment and the other agents. Nothing is real. The companies, people, payment ID and clauses are invented for the video.

Cast:

| Who | On screen | Role |
|---|---|---|
| Space | **Spaces for Lawyers** | The space the client is in. Its twin writes every agent message. |
| Advocate | **Adv. Neha** | Commercial contracts lawyer and the space admin. Initials NS. |
| Client | **Rohan Mehta** | Director, Northstar Logistics Systems Ltd. Initials RM. |
| Other side | Veridian Freight Analytics Pvt. Ltd. | The company whose draft it is. |
| Left-nav connections | Adv. Neha · Dr. Ananya Iyer | Decoration on first entry only. |
| Left-nav spaces | **Spaces for Lawyers** · Interview Practice Lab | One legal space, one education space. |

---

## 1. The NDA (what the client uploads)

**File:** `Veridian_Northstar_Mutual_NDA.pdf` · 4 pages

**MUTUAL NON-DISCLOSURE AGREEMENT**

This Agreement is made on 24 November 2026 between **Veridian Freight Analytics Pvt. Ltd.**, a company incorporated under the Companies Act, 2013, with its registered office at Whitefield, Bengaluru 560066 ("Veridian"), and **Northstar Logistics Systems Ltd.**, with its registered office at Andheri East, Mumbai 400069 ("Northstar"). Each is a "Party", and the Party receiving information is the "Receiving Party".

1. **Confidential Information.** Any information disclosed by one Party to the other, including route-optimisation algorithms, telemetry datasets, pricing models and customer integration roadmaps, whether marked confidential or not.
2. **Purpose.** The Parties will share Confidential Information only to evaluate a supply-chain software integration partnership (the "Purpose").
3. **Non-compete.** For a period of two years after termination of this Agreement, the Receiving Party shall not engage in any business that competes with the Disclosing Party anywhere in India.
4. **Obligations.** The Receiving Party shall protect Confidential Information with at least reasonable care and share it only with employees who need it for the Purpose.
5. **Governing law and jurisdiction.** This Agreement is governed by the laws of England and Wales, and the courts of London shall have exclusive jurisdiction.
6. **Term.** This Agreement continues until either Party ends it on 30 days' written notice. Obligations under clause 4 survive for five years.
7. **Liquidated damages.** For each breach, the Receiving Party shall pay Veridian ₹50,00,000 as liquidated damages, without Veridian having to prove any loss.
8. **Return of information.** Within 15 days of a written request, the Receiving Party shall return or destroy all Confidential Information.
9. **Execution.** This Agreement may be signed in counterparts, including by electronic signature.
10. **No licence.** Nothing in this Agreement grants any licence to any intellectual property.
11. **Data sharing.** Either Party may share operational data, including driver and customer contact details, with the other for the Purpose.
12. **Entire agreement.** This Agreement is the entire agreement between the Parties about its subject matter.

Signed for Veridian: Karthik Rao, CEO · Signed for Northstar: ______________

### The five problems built into it

| Clause | Problem | Severity | Why (Indian law) |
|---|---|---|---|
| 3 · Non-compete | A two-year restraint across India after the agreement ends | High | Likely void under section 27 of the Indian Contract Act, 1872 |
| 5 · Governing law | English law, London courts | High | Costly and slow for two Indian companies to enforce |
| 7 · Liquidated damages | ₹50 lakh per breach, one way, with no proof of loss | High | Section 74 caps recovery at reasonable compensation, and the clause binds only Northstar |
| 9 · Stamp duty | Doesn't say who pays stamp duty | Medium | An unstamped agreement isn't admissible as evidence until the duty is paid |
| 11 · Personal data | Driver and customer details shared with no safeguards | Medium | No obligations under the Digital Personal Data Protection Act, 2023 |

---

## 2. The conversation (client side, in the space)

- **Client types:** I need my NDA reviewed under Indian law
- **Intake form** (the space replies with "NDA review (Indian jurisdiction) · A few quick questions"):
  - Which side are you on? → Disclosing · **Receiving** · Both
  - Whose draft is it? → Ours · **The other side's**
  - Anything worrying you? → *The penalty clause and the non-compete*
  - Upload your NDA → `Veridian_Northstar_Mutual_NDA.pdf` ✓
- **Collapsed answers:** ✓ Your answers · 3 · NDA attached
- **Checklist** ("Reading your NDA"): Reading the document → Checking clauses under Indian law → Checking what's missing
- **Space message:** Thanks, I have your answers and your NDA. I'm preparing your readout now.
- **Status line:** ⓘ NDA readout ready

## 3. The readout (free, preliminary)

**Card in the chat:** NDA review (Indian jurisdiction) · ✦ AI-generated · Preliminary
**Your NDA readout**
Mutual NDA for a supply-chain software partnership. You are the receiving side.

| | |
|---|---|
| Document | Mutual Non-Disclosure Agreement |
| Parties | Veridian Freight Analytics Pvt. Ltd. and Northstar Logistics Systems Ltd. |
| Issues flagged | 5, for your lawyer to review |

[Open readout]

**Side panel:** `NDA readout.pdf` · 2 pages · 10 KB

- NDA review (Indian jurisdiction) · Dec 1
- **NDA readout**
- Mutual NDA for a supply-chain software integration partnership, addressed to the receiving side.
- **Key terms**: Date, 24 November 2026 · Parties · Disclosing party, Veridian · Receiving party, Northstar · Purpose · Confidential information · Term, until 30 days' notice, with confidentiality surviving five years · Governing law, England and Wales, courts of London
- **Flagged for review · 5**: the five rows from the table above, one line each
- **Suggested questions · 2**
  1. Does clause 3 hold up in India?
  2. Can we move disputes to Indian courts?

## 4. The paid review offer and payment

**Get a written review from Adv. Neha, space admin**
- A written review of your NDA
- An answer to each suggested question
- A PDF of the redlines to take to the other side

Adv. Neha replies within 3 business days. · [🔒 Pay ₹1,000.00]

**Razorpay (mocked, no test-mode banner)**
- Header: TwinCafe
- Processing your payment → Confirming Payment → Payment Successful
- Receipt: TwinCafe · ₹1,000 · Dec 1, 2026, 9:14 PM · Card | pay_Q4xTk7mN2bLs9V · Visit razorpay.com/support for queries

**After payment (one box):** ● Pending review · Your NDA readout · 5 issues flagged · Paid ₹1,000 · Sent to Adv. Neha · Her written review arrives within 3 days

## 5. The lawyer side (Adv. Neha)

**Queue item:** NDA review (Indian jurisdiction) · Rohan Mehta, Northstar Logistics · Paid ₹1,000 · Dec 1 · [● Pending review · Start]

**Draft review written by the agent:** Sign with changes. Clauses 3, 5 and 7 are the main issues for you under Indian law.

| Clause | Draft decision | Proposed wording |
|---|---|---|
| 3 · Non-compete | Use redline | Deleted. Nothing in this Agreement restricts either Party from carrying on its lawful business after termination, subject to clause 4. |
| 5 · Governing law | Use redline | This Agreement is governed by the laws of India, and the courts at Mumbai have exclusive jurisdiction. |
| 7 · Liquidated damages | Use redline | Each Party is liable to the other for actual, proven losses arising from its breach. |
| 9 · Stamp duty | Note only | Add: stamp duty to be borne equally by the Parties. |
| 11 · Personal data | Note only | Add: personal data to be handled in line with the DPDP Act, 2023. |

**Neha's refinement** (the "Refine" beat): in clause 3 she types an edit after the draft: "…subject to clause 4 **and to the non-solicitation of employees for twelve months**."

**Answers to the client's questions**
1. *Does clause 3 hold up in India?* Not as written. A post-termination non-compete is likely void under section 27 of the Indian Contract Act. I've replaced it with a narrow non-solicit.
2. *Can we move disputes to Indian courts?* Yes. Ask for Indian law and courts at Mumbai. Both companies are in India, so Veridian should accept it.

[Approve and send]

## 6. Back to the client

- ✓ Reviewed by Adv. Neha
- **My review of your NDA**: Sign with changes. Clauses 3, 5 and 7 are the main issues for you under Indian law…
- `NDA_review_Veridian_Northstar.pdf` · 3 pages, with Neha's letterhead (Adv. Neha · Spaces for Lawyers · 1 Dec 2026), the clause 3, 5 and 7 redlines (struck in red, inserted in green), and her sign-off ("Neha", reviewed and signed off by Adv. Neha).

## 7. The other agents (breadth beat)

- **Power of attorney and affidavit**: Special power of attorney to sell a flat in Pune, to be signed in Dubai, UAE · 25 blanks to fill with the lawyer
- **Do I have a case? (Indian jurisdiction)**: Deposit of ₹1,20,000 withheld by the landlord after move-out · First view: Worth pursuing · **Worth pursuing but act fast** · Weak as it stands
### The idea sweep (key 8): 25 pills in four rows

These come from the team's launch ideas list. The three agents already shown (NDA review, power of attorney, "Do I have a case?") are left out. ★ marks a filled pill; the others are outlines. "Slows" marks the three pills that slow and brighten at centre.

| Row (label) | Pills |
|---|---|
| **Review** (→ left) | ★ Employment contract review (slows) · ★ Rental and lease review (slows) · ★ Terms of service review · ★ Privacy policy (DPDP) review · Contract review · Term sheet review · Offer letter and ESOP review · Loan agreement review |
| **Draft** (→ right) | ★ NDA drafting · ★ Privacy policy and ToS generator · Legal notice drafting · Reply to a legal notice · Founders' agreement · Will drafting |
| **Advise** (→ left) | ★ Legal intake and triage (slows) · Startup compliance check · Deadline and limitation calculator · Consumer complaint helper |
| **Back office** (→ right) | Case law research · Judgment summaries · Due diligence red flags · Contract comparison · Hearing prep partner · Client update writer · Junior associate trainer |

**Add agent tease (key 2):** Lease review → Legal notice → Will → Moot partner.
