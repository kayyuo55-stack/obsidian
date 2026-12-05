# X notes: worldview hierarchy preview

Built on the box only (`/workspace/projects/obsidian/export/X/`). Kong's Windows vault is untouched.

```
1 Christ (the Whole)                      17 posts   ← faith-and-religion
└── 2 Politics and History               150 posts   ← us-politics, texas-senate-race, china-and-world, fraud-and-scams
    └── 3 Me and Others                  264 posts   ← grok-bot-and-agents, misc, ai-video-and-creative,
                                                        ecommerce-and-business-ideas, bitcoin, robotics-and-hardware
        └── Projects (15 hubs, unchanged)

Side hubs
  Relationships: man-with-God 20 · God-with-nature 3 · nature-with-man 178 · man-with-man 421   (up → 1 Christ)
  Domains:       spirituality 20 (up → 1) · work 263 · family 18 (up → 3) · sexuality 3 (minimal, not on canvas or index)
```

- Every post note has `tier`, `tier_name`, `relationships`, `domains` in frontmatter, matching `tier/…`, `relationship/…`, `domain/…` tags, and an `Up:` line that links to its tier and its relationship and domain hubs.
- Each tier hub links up to the tier above it and down to its topic hubs and posts. Topic and project hubs link up to their tier.
- In `X.canvas`, Christ is at the top, tier 2 below it, and tier 3 below that. Each topic hub sits under its own tier, project hubs are on the bottom row, and the relationship and domain hubs are on the right side.
- Rules: a post's tier comes from its topic or project. A faith-and-religion post whose recorded text has no faith words drops to tier 2 or 3. A post with no tiered topic takes its tier from keywords, and falls back to tier 3.
- 7 posts are flagged for review in `ambiguous.json`.
