
## Rendering Rules & Guidelines

### 1. Column Structure

```
RULE 1: Fixed-width columns
────────────────────────────
• Use minimum 10-char width per column chunk
• Pad with spaces, never tabs
• Account for Unicode chars (some take 2 visual width)

RULE 2: Column count matches chunk count
─────────────────────────────────────────
• 4 chunks = 4 data columns + 1 label column
• Always prepend "│ chunk N │" label column
```

### 2. Border Characters

```
RULE 3: Border set - pick one, stay consistent
──────────────────────────────────────────────
Option A (light):      │  ─
Option B (heavy):      ║  ═
Option C (double):     ║  ═  ╔  ╗  ╚  ╝  ╠  ╣

RULE 4: Junction rules
─────────────────────
         │ or ║
    ─────┼─────   ← crossing needs matching junction
         │ or ║

NEVER use:  ├ ┤ ┬ ┴ ┼   (broken corners)
ALWAYS use: ├── ├── ├──┤   for open corners
           └── └── └──┘   for closed corners
```

### 3. Row Spacing

```
RULE 5: Each row occupies exactly one line
───────────────────────────────────────────
• No wrapping within a cell
• Truncate or use "..." if content exceeds width
• Empty cells use "─" or " " as placeholder

RULE 6: Blank rows for visual grouping
──────────────────────────────────────
• Use empty separator row (───) between logical blocks
• But keep actual data rows tight (no double-spacing)
```

### 4. Content Rules

```
RULE 7: Cell content alignment
────────────────────────────────
• Numbers:   right-aligned (pad left)
• Text:      left-aligned  (pad right)
• Status:    center-aligned

RULE 8: Status indicators
────────────────────────
• Pending:  "..."
• Done:     "✓"
• Skipped:  "─" or "n/a"
• Failed:   "✗" or "ERR"
```

### 5. Validation Checklist

```
BEFORE RENDERING, CHECK:
────────────────────────
□ All rows have equal total width (measure longest)
□ Every │ has matching │ on same row
□ Column dividers (│) align vertically across all rows
□ No stray spaces at line ends
□ Unicode chars counted as width 2 if ambiguous
□ Box drawing chars: ensure compatible encoding (UTF-8)

TO TEST:
───────
1. Count chars per line manually (or with script)
2. Visual scan in monospace font (Courier, Consolas, etc.)
3. Test in terminal that supports UTF-8
```

### 6. Template Syntax

```
┌────────────┬──────────┬──────────┬──────────┐   ← top border (if boxed)
│            │ chunk 0  │ chunk 1  │ chunk 2  │   ← header
├────────────┼──────────┼──────────┼──────────┤   ← header/data separator
│ PASS 1     │ classify │ classify │ analyze ✓│   ← data row
│            │    │     │  fetch ✓ │          │   ← continuation row
│            │  fetch ✓ │          │          │
├────────────┼──────────┼──────────┼──────────┤
│ RESULT     │ $6k/mo   │ 2wk sale │ Eventbrite│
└────────────┴──────────┴──────────┴──────────┘   ← bottom border (if boxed)
```

### 7. Anti-Patterns to Avoid

```
BAD:                          GOOD:
─────────────────────         ─────────────────────
"chunk 1 │ classify│"         │ chunk 1 │ classify │
  ↑ broken pipe                 ↑ aligned pipes

"──┬───"                       "────┼────"
  ↑ mismatched                  ↑ matching junction

"analyze ✔"                    "analyze ✓"
  ↑ wrong char                   ↑ proper checkmark

"long content here"            "long conte…"
  ↑ overflow                   ↑ truncated
```

Follow these, and the table will stay clean across terminals and editors.

---
SKILL-TREE EXECUTION

task:  extract revenue figures, validate sources, analyze growth
chunks: 4 × 300 words
ops:    summarize → fetch → analyze → search

chunk 0 ─────────────────────────────────────────────────────
        │ classify ✓

chunk 1 ───▶ classify ✓ ──▶ fetch ✓

chunk 2 ───▶ classify ✓ ──▶ fetch ✓

chunk 3 ───▶ classify ✓ ──▶ analyze ✓ ──▶ classify (pass 2)

              └─── REDUCE: merge 4 → 1 ───┘

RESULT ─────────────────────────────────────────────────────
├── Revenue: ~$6,000/mo (4 × $1.5k salaries)
├── First sale: 2 weeks after launch
├── Growth driver: Eventbrite (50% of users)
└── Acquisition: SEO + word-of-mouth

STATS ──────────────────────────────────────────────────────
└── tokens: 1780    cost: $0.0053    passes: 2    session: fdf84a6428e6

---


```shell
      │───────chunk 0──────────│
PASS 1│ clf ftc smr anl src mrg│
      │  ║   •   •   •   •   • │
      │  ╚═══╗   •   •   •   • │
──────┼────────────────────────│
PASS 2│• ╔═══╝   •   •   •   • │
      │• ╚═════•═══•═══╗ •   • │
      │ •   ═════•═══•═╝ •   • │
```

```shell-
CHUNK 1              PASS 1                      PASS 2
├── [classify  ]  ── [✓classify] ── [         ] [✓classify] ──
├── [fetch     ]  ── [──────────] ── [✓fetch──] [──────────] ──
├── [analyze   ]  ── [──────────] ── [         ] [──────────] ──
├── [search    ]  ── [──────────] ── [         ] [──────────] ──
└── [merge     ]  ── [──────────] ── [         ] [──────────] ──
```

```shell-
CHUNK 1               PASS 1 ────────┤ PASS 2 ────────┤
├── [classify  ]  ─▶ [Ⓒ] ── [○] ──┐ [Ⓒ] ── [○] ──┐
├── [fetch     ]  ─▶ [○] ── [○] ──┤ [○] ── [○] ──┤
├── [analyze   ]  ─▶ [○] ── [Ⓐ] ──┤ [○] ── [Ⓐ] ──┤
├── [search    ]  ─▶ [○] ── [○] ──┤ [○] ── [○] ──┤
└── [merge     ]  ─▶ [○] ── [○] ──┘ [○] ── [○] ──┘
```

```shell-
CHUNK 1              PASS 1 ────────┤─PASS 2 ────────┤
├── [classify  ]  ── [Ⓒ] ── [⚬] ──┐ [Ⓒ] ── [⚬] ──┐
├── [fetch     ]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
├── [analyze   ]  ── [⚬] ── [⚬] ──┤ [⚬] ── [Ⓐ] ──┤
├── [search    ]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
└── [merge     ]  ── [⚬] ── [⚬] ──┘ [⚬] ── [⚬] ──┘
```

---
molecular_structure_of_thought
```
CHUNK 0              PASS 1 ────────┤ PASS 2 ────────┤
├── [classify  ]  ── [Ⓒ] ── [⚬] ──┐ [⚬] ── [⚬] ──┐
├── [fetch     ]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
├── [analyze   ]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
├── [search    ]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
└── [merge     ]  ── [⚬] ── [⚬] ──┘ [⚬] ── [⚬] ──┘

CHUNK 1              PASS 1 ────────┤ PASS 2 ────────┤
├── [classify  ]  ── [Ⓒ] ── [⚬] ──┐ [⚬] ── [⚬] ──┐
├── [fetch     ]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
├── [analyze   ]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
├── [search    ]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
└── [merge     ]  ── [⚬] ── [⚬] ──┘ [Ⓜ] ── [⚬] ──┘

CHUNK 2              PASS 1 ────────┤ PASS 2 ────────┤
├── [classify  ]  ── [Ⓒ] ── [  ] ──┐ [Ⓒ] ── [  ] ──┐
├── [fetch     ]  ── [  ] ── [  ] ──┤ [  ] ── [  ] ──┤
├── [analyze   ]  ── [  ] → [Ⓐ] ──┤ [  ] ── [  ] ──┤
├── [search    ]  ── [  ] ── [  ] ──┤ [  ] ── [  ] ──┤
└── [merge     ]  ── [  ] ── [  ] ──┘ [  ] → [Ⓜ] ──┘


CHUNK 2              PASS 1 ──────────┤ PASS 2 ────────┤
├── [classify  ]  ── [Ⓒ]─┐ ── [  ] ──┐ [Ⓒ]─┐ ── [  ] ──┐
├── [fetch     ]  ── [  ]─┤ ── [  ] ──┤ [  ]─┤ ── [  ] ──┤
├── [analyze   ]  ── [  ]─┼─→ [Ⓐ] ──┤ [  ]─┤ ── [  ] ──┤
├── [search    ]  ── [  ]─┤ ── [  ] ──┤ [  ]─┤ ── [  ] ──┤
└── [merge     ]  ── [  ]─┘ ── [  ] ──┘ [  ] ┴─→ [Ⓜ] ──┘

└────────────┴──────────┴──────────┴──────────┘ 
```
 



Or with chunk indices on single header:

```
CHUNK             PASS 1 ────────┤ PASS 2 ────────┤
├── [chunk 0]  ── [Ⓒ] ── [⚬] ──┐ [⚬] ── [⚬] ──┐
├── [chunk 1]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
├── [chunk 2]  ── [⚬] ── [⚬] ──┤ [⚬] ── [⚬] ──┤
└── [chunk 3]  ── [⚬] ── [⚬] ──┘ [⚬] ── [⚬] ──┘
```

Each chunk row shows all ops left-to-right across passes. Align the `───` and `──┐` connectors to match across all rows.


---


Ⓐ
Ⓒ
Ⓕ
Ⓜ

○
◯
⚬

→


