# 1. Why Software Engineering

A twenty-minute change can take three days to unwind. On Tuesday you tweak how time zones are parsed in a booking service; on Friday someone spots reminders firing an hour early for half your users. Nobody remembers which helper assumed UTC, the original author left months ago, and tests stayed green because they checked only happy paths. That Tuesday-to-Friday gap is not a syntax bug — the code compiled and passed review. It is a failure of software engineering.

Writing a program that works once on your laptop is programming. **Software engineering** is what you need when other people depend on that program: when it must keep running next year, survive five developers changing it, handle unexpected inputs, and stay legible once no single person holds the whole codebase in their head. This book bridges that gap — first across the traditional software development lifecycle (Part I), then as those same artefacts become executable context for coding agents (Parts II and III).

---

## 1.1 What Software Engineering Actually Solves

> **Definition.** Software engineering is the disciplined application of principles, methods, and tools to build and evolve software that is useful, reliable enough, and economical to change — by a **team**, under **changing requirements**, at a **scale** that defeats ad-hoc effort.

Three pressures drive every practice that follows:

- **Team.** Commercial software is a group effort. Coordination, shared vocabulary, and explicit boundaries are core engineering problems, not management overhead. That is why process (Chapter 2) and version control (Chapter 8) matter as much as algorithms and data structures.
- **Changing requirements.** Users discover what they really need only after trying early versions. Markets shift, regulations tighten, and edge cases appear in live traffic. Methods built on frozen specifications routinely fail, which is why iterative delivery and explicit requirement tracking (Chapters 2–3) replaced big-bang hand-offs.
- **Scale.** Past a few tens of thousands of lines, nobody remembers every invariant or caller. **Decomposition and architecture** (Chapters 4–6) split systems into modules small enough to read, test, and change safely in isolation.

What separates an engineer from someone who merely follows instructions is owning the **why** behind the **how**. Anyone can add a repository class or introduce an interface when told to; an engineer knows what problem it solves (coupling, testability, swappable storage), what cost it adds, and when a simpler function beats an extra layer.

### Two startups, one calendar app

Picture two early-stage teams building the same clinic-scheduling product.

**Team A** hires strong programmers and tells them to "just ship." They skip written requirements ("everyone knows how a calendar works"), defer automated tests ("we'll click through it before release"), and let architecture grow by accretion. For three months they look unbeatable: demos arrive every Friday. Then interest comes due. A time-zone fix quietly breaks reminders for two weeks, onboarding a fourth engineer takes a month because every invariant lives inside one founder's head, and every new feature risks reviving an old defect.

**Team B** spends its first fortnight talking to clinic staff, writing concise use cases and non-functional constraints, sketching module boundaries, and wiring automated checks into CI from day one. Their first demo lands a week after Team A's. By month three, the two teams look nothing alike: new hires ship safely in days, changes stay local to one module, and failing tests catch regressions before customers ever see them.

Neither team is smarter. Team B paid a small, **predictable** cost early to avoid a massive, **unpredictable** one later. Every practice in Part I exists to help your team behave like Team B, and to show honestly when a lighter touch is the smarter trade.

### Origins and empirical roots

Practitioners coined "software engineering" out of necessity, not academic tidiness. In the 1960s, Margaret Hamilton led MIT's Apollo Guidance Computer team, insisting flight software warranted the rigour and respect of the aerospace hardware around it.[^1] Minutes before Apollo 11 touched down, unexpected radar input overloaded the computer and triggered alarm codes. Because **priority scheduling** shed low-priority tasks so flight-critical work kept running, the system recovered instead of crashing, and the mission landed.[^2] A design choice made years earlier absorbed a failure mode nobody had fully scripted.

By 1968, chronic overruns and brittle mission-critical systems led the NATO Garmisch conference to name the **software crisis** and call for deliberate methods over ad-hoc heroics.[^3] Yet software proved too changeable for rigid bridge-building rules. Instead, the discipline converged on an **empirical** loop — framed sharply by Dave Farley:[^4] work in small increments, gather fast feedback, test hypotheses when uncertain, and let measured evidence settle debates. Scrum sprints, Kanban flow, and short CI loops (Chapter 2) all operationalise that iterate-measure-adjust cycle.

---

## 1.2 Software Is Intrinsically Complex

Fred Brooks separated **essential complexity** from **accidental complexity** in 1987.[^5]

- **Essential complexity** lives inside the problem: tax law, healthcare compliance, concurrent seat allocation. In our running waitlist service, preventing two attendees from claiming the final seat at the same instant is essential complexity; no framework removes it.
- **Accidental complexity** comes from our choices and shortcuts: tangled dependencies, duplicated logic, vague names, leaky abstractions, or embedding raw SQL queries directly inside HTTP route handlers.

Discipline cannot erase essential complexity, though crisp specs stop it turning vague. Engineering pays off fastest by eliminating accidental complexity through clear requirements (Chapter 3), architecture and diagrams (Chapters 4–5), design patterns (Chapter 6), and reviews (Chapter 7).

Three traits make software unusually unforgiving compared with physical engineering: it is **invisible** (you cannot walk around a codebase to spot a load-bearing wall, so you rely on diagrams), **discrete** (flipping `<` to `<=` can invert behaviour without any gradual warning), and **constantly changed** (redesigned every sprint while live traffic keeps arriving).

Our primary weapon is **decomposition** — splitting a system into parts joined by **narrow, explicit interfaces** (Chapters 4–6):

```text
[System] --> Module A <--interface--> Module B <--interface--> Module C
```

Aim for **high cohesion** (each module owns one clear job) and **low coupling** (minimal dependence on internals). When both hold, the cost of a change scales with the **change**, not the **system**.

---

## 1.3 Defects Are Inevitable

People misread specs, miss edge cases, and ship tired code. The engineering answer is **overlapping nets** that catch defects early, when fixes are cheap.

Everyday speech lumps every flaw under "bug". Splitting three stages sharpens your defences:

| Stage | Meaning | Example | Primary defence |
|---|---|---|---|
| **Mistake** | Human error in judgement | Assumes cancellations cannot follow promotion | Specs, design review (Ch 3–5) |
| **Fault** | Latent flaw in code/config | Off-by-one skips last waitlist entry | Type checks, linting, review (Ch 7) |
| **Failure** | Observable wrong behaviour | Full event returns confirmed booking | Tests, assertions, rollouts (Ch 7–8) |

A fault sleeps until an input or timing path triggers a failure. That chain explains why relying on a single gate leaves painful blind spots. Design reviews catch **mistakes** before code even exists; linters and type checkers expose **faults** across paths you never thought to run; automated tests provoke **failures** safely inside CI before paying customers hit them. Each layer covers what the others miss.

As Edsger Dijkstra noted in 1970, testing shows the **presence** of bugs, never their **absence**.[^6] It gives confidence and regression safety, not proof. Chapter 7 pairs two lenses:

- **Black-box (specification-based):** pick inputs from use cases, boundaries, and equivalence classes, ignoring internals. Catches missing logic and survives rewrites.
- **White-box (structure-based):** pick inputs from branches, loops, and error paths. Catches unreachable code and untested fallbacks.

Neither replaces the other: black-box tests prove duplicate bookings fail; white-box tests verify database-conflict retries execute cleanly.

---

## 1.4 Balancing Constraints: The Iron Triangle

Every project balances **Scope** (features, reliability, security), **Cost** (people, budget, tooling), and **Time** (deadline). You cannot lock all three independently: demand more scope on the same date and cost rises, or quality quietly erodes. Adding extra engineers late rarely buys linear speed either, because onboarding and coordination consume the very schedule you wanted to save. *"Good, fast, cheap: pick two"* persists because quality is never free.

**Agile** workflows (Chapter 2) typically fix **time and cost** and let **scope flex**, shipping top-value slices first with MoSCoW prioritisation (Chapter 3). Plan-driven projects more often fix scope and flex time. Continuous delivery (Chapter 8) turns releasing into a routine, low-risk step rather than a yearly gamble, shrinking batch sizes so feedback arrives while rework is still cheap.

> **Pitfall.** Absorbing extra scope through late nights and skipped reviews hides the trade-off instead of resolving it. You borrow against future quality and repay with interest in incidents and burnout.

---

## 1.5 How to Read This Book: Reader-Path Guide

One **Python 3.12+** running example threads through the book: the **Event Sign-up & Waitlist Service** (built in Chapters 3–8, extended with agents in Chapters 9–12, walked through in Appendix A). The structure moves from traditional foundations (Part I) through the hand-off bridge (Part II) into agentic workflows (Part III). Use this guide to calibrate depth for your role:

| Chapter | Working Developer | Business / Systems Analyst | Tech Lead |
|---|---|---|---|
| **Part I — The Traditional SDLC** | | | |
| 1. Why Software Engineering | Skim | Read deeply | Skim |
| 2. Process Models: Waterfall, V, Agile | Skim | Read deeply | Apply |
| 3. Requirements: Stories, Use Cases, Priorities | Read deeply | **Apply** | Read deeply |
| 4. System Context and Architecture Views | Read deeply | Read deeply | **Apply** |
| 5. Modelling with UML | Read deeply | Read deeply | **Apply** |
| 6. Design Patterns | **Apply** | Skim | **Apply** |
| 7. Quality: Reviews, Static Checks, Testing & Security Baseline | **Apply** | Skim | **Apply** |
| 8. Git, Delivery and Maintenance | **Apply** | Skim | Read deeply |
| **Part II — The Bridge** | | | |
| 9. Your Diagrams Are the Agent's Context | **Apply** | **Apply** | **Apply** |
| **Part III — The New SDLC** | | | |
| 10. From Vibe Coding to Agentic Engineering | Read deeply | Read deeply | **Apply** |
| 11. The Harness and the Factory Model | **Apply** | Skim | **Apply** |
| 12. The SDLC, Phase by Phase, with Agents | **Apply** | Read deeply | **Apply** |
| 13. Economics, Measurement and Where to Start | Skim | Read deeply | **Apply** |
| **Appendices** | | | |
| A. The Running Example, Built Twice | **Apply** | Skim | Read deeply |
| B. Templates | **Apply** | **Apply** | **Apply** |
| C. Further Reading | Skim | Skim | Read deeply |

*Key:* **Skim** for vocabulary · **Read deeply** for trade-offs · **Apply** on your active repo. Short on time? Read **Chapters 3, 4, 7, and 9** first.

---

## 1.6 When Discipline Fails: The Therac-25 Case Study

Software runs medical gear, payment rails, and infrastructure, so engineering shortcuts carry human stakes. Between 1985 and 1987, the **Therac-25** radiation-therapy machine delivered massive overdoses to at least six patients, killing several.[^7] Nancy Leveson and Clark Turner traced the disaster to four recurring engineering failures:

1. **Race conditions.** Control software assumed sequential operator input. When experienced technicians edited settings quickly, a timing window left the beam in an unshielded high-energy state.
2. **Removed hardware interlocks.** Earlier models used physical electromechanical interlocks as safety backstops. Therac-25 dropped them to cut cost, leaving software as a single point of failure.
3. **Unexamined legacy reuse.** Routines inherited from earlier machines assumed hardware checks that no longer existed. Reusing code outside its original assumptions turned latent faults fatal.
4. **Weak testing, cryptic errors, and dismissed reports.** Operator screens showed opaque error codes that hid overdoses, and early hospital warnings were dismissed because the vendor assumed its software was sound. Clear diagnostics and serious incident triage might have stopped the pattern after the first failure instead of the sixth.

Everyday systems fail the same way: race conditions on last-seat bookings (Chapter 5), dropping a database constraint or authorisation check because "the UI handles it" (Chapter 7), reusing legacy helpers whose assumptions shifted, and shrugging off odd production alerts as user error.

Take four rules into your next PR: **practise defence in depth** (never rely on one safeguard); treat **concurrency and reuse** as risk multipliers; **investigate field anomalies** seriously before dismissing them; and **own what you ship** — "just following the spec" is never a defence when users face harm.

---

## 1.7 Try This

Spend 15–20 minutes applying this chapter to a repo you maintain, or to `examples/waitlist-app/`:

> **Try this: Trace one bug through mistake → fault → failure.**
> Pick your last production incident (or a bug in a course project or `examples/waitlist-app/`). Write one line each for the *mistake*, *fault*, and *failure*. Name the single check (spec, type hint, test, or review prompt) that would have caught it one stage earlier, and note how to add it in your next PR.

> **Try this: Separate essential from accidental complexity.**
> Open the module everyone dreads editing. List rules forced by the domain (*essential*) beside friction from shortcuts or tangled imports (*accidental*). Isolate one accidental item behind a narrow interface in a single, reversible pull request.

> **Try this: Name your fixed Iron Triangle constraints.**
> For your current milestone (or a student team sprint), state which constraint is fixed (Scope, Cost, or Time). If stakeholders lock all three, write a two-option trade-off memo stating what ships Friday versus what waits, instead of absorbing the gap through crunch.

> **Try this: Audit one critical path for single points of failure.**
> Trace one high-stakes write (booking, payment, permission, delete). Ask the Therac-25 question: *what happens if the primary check is bypassed or runs twice concurrently?* If only one layer guards it, log a ticket for a second independent backstop.

> **Agent Bridge:** Coding agents make generating syntax nearly free, which removes none of the pressures in this chapter — complexity, changing requirements, inevitable defects, and scope-versus-quality trade-offs all remain. Left unguided, an agent amplifies *accidental* complexity and hides *latent* faults faster than any human typist. The Part I artefacts ahead (specs, context diagrams, ADRs, UML flows, patterns, and layered checks) are not bureaucracy slowing agents down; in Part II (Chapter 9) they become the context and verification harness that keeps Part III (Chapters 10–13) safe.

---

### Sources

[^1]: NASA, *Margaret Hamilton* (n.d.). [science.nasa.gov](https://science.nasa.gov/people/margaret-hamilton/).
[^2]: D. Eyles, *Tales from the Lunar Module Guidance Computer*, AAS 04-064 (2004). [doneyles.com](https://www.doneyles.com/LM/Tales.html).
[^3]: P. Naur & B. Randell (eds.), *Software Engineering: NATO Conference Report, Garmisch* (1969). [cs.ncl.ac.uk](http://homepages.cs.ncl.ac.uk/brian.randell/NATO/nato1968.PDF).
[^4]: D. Farley, *Modern Software Engineering* (Addison-Wesley, 2022). [informit.com](https://www.informit.com/store/modern-software-engineering-doing-what-works-to-build-9780137314911).
[^5]: F. P. Brooks, Jr., *No Silver Bullet*, Computer 20(4), pp. 10–19 (1987). [doi.org](https://doi.org/10.1109/MC.1987.1663532).
[^6]: E. W. Dijkstra, *Notes on Structured Programming*, EWD249, p. 7 (1970). [cs.utexas.edu](https://www.cs.utexas.edu/users/EWD/ewd02xx/EWD249.PDF).
[^7]: N. G. Leveson & C. S. Turner, *An Investigation of the Therac-25 Accidents*, Computer 26(7), pp. 18–41 (1993). [doi.org](https://doi.org/10.1109/MC.1993.274940).
