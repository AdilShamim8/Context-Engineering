# Q&A — Agent Skills, Progressive Disclosure, and the Context Zoo

> Interview questions on the [skills system](../src/context_engineering/skills.py) and the taxonomy interviewers probe: skills vs. tools vs. MCP vs. subagents. Same five-part shape as the [Q&A bank](qa-bank.md).

### Q-A1. What is an Agent Skill, and how does it differ from a system prompt?

**A.** A skill is a **lazily-loaded package of domain instructions** — name, description (the cheap activation surface), full instructions loaded only when selected, and references loaded only when needed. A system prompt is always present; a skill pays its token cost **only when used**. The distinction is economic: with N skills, the context carries N descriptions instead of N instruction texts — progressive disclosure converts fixed cost into per-use cost. Our registry measures exactly that (budgeted loading with reports).

### Q-A2. How does skill selection work, and when does it fail?

**A.** Match the task against each skill's activation surface (name + description + when_to_use). Ours scores lexical overlap and returns a *traced* ranking — the selection is explainable, never a black box. Failure modes: vague descriptions (a skill that never matches), overlapping descriptions (two skills match; ambiguity the host must resolve), and **adversarial descriptions** — a maliciously-written skill that keyword-stuffs itself into selection. Mitigation: curated skill registries, selection traces, and description review.

### Q-A3. What are the security boundaries of a skills system?

**A.** Four, in order: (1) **skills are data, not authority** — no automatic script execution, ever (our registry has no run API by design); (2) **path confinement** — references resolve strictly inside the skill directory; traversal and symlink escapes raise (tested with hostile fixtures); (3) **untrusted instructions** — loaded skill text is content within budget, never merged into trusted instructions; (4) **host authorization** — the registry grants nothing; the host's `allowed` predicate decides which resources each caller may read.

### Q-A4. Skills vs. tools vs. MCP vs. subagents — one line each?

**A.** **Tools** are executable functions the model can call (permission-checked, output-bounded). **Skills** are instructions about *when and how* to use capabilities — knowledge, not action. **MCP** is a protocol for discovering and calling *external* tools and resources across a standard boundary. **Subagents** are separate contexts with their own budgets and permissions, coordinating through structured handoffs. The four compose: a subagent loads a skill that names tools, possibly reached through MCP — each layer has its own trust boundary.

### Q-A5. How do you evaluate a skills system?

**A.** Three measurable properties: **selection accuracy** (the right skill chosen for a task set — we test it), **token economy** (descriptions vs. full load: the progressive-disclosure win), and **incorrect activation cost** (a wrongly-loaded skill wastes budget *and* can mislead — measure both). The [skills subsystem tests](../tests/unit/test_skills.py) pin all three plus the security invariants.

### Rapid fire

1. Progressive disclosure's failure mode? The compact form fails to advertise what's inside — a representation problem, not a size problem.
2. SKILL.md frontmatter minimum? name + description; everything else is optional (and validated).
3. Why budget-aware reference loading? References can be huge; the budget makes their cost visible and truncation explicit.
4. Who audits skill descriptions? The registry's host — a curated registry is a supply-chain decision.
