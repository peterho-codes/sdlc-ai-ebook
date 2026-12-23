# 2. Process Models: Waterfall, V, Agile

Every engineering team runs a development process — whether it chose one or not. On an ordinary Tuesday, some habit decides who settles a scope dispute, how long a pull request sits waiting, when code hits `main`, and what happens after a customer finds a bug. Teams that never choose a process deliberately still have one: an undocumented tangle shaped by whoever shouted loudest during the last outage.

Chapter 1 framed software engineering around three pressures (teams, changing requirements, and scale) compounded by intrinsic complexity and inevitable defects. A **process** is your team's standing answer to all of them. Copying ceremonies blindly (two-week sprints for a fixed hardware interface, or a 90-page specification for an unproven product) wastes that leverage. This chapter compares the core models — waterfall, the V-model, Scrum, agile engineering practices, and continuous flow — so you can choose deliberately for your risk profile.

---

## 2.1 Processes and Values Guide Development

### 2.1.1 What Is a Process?

A **software development process** is a repeatable way of organising the activities that turn an idea into maintained software: understanding what to build, designing it, implementing it, verifying it, releasing it, and changing it. Every model covers those same activities. They differ in *order*, *batch size*, and how often you revisit them.

Separate two concepts teams often blur:

- A **process model** is the abstract shape — for instance, *"deliver working increments in two-week cycles"* or *"freeze requirements before coding."*
- A **process** is what your team actually lives — that model plus local rules for bug triage, review latency, merge gates, and releases.

> **Principle:** A good process makes the *right thing* the *easy thing*. If your workflow only works when everyone stays heroic, you do not have a process — you have a wish.

A shared process stops the team from re-litigating recurring decisions every week and encodes its **feedback loops** — the points where reality tells you that you were wrong. The biggest difference between strong processes and weak ones is **how early and how cheaply they expose mistakes**.

### 2.1.2 Two Cultures: Plan versus Grow

Underneath the terminology sit two competing philosophies.

The **plan-driven** culture treats software like civil construction. You specify the system in detail *before* building it: freeze requirements, sign off an architecture, then execute the blueprint. Correctness means *"conforms to the specification."* It prizes predictability, traceability, and up-front analysis, and excels when requirements are settled, regulatory audits are strict, and field failures are costly — avionics, payment-clearing rails, medical devices.

The **grow-it** culture treats software like an evolving system. You ship a small working slice, put it in front of users, and reshape it through rapid, small changes. Requirements are *discovered* through real usage rather than assumed away in advance. Correctness means *"solves a real user problem and stays cheap to change."* It thrives when problems are ambiguous, markets shift, and a two-week wrong turn is cheap.

Neither culture wins everywhere. Most strong organisations run **hybrids**: short iterative delivery wrapped in just enough up-front architecture, contracts, and compliance evidence for their domain. Seeing *where* plan-driven models break is the fastest route to understanding *why* agile practices exist.

### 2.1.3 Unix Culture and Agile Values

Procedures break down whenever an unusual problem arrives. Values tell you which trade-off to make when the handbook runs out.

The **Unix philosophy**, distilled from 1970s Unix engineering, treats decomposition and early iteration as default instincts:[^1] build small components that do one thing well, compose them through narrow interfaces, get a working prototype running early so reality corrects you, and favour clarity over cleverness. Every maxim maps cleanly to smaller batches and faster integration.

The **Agile Manifesto** (2001) codified the grow-it culture into four priorities. Both sides matter, but the left wins when they conflict:[^2]

- **Individuals and interactions** over processes and tools.
- **Working software** over comprehensive documentation.
- **Customer collaboration** over contract negotiation.
- **Responding to change** over following a plan.

Read this as a tie-breaker, not permission to skip design or documentation. When a specification and running software disagree, trust the running software and fix the gap. When a ticket thread stalls, talk for five minutes. The manifesto's twelve principles reinforce the same habits: deliver working software frequently, welcome late changes where they add real value, keep a sustainable pace, and reflect regularly.[^3]

> **Principle:** Values outrank rituals. A team that attends every Scrum meeting while ignoring *"responding to change"* misses the point worse than a team keeping tight feedback loops with lighter ceremony.

### 2.1.4 Choosing Deliberately

Ask five diagnostic questions before adopting (or defending) any process:

1. **How well is the problem understood?** Ambiguity rewards short learning loops; well-known patterns tolerate more up-front planning.
2. **How likely and costly is change?** Volatile needs favour small reversible bets; frozen external protocols favour firmer up-front design.
3. **What does a mistake cost?** An event waitlist page and a settlement ledger warrant different verification budgets.
4. **How big and distributed is the team?** Five co-located engineers lean on conversation; forty across four time zones need explicit contracts and written decisions.
5. **What does the customer or regulator allow?** Fixed-price tenders and statutory audits demand phase evidence; product teams can optimise directly for learning speed.

---

## 2.2 Structuring Teamwork: The Scrum Framework

### 2.2.1 The Sprint Loop

**Scrum** is a lightweight scaffold for agile teamwork. It says *nothing* about how to design modules, write tests, or deploy services. It organises **time, priority, and feedback**; engineering practices (Section 2.3 and Chapters 6–8) keep the code healthy underneath.

Its heartbeat is the **sprint**: a fixed 1–4 week iteration producing a potentially shippable **Increment**.[^4]

```text
Product Backlog --(Planning)--> Sprint Backlog --> Sprint (1-4 wks) <--> Daily Scrum
                                                         |
                                       +-----------------+-----------------+
                                       v                                   v
                                Sprint Review                     Sprint Retrospective
                              (updates backlog)                   (improves process)
```

Every turn forces real software in front of stakeholders before months of sunk effort accumulate.

### 2.2.2 Three Accountabilities

The 2020 *Scrum Guide* defines three **accountabilities** — replacing the older word "roles" to emphasise shared responsibility over job titles:[^4][^5]

- **Product Owner** — owns *what* and *why*. Represents stakeholders, maintains the ordered backlog, and breaks priority ties so the team hears one coherent voice on value.
- **Developers** — everyone building the increment (engineers, testers, designers, analysts). They own *how* and are **self-managing**: outsiders do not assign individual tasks. The team commits collectively to a goal.
- **Scrum Master** — owns *the process*. Not a manager pushing tickets across columns, but a coach removing impediments such as flaky environments or slow external approvals. Good Scrum Masters make themselves less necessary over time.

> **Pitfall:** Once a manager or Scrum Master starts assigning individual tasks and tracking personal output, self-management dies. You keep the meeting overhead and lose the collective ownership.

### 2.2.3 Four Events

Each Scrum event is a feedback loop; drop the feedback and only calendar noise remains.

- **Sprint Planning** opens the sprint. The team and Product Owner agree on a **Sprint Goal** and pull achievable backlog items into an initial plan.
- **Daily Scrum** is a 15-minute sync for Developers to inspect progress towards the Sprint Goal and re-plan the next day.[^4] It is **not** a management status report. Replace *"what I did yesterday"* theatre with *"are we on track for the goal, and what blocks us?"*
- **Sprint Review** closes the *product* loop. Demonstrate working software (never slides) to stakeholders and fold their feedback into the backlog.
- **Sprint Retrospective** closes the *process* loop. Inspect how the team worked and pick one or two concrete improvements for the next sprint. Skipping retrospectives forfeits compounding improvement.

### 2.2.4 Three Artefacts and Their Commitments

Each Scrum **artefact** carries an explicit **commitment** that keeps it honest:[^4]

1. **Product Backlog** *(Product Goal)* — the single ordered list of features, fixes, and technical work. Never finished; always evolving.
2. **Sprint Backlog** *(Sprint Goal)* — the subset chosen for the current sprint plus the Developers' live plan. (Teams tracking named versions often keep an informal **release backlog** in between.)
3. **Increment** *(Definition of Done)* — completed backlog items integrated into working software. The **Definition of Done** states explicitly what "finished" means: reviewed, linted, type-checked, tested, documented, and merged to `main`.

> **Principle:** Code compiling on one laptop is not done. A weak Definition of Done piles up *"mostly finished"* work that blows up right before release.

Without strong engineering habits, Scrum produces increments that pass Friday's demo and rot a month later. Section 2.3 supplies the missing discipline.

---

## 2.3 Agile Engineering Discipline: Stories and TDD

Where Scrum sets team *cadence*, **Extreme Programming (XP)** prescribes *engineering discipline*: turn proven habits (testing, review, simple design, integration) up until they run continuously.[^6] Two XP practices pay off immediately even if you ignore the rest: **user stories** and **test-driven development (TDD)**.

### 2.3.1 User Stories: Promises to Converse

A **user story** states a requirement from the beneficiary's perspective:

> *As a `<role>`, I want `<capability>`, so that `<benefit>`.*

In this book's running example (the Event Sign-up & Waitlist Service) a story might read:

> *As an event organiser, I want cancelled seats to promote the next eligible waitlisted attendee automatically, so that sessions stay full without manual spreadsheet work.*

A story is **not** a complete specification. As Alistair Cockburn put it, the card is a *"promise for a conversation"* — Ron Jeffries' **Card, Conversation, Confirmation** pattern.[^7] The card anchors discussion; **confirmation** arrives as concrete acceptance criteria and automated tests that settle edge cases before coding starts.

Strong stories follow Bill Wake's **INVEST** criteria — Independent, Negotiable, Valuable, Estimable, Small, and Testable (unpacked in Chapter 3 alongside use cases, MoSCoW, and non-functional requirements).[^8] Pay closest attention to *Testable*: if you cannot explain how to test a story, you do not understand it yet.

### 2.3.2 Test-Driven Development (TDD)

TDD turns testing from a late inspection phase into a design and feedback loop measured in **minutes**.[^9] Run **red–green–refactor**:

```text
Red (failing test) --> Green (minimal code) --> Refactor (clean up, keep green)
        ^                                                      |
        +------------------------------------------------------+
```

Suppose our Event Sign-up & Waitlist Service needs a helper to reject overlapping room sessions.

**Red** — write failing `pytest` tests first and watch them fail *for the expected reason*:

```python
def test_overlapping_sessions_conflict() -> None:
    assert slots_overlap(("09:00", "09:30"), ("09:15", "09:45"))


def test_back_to_back_sessions_do_not_conflict() -> None:
    assert not slots_overlap(("09:00", "09:30"), ("09:30", "10:00"))
```

Both fail immediately with `NameError: name 'slots_overlap' is not defined`. That confirms the runner executed them, the failure matches the missing rule, and the assertions distinguish broken from working code.

**Green** — write the least code that passes:

```python
def slots_overlap(a: tuple[str, str], b: tuple[str, str]) -> bool:
    return a[0] < b[1] and b[0] < a[1]
```

**Refactor** — tighten naming or add input validation (for example, rejecting invalid ranges where `start >= end`) while keeping every test green.

TDD delivers three durable benefits:

1. **Honest tests:** Tests written *first* cannot quietly bend to match buggy code you already wrote.
2. **A regression net:** Automated suites make refactoring and **continuous integration** (merging to `main` daily behind automated checks; Chapter 8) safe.[^10]
3. **Cleaner interfaces:** Calling a function before implementing it exposes awkward signatures while edits take seconds.

Remember one rule (revisited in Chapter 7): **never trust a test you have never seen fail, and never trust a failure you have not understood.**

---

## 2.4 Waterfall and the Cost of Late Discovery

The **waterfall** model runs one sequential pass (requirements → design → implementation → verification → maintenance) signing off each phase before starting the next. Note the historical irony: Winston Royce's 1970 paper presented that strict sequence *specifically to warn that it was risky*, urging prototypes, reviews, and iteration.[^11] Too many teams kept the tidy diagram and dropped the warning.

Waterfall is easy to explain, schedule, and put in a fixed-price contract. When requirements are stable and well understood, a phased flow works. For most software, however, it hides trouble until fixing it costs the most.

### 2.4.1 Big-Bang Integration

Because components are built separately and tested as a whole near the end, waterfall produces **big-bang integration**: months of isolated work colliding at once.

Two failures hit together. First, mismatched assumptions surface simultaneously — Service A emits UTC while Service B assumes local time; Module C expects sorted rows that Module D never promised, making root-cause debugging brutal. Second, requirements mistakes from month one surface in month ten, after schemas, APIs, and UI flows rest on top of them.

A waterfall schedule can look "green" right until integration week because **risk was deferred, not retired**. Continuous integration and testing reverse that geometry: merge small slices daily so at most one small mismatch appears at a time.

### 2.4.2 The Cost-of-Change Curve

Barry Boehm's empirical studies (and later summaries with Victor Basili) show why late discovery hurts so badly: each downstream phase builds work atop earlier decisions.[^12]

| Phase where defect is found | Illustrative relative cost | Primary rework driver |
|---|---:|---|
| Requirements | 1× | Edit text or diagram before code exists |
| Design | 5× | Rework interfaces, schemas, and dependent designs |
| Implementation | 10× | Rewrite affected modules and unit tests |
| System / Integration Testing | 20× | Debug interacting parts under schedule crunch |
| After Release | 100× | Patch production, migrate live data, handle incidents |

Automated tests, feature flags, and fast deploys flatten the extreme tail, so treat exact multipliers as directional rather than fixed laws. Even so, the upward *shape* holds: delaying discovery fights software economics. Agile delivery simply slides discovery leftward while fixes stay cheap.

### 2.4.3 Blunting Waterfall Risk

When fixed-scope tenders, hardware launches, or regulated phase gates force waterfall milestones, reduce the blast radius deliberately:

- **Prototype the riskiest unknown first** before freezing the design.
- **Inspect rigorously at phase boundaries** (Chapter 7) because late testing will not rescue missed early assumptions.
- **Integrate incrementally inside phases**, wiring components weekly instead of waiting for month ten.
- **Split one huge pass into short staged releases.**

Notice the tell: every practical mitigation pulls waterfall *towards* iteration.

---

## 2.5 The V-Model: Pairing Design with Verification

The **V-model** improves waterfall by making testing a first-class partner of design. The left arm decomposes broad intent into module detail; the right arm integrates and verifies back up to the whole system:

```text
Requirements        <------------------------------>  Acceptance Testing
    \                                                      ^
     Architecture / High-level Design  <--------->  System Testing
         \                                             ^
          Detailed / Module Design  <------->  Integration Testing
              \                                   ^
               Implementation  <--------->  Unit Testing
```

Every horizontal arrow expresses the model's core rule: **plan each verification check alongside the design decision it validates**, never as an afterthought.

| Left arm (design artefact) | Right arm (verification level) | Core question answered |
|---|---|---|
| Implementation (functions, classes) | **Unit testing** | *Does this piece honour its local contract in isolation?* |
| Detailed / module design | **Integration testing** | *Do these modules, adapters, and databases fit together?* |
| Architecture / high-level design | **System testing** | *Does the deployed system meet functional and non-functional requirements?* |
| Requirements / user needs | **Acceptance testing** | *Did we build the right system for actual users?* |

Keep the top two rows distinct: passing **system tests** proves you *built the system right* (matches the specification); passing **acceptance tests** proves you *built the right system* (solves the user's real problem).

Although the V-model's calendar inherits sequential risk if run strictly, its **verification ladder** is timeless. Mature agile teams run all four levels continuously — unit tests while coding, integration tests on every pull request, system tests in staging/CI, and acceptance checks on every increment. In banking cores, automotive, rail, and medical engineering, explicit traceability across those pairs remains essential.

---

## 2.6 Which Model When

One lightweight sibling completes the comparison: **Kanban / continuous flow**. Instead of fixed sprints, work moves across visible columns (*Ready → Building → Review → Done*) capped by **work-in-progress (WIP) limits** so the team finishes work before starting more. Items pull in as capacity opens and ship continuously. Platform, operations, incident triage, and mature SaaS maintenance teams often prefer flow because urgent work rarely waits politely for the next sprint boundary.

| Dimension | Waterfall | V-Model | Scrum | Kanban / Flow |
|---|---|---|---|---|
| **Requirement stability** | Very high; scope credibly frozen up front | High; specs and interface contracts rarely churn | Low to medium; evolves via stakeholder feedback | Variable; absorbs changing arrivals smoothly |
| **Regulatory / high-assurance needs** | Moderate to high — strong document gates, weaker test traceability | **Very high** — explicit traceability from every design level to test evidence | Moderate — needs Definition of Done, audit logs, and release gates | Low to moderate — depends on automated CI evidence and PR controls |
| **Release cadence** | Rare (months to years); single big delivery | Staged or infrequent (quarters to years); milestone-gated | Regular time-boxes (1–4 weeks); potentially shippable each sprint | Continuous (daily or on-demand) per completed item |
| **Feedback speed** | Very slow — months before integrated user validation | Slow to moderate — level checks exist, user validation often late | Fast — stakeholder feedback each sprint; internal feedback daily | **Fastest** — per-item feedback and instant reprioritisation |
| **Primary failure mode** | Big-bang integration and brutal late rework | Heavy paperwork and slow change if the spec is wrong | Ceremony theatre (*"Scrumfall"*) or rotting code without XP habits | Scope drift, weak milestones, or neglected architectural work |
| **Best-fit context** | Fixed-scope contracts with settled specs, hardware-coupled firmware drops | **Financial / safety-critical** systems (payments clearing, avionics, rail, medical) needing formal auditability | **Product discovery**, greenfield SaaS, cross-functional teams balancing exploration and regular demos | **Live ops, SRE/platform, bug/incident triage, continuous-delivery SaaS** with mature CI |

Most real teams run **hybrids**. A regulated payments team pairs V-model verification traceability for ledger invariants with Scrum sprints for feature coordination and Kanban flow for production incidents. A consumer SaaS team uses Scrum during discovery, then shifts into Kanban once maintenance dominates. Always ask one blunt question: *which risk are we paying to retire early?*

---

## 2.7 Try This

Spend 15–20 minutes applying this chapter to one service you maintain:

1. **Map your *actual* process in five lines.** Write what really happens between a request arriving and running code reaching a user, not what the wiki claims. Measure that gap in days; if it spans weeks, you found your biggest bottleneck.
2. **Audit your Definition of Done.** List every gate required before work moves to "Done" (review, `ruff`, `mypy`, tests, migration check, docs). Automate whichever item gets skipped most under deadline pressure.
3. **Run one strict red–green–refactor slice.** On your next small ticket, write the failing test *first*, verify it fails for the exact missing behaviour, write minimal code to pass, then refactor with tests green.
4. **Fill a V-Model grid for your riskiest flow.** List unit tests, integration tests, system checks (latency, auth, security), and acceptance criteria. Whichever row is blank hides your next production incident.

> **Agent Bridge:** Tight feedback loops and V-Model verification pairs matter even more once coding agents enter your repository. An agent amplifies whatever process wraps it: inside a waterfall workflow with vague tickets and late manual review, it only accelerates the pile-up of unchecked code and big-bang rework. Inside a short loop backed by explicit story confirmations, fast TDD checks, and all four V-Model levels (unit, integration, system, acceptance), the loop itself catches hallucinations and broken assumptions in seconds instead of weeks. Part III builds directly on these mechanics, turning the V-model's right arm into automated harness gates and generator–evaluator loops (Chapter 11) across the five operational loops of the agentic SDLC (Chapter 12).

---

### Sources

[^1]: M. D. McIlroy's Unix maxims (1978), in Eric S. Raymond, *The Art of Unix Programming*, ch. 1 (2003).
[^2]: Kent Beck et al., *Manifesto for Agile Software Development* (2001).
[^3]: *Principles behind the Agile Manifesto* (2001).
[^4]: Ken Schwaber and Jeff Sutherland, *The Scrum Guide* (2020).
[^5]: Ken Schwaber and Jeff Sutherland, *Scrum Guide Revisions* (2020).
[^6]: Kent Beck with Cynthia Andres, *Extreme Programming Explained: Embrace Change*, 2nd ed. (2004).
[^7]: Ron Jeffries, *Essential XP: Card, Conversation, Confirmation* (2001); *"promise for a conversation"* attributed to Alistair Cockburn.
[^8]: Bill Wake, *INVEST in Good Stories, and SMART Tasks* (2003).
[^9]: Kent Beck, *Test-Driven Development: By Example* (2002).
[^10]: Martin Fowler, *Continuous Integration* (2024 revision).
[^11]: Winston W. Royce, *Managing the Development of Large Software Systems*, IEEE WESCON (1970).
[^12]: Barry W. Boehm and Victor R. Basili, *Software Defect Reduction Top 10 List*, IEEE Computer 34(1) (2001), summarising Barry W. Boehm, *Software Engineering Economics* (Prentice-Hall, 1981).
