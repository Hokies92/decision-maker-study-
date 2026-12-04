# Analysis lab 2026-12-03: what each finding means

Written for Scott's review, 2026-12-03. Everything here is interpretation, tagged **INFERRED**. Each number is copied from the run's data files or from `04_analytics_library/outputs/T01/gate_profile.csv`, and `scripts/check_interpretation.py` checks that every number in this file appears there.

## How to read this

Each finding has five parts:

- **What it shows:** the facts, with no interpretation.
- **What it means:** the plain reading.
- **So what:** how it bears on the goal, which is to help vendors see that they look at customers from the wrong side, and that a few changes would set them apart.
- **Conclusions C1–C3:** three statements you can accept or reject one by one. Each one says what accepting it would commit us to.
- **Limits:** what the finding cannot carry.

To give a verdict, comment on PR #67 with one line per conclusion:

```
accept L20261203-01.C1
reject L20261203-01.C3 — <reason>
```

A conclusion you accept becomes a working claim that later runs test from other vantage points. It does not become a published finding. That still takes a phase step.

---

## L20261203-01 · Why decision-makers take a meeting (Q7, Access)

**What it shows.** Of the 319 respondents, 63% take a meeting because "I was already actively looking for the product that the vendor provides." That is the most-cited reason, and it ranks first in all 7 groups shown (all respondents, IT and business decision-makers, and the four levels). The vendor addressing "a business problem that I currently have" is second at 57%, and "an IT problem that I currently have" is third at 44%. "I had a compelling conversation with the sales person who scheduled the meeting" ranks last of seven at 19%.

**What it means.** A meeting is granted on the decision-maker's clock. It happens when they are already moving, or when the vendor turns up with a problem they have right now. The salesperson's skill at getting the meeting is the least-cited reason.

**So what.** Vendors measure Access by their own activity: calls, cadences, "meetings set." The customer side says the meeting depends on the customer's timing and current problem, which the vendor does not control and mostly does not track. A vendor that watched for those two things would stand apart without adding effort.

- **L20261203-01.C1** Timing beats persuasion at Access. Decision-makers say the meeting happens because they were already looking, more than because of anything the salesperson said. *Accepting means:* we treat "the customer's moment" as the main driver at the Access gate.
- **L20261203-01.C2** When the vendor does earn the meeting, it earns it by naming a problem the decision-maker has now (57% business, 44% IT), not by the quality of the call (19%). *Accepting means:* relevance to a current problem is the vendor-controlled lever that counts at Access.
- **L20261203-01.C3** The vendor's yardsticks for prospecting ("meeting set", "qualified lead") measure the vendor's effort, not what decision-makers say moves them. *Accepting means:* we may cite this as an example of an inside-out metric.

**Limits.** People could choose several reasons, so the shares overlap and do not add to 100%. Labelling each reason as "the decision-maker's state" or "the salesperson's action" is my reading of the wording. The data cannot show which came first, the need or the vendor.

---

## L20261203-02 · The same material, judged both ways (Q12, Vision)

**What it shows.** In the same question, asked of the same people:

- 62% agree "Much of the material is useless."
- 55% agree "The materials provided are relevant and useful to me."

The two shares add up to more than 100%, so at least 16% of respondents must agree with both statements. The same is true in 38 of 39 groups. For context, from the same question: 75% agree "Vendors give me too much material to sort through", and 51% agree "The information is what I was looking for at that point in time."

**What it means.** Decision-makers do not hold one opinion about vendor material. They hold two at once: some of it helps, and much of it is noise they have to sort through. The problem is volume and fit, not whether material exists.

**So what.** A vendor that asks "is our content useful?" gets a yes from about half and never hears the other half of the same answer. This is the study working as designed: asking the same thing two ways exposes the perspective the vendor cannot see from inside.

- **L20261203-02.C1** Decision-makers hold two views of vendor material at the same time ("useful" and "useless"). That is not a contradiction to resolve; it describes their experience. *Accepting means:* we stop asking whether material is good or bad, and start asking how much of it the customer has to sort through.
- **L20261203-02.C2** The cost to the customer is the sorting work, not the material itself: three in four say they get too much. *Accepting means:* "less, better-timed material" counts as a candidate for the few changes that would set a vendor apart.
- **L20261203-02.C3** A vendor's own content metrics (downloads, usage, ratings) would show the "useful" face only. *Accepting means:* we use this as an example of a question form that hides the customer's view.

**Limits.** 16% is a minimum. The true number who agree with both cannot be known without each person's answers, which the source does not hold. Groups from different dimensions share people.

---

## L20261203-03 · The demo as the heart of the meeting (Q11, Agree)

**What it shows.** Asked what makes a meeting with a salesperson valuable, 16% choose "The presentation or demo was compelling." The other meeting qualities in this run were chosen by 34% to 61%. The highest are "clearly shows they understand my business issues" at 61% and "helps me think about how to solve a business problem" at 54%. No group tested comes close to valuing the demo highly: the highest plausible value in any group is 26%. IT and business decision-makers do not clearly differ (P = 0.91), and neither do North America and Europe (P = 0.81).

**What it means.** The part of the meeting vendors invest in most is the part decision-makers value least. That holds in every group tested.

**So what.** This is a clear "knows for sure that just ain't so." The fix is cheap: lead with the customer's problem and keep the demo for when it is asked for.

- **L20261203-03.C1** Few decision-makers count a compelling demo as what makes a meeting valuable. It is the least-chosen of the meeting qualities in this run. *Accepting means:* we treat "the demo is the point of the meeting" as a vendor belief the data contradict.
- **L20261203-03.C2** No audience among those tested values the demo highly, whether IT or business, North America or Europe. *Accepting means:* "our technical customers want the demo" is not supported, within the groups tested.
- **L20261203-03.C3** Showing understanding of the customer's business issues is valued by almost four times as many decision-makers as the demo. Reordering the meeting around that costs the vendor little. *Accepting means:* reordering the meeting counts as a candidate for the few changes that set a vendor apart.

**Limits.** Only four groups were tested (function and region), not level or industry. This shows what makes a meeting valuable. It does not show how decision-makers react to demos they asked for.

---

## L20261203-04 · Losing the deal inside one's own company (Q15, Vision)

**What it shows.** Of decision-makers who were interested and then did not buy, 24% say "I struggled to get others on board internally." By level: C-level 21%, Vice president 5%, Director 28%, Manager 28%. The planned test of C-level against Manager finds no difference (p = 0.36), but the range of plausible differences is wide (−21.5 to +8.5 points). The Vice president figure (2 of 42) was not a planned test.

**What it means.** About a quarter of lost interest dies inside the customer's company. That is not only a junior problem: senior decision-makers report it about as often as managers.

**So what.** Vendors assume that once they reach a senior champion, the inside of the company takes care of itself. The data do not support that. The work of carrying the purchase internally sits with the decision-maker at every level, and it happens where the vendor cannot see it.

- **L20261203-04.C1** About one in four "lost after interest" cases fails because the decision-maker could not bring others along. *Accepting means:* internal selling is named as a loss reason on the customer's side of the gate.
- **L20261203-04.C2** Seniority does not remove that burden. C-level and managers report it at similar rates, though the margin of uncertainty is wide. *Accepting means:* we stop presenting "get to the top" as a solution to internal resistance, while noting this rests on one test.
- **L20261203-04.C3** The low Vice president figure is a lead to test, not a finding. *Accepting means:* the next run plans a corrected test of all levels and reasons, and nobody quotes the 5% until then.

**Limits.** Q15 allows several reasons, and choosing another vendor (47%) is cited more often. The levels are self-reported titles, and the shares are group-level only.

---

## L20261203-05 · Is there an "average customer" on the business case? (Q17, Vision)

**What it shows.** Only 10% of respondents call building a business case "Very easy, we do it all the time." The run measured how far each of 39 groups sits from all respondents on this question. 11 of the 39 are further away than sampling alone would usually put a random group, which is fewer than the about 42% chance would give. The furthest are Utilities and Telecommunications (29 people) and companies selling only to businesses (44 people). IT and business decision-makers sit almost exactly on the average.

**What it means.** The difficulty of building a business case is a shared condition, not a trait of one segment.

**So what.** Vendors build segment-specific business-case tools on the assumption that each segment struggles differently. On this question, decision-makers struggle in much the same way across industry, size, level, function and region. One well-designed form of help would serve nearly everyone.

- **L20261203-05.C1** Building the business case is hard for almost every group of decision-makers in much the same way. *Accepting means:* we describe the case problem as universal, not segment-specific.
- **L20261203-05.C2** Tailoring business-case support by industry, size or level would solve a difference the data do not show. *Accepting means:* "one approach to the case, done well" counts as a candidate change.
- **L20261203-05.C3** Utilities and Telecommunications, and companies that sell only to businesses, are the two groups most worth a second look. They are leads only: small and within chance. *Accepting means:* a later run tests them on other Vision and Case items.

**Limits.** This measures distance, not a test. The chance reference is an approximation. Groups from different dimensions share people.

---

## L20261203-06 · How often is the meeting worth it? (Q9, Agree)

**What it shows.** 16% of decision-makers say meetings with salespeople are "Frequently" valuable and live up to expectations. Once sampling noise is removed, the differences between groups disappear for company revenue, company size, contact frequency and industry. Some spread remains by level (10% to 26% raw, 13% to 22% after pooling). The widest spread is by headquarters country: France 35%, Germany 19%, United States 14%, United Kingdom 4%.

**What it means.** About one decision-maker in six frequently gets a meeting worth their time, and the usual vendor segments (size, industry, how often they see salespeople) do not change that. Where it does vary is by level and by country.

**So what.** Vendors assume their meetings are valuable. From the receiving end, most are not, and firmographic segmentation explains none of it. The one strong difference, headquarters country, is one vendors rarely look at for meeting quality.

- **L20261203-06.C1** Only about one in six decision-makers frequently find meetings with salespeople worth it. *Accepting means:* "our meetings are valuable to customers" is treated as a vendor belief the data contradict.
- **L20261203-06.C2** Company size, revenue, industry and contact frequency do not explain who finds meetings valuable. *Accepting means:* firmographic segmentation is the wrong lens for meeting quality.
- **L20261203-06.C3** Headquarters country shows the largest real difference (UK 4% against France 35%). This is a strong lead for a planned test. *Accepting means:* country becomes a line of demarcation that later runs test on other items. It is not yet a finding (pattern PT07, candidate).

**Limits.** The country groups are 54 people each, except the United States at 150. "Country" is where the company is headquartered, not where the decision-maker sits. The pooling uses an approximation, and its spread estimate from 3 to 6 groups is imprecise.

---

## L20261203-07 · What travels together in good and bad accounts (Q22–Q25, written)

**What it shows.** In written accounts of their best sales teams and relationships, decision-makers name 2.11 behaviours per answer on average. The most connected are "Knows my business", "Responsive" and "Solves my problem." In accounts of their worst, they name 1.75 per answer. The most connected is the absence of "Puts my needs before their sale", followed by "Knows my business" and "Flexible." The two networks share a quarter of their links (overlap 0.25).

**What it means.** Good relationships are remembered as a bundle, with knowing the business at the centre. Bad ones are remembered for one thing: the salesperson put the sale first.

**So what.** Vendors tend to treat "worst" as "less of the best." In the customers' own words they are different things. Avoiding the worst outcome is its own discipline, and it is cheap: do not put your sale ahead of their needs.

- **L20261203-07.C1** In decision-makers' own words, the best relationships centre on the salesperson knowing their business, with responsiveness and solving the problem close behind. *Accepting means:* "knows my business" is our reference point for what good looks like from the receiving end.
- **L20261203-07.C2** The worst relationships centre on one failure: the salesperson putting the sale before the decision-maker's needs. *Accepting means:* "puts the sale first" is the named failure we carry into later runs.
- **L20261203-07.C3** Good and bad are not mirror images: most links appear on only one side. *Accepting means:* we describe avoiding the worst as a separate practice from doing the best.

**Limits.** These are written answers: colour and complement to the survey, not a test of it. The codes are Claude's (INFERRED), with checked reliability (alpha 0.87). One answer can mention several companies.

---

## L20261203-08 · One customer or many, question by question (all gates)

**What it shows.** In 90 comparisons (10 questions × 9 ways of grouping decision-makers), the groups put the items of each question in a significantly similar order in 79. The typical agreement is high (median W = 0.84, where 1 is an identical order). It is highest for how they respond to contact methods (Q3, 0.99). It is lowest for what shapes a vision into a plan (Q19, 0.59), but those items are all rated almost equally important, so their order is fragile rather than disputed. Among questions with clearly separated items, vendor material (Q12) shows the least agreement (0.71).

**What it means.** Decision-makers across levels, company sizes, countries and industries rank what matters in nearly the same order at every gate, from Target to Case.

**So what.** Vendors build personas that assume each segment wants different things in a different order. On priorities, the receiving end looks like one customer far more than many. A vendor could build to the shared order and adjust by exception, which is simpler and closer to the customer's view.

- **L20261203-08.C1** Across level, size, country, industry and contact frequency, decision-makers agree on what comes first at each gate. *Accepting means:* "the customer" can be described with one priority order per gate, with groups as variations.
- **L20261203-08.C2** Persona-based selling overstates how much priorities differ. *Accepting means:* we may say the data do not support different priority orders by segment, while noting that groups can still differ in how strongly they hold the same order.
- **L20261203-08.C3** Vendor material is the topic where decision-makers agree least. That fits the two-faced reading in L20261203-02. *Accepting means:* material becomes a thread for later runs.

**Limits.** W compares order, not level: two groups can agree on order and still differ in how much. Each dimension has only 3 to 6 groups. This is a new method (LM01), not yet in the register.

---

## L20261203-09 · One concept, five vantages (joint display)

**What it shows.** Side by side, with no subtraction:

| Concept | Valued | Frequently received | Named in best accounts | Named in worst accounts |
|---|---|---|---|---|
| Knows my business | 63% call it a differentiator | 24% | 70 | 31 |
| Understands my business issues | 61% | 22% | not summarised here | not summarised here |
| The pitch | 16% | not computed | 9 | 52 |
| Equipped to make the case | 86% | 29% did most or all of the case themselves | 5 | 2 |

The vendor's single term for the first three concepts is "account research; call prep."

**What it means.** What decision-makers value most in a meeting (being known and understood) is what they report receiving least often. The pitch is the reverse: little valued, and prominent in bad accounts. The business case is the most valued of all and almost absent from people's stories, because it happens inside their own company.

**So what.** This is the clearest view of the inverted perspective. The vendor thinks it does discovery ("account research; call prep"). The customer reports rarely seeing the result. The difference between valued and received is the signal the study was designed to capture.

- **L20261203-09.C1** For the "knows me" concepts, decision-makers value something they rarely receive: knowing their business is valued by 63% and frequently received by 24%. *Accepting means:* this gap in direction (valued high, received low) is a core finding to carry forward. It is shown side by side, never as a subtracted gap.
- **L20261203-09.C2** Vendors use one internal activity word for three things decision-makers distinguish: their business, their issues and their role. *Accepting means:* we use this as an example of vendor vocabulary flattening the customer's view. The link between the lexicon and these concepts is INFERRED.
- **L20261203-09.C3** The business case is the most valued support (86%) and the least visible in written accounts, because it is done off-stage, inside the customer's company. *Accepting means:* "help me build the case inside my company" is a candidate for the few changes that set a vendor apart.

**Limits.** The links between survey items and written codes are INFERRED. Survey percentages and counts of written answers are different units and are never compared. "The information was right for the moment" does not follow this pattern (49% valued, 51% received), so the direction is not universal.

---

## L20261203-10 · Which patterns hold from more than one angle

**What it shows.** Seven candidate patterns were coded against 13 outputs from today's run and the earlier S10 run. Three are emerging:

- **PT01:** the meeting is organised around the vendor. Six outputs agree.
- **PT02:** across level, function, size, industry and contact frequency, the experience is shared. Five agree.
- **PT03:** vendor material is accepted and found wanting at once. Two agree.

The best of the four candidates is PT07: headquarters country is where the experience splits. One output agrees, one partly agrees, and one points the other way.

**What it means.** Two simple statements survive several angles. What happens in the room serves the vendor, and the customer's experience is broadly the same whoever they are.

**So what.** Together they make the headline argument: vendors segment customers who are largely alike, while the thing that would actually differ, putting the customer's business at the centre of the meeting, goes undone.

- **L20261203-10.C1** PT01 is the strongest pattern of the run: from four structured angles (preparation, agenda, the reason the meeting happens, what makes it valuable), the meeting centres on the vendor. *Accepting means:* PT01 becomes a working claim that later runs try to break.
- **L20261203-10.C2** PT02 and PT07 belong together. The experience is shared across the usual vendor segments, with headquarters country as the one line that may split it. *Accepting means:* later runs test country on other gates before anything is said about it.
- **L20261203-10.C3** A correction to my own method. Today's coding counted written answers as confirming evidence for PT01. Under the Project's instruction that written answers are colour and complement, not a second test, they should be marked "illustrates", not "agrees." PT01, PT02 and PT03 stay emerging on structured evidence alone. *Accepting means:* from the next run, written outputs illustrate structured patterns and do not vote on them.

**Limits.** The pattern statements and the thresholds in each coding rule are mine (INFERRED). None of today's outputs has your verdict yet.
