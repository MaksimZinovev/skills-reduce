
**User opens AI assistant chat, starts a chat**

```
User:
Use the skill-tree skill on this contract.
Find all payment terms and liability caps.

[attaches docs/contract.txt]
```

---

**Agent reads the skill**

```
Agent (internal):
- sees skill-tree/README.md referenced or in context
- reads run.py, config/, skills/ to understand the tool
- plans the bash call
```

---

**Agent responds and acts**

```
Agent:
I'll run skill-tree on your contract now.

[calls bash tool]:
cd skill-tree && python run.py \
  --task "find all payment terms and liability caps" \
  --input docs/contract.txt \
  --chunk-size 100
```

---

**Agent shows user the result**

```
Agent:
Here's what skill-tree found:

Payment terms:
  • Net-30 from invoice date
  • Late payments: 1.5% interest per month
  • Auto-renews unless cancelled 60 days before term end

Liability:
  • Capped at fees paid in prior 12 months
  • Exhibit B references unresolved (fetch pass triggered)

Stats: 3 chunks · 2 passes · est. $0.003
```

