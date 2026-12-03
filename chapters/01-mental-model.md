# 1. The mental model: why an Intelligent Contract is not a smart contract

If you come from Solidity, the first thing to unlearn is that a contract can only
compute over data already on chain. A GenLayer **Intelligent Contract** can reach
out to the web and ask an LLM a question, and still reach deterministic consensus
about the result. That one capability changes what you can build — and how you have
to think about safety.

## Deterministic vs non-deterministic code

Your contract runs in two modes:

- **Deterministic code** is ordinary Python: arithmetic, storage, control flow.
  Every validator runs it and gets the same answer, exactly like an EVM contract.
- **Non-deterministic code** is the special part: fetching a web page
  (`gl.nondet.web.render`) or calling a model (`gl.nondet.exec_prompt`). Two
  validators running this at the same moment might see a slightly different page or
  get a slightly different model answer.

GenLayer reconciles the second kind with **Optimistic Democracy**: one validator
is the **leader** and produces a result; the others are **validators** who each
decide whether they *agree* with it. If enough agree, the result is accepted.

## The leader / validator split

Every non-deterministic step is written as two functions:

```python
def leader():       # produces a candidate result
    page = gl.nondet.web.render(url, mode="text")
    return classify(page)         # e.g. "yes" / "no"

def validator(leader_result):     # returns True if it agrees
    return leader_result == classify_myself()

result = gl.vm.run_nondet(leader, validator)
```

The leader proposes, the validators check. This is the heart of the model, and it
is why the **equivalence principle** matters: validators do not have to produce a
byte-identical answer, they have to agree that the leader's answer is *equivalent*
to what they independently derived. You decide what "equivalent" means — exact
match for a label, a tolerance for a number, the same error class for a failure.

## When to use GenLayer (and when not to)

Use an Intelligent Contract when the outcome depends on **real-world, human-language
evidence** that is not already on chain and that no single party should be trusted to
report: "did this service breach its SLA?", "does this page prove the delivery
happened?", "is this content against the stated policy?".

Do **not** reach for it when plain deterministic logic suffices. If the rule can be
expressed as computation over on-chain data, write it as deterministic code (or a
normal smart contract) — it is cheaper, faster (see chapter 6), and has no judgment
surface to attack. The best Intelligent Contracts use the LLM for the *one* step
that genuinely needs it and keep everything else deterministic.

## The one-line summary

> The model reads the messy world; your contract makes the decision. Keep that line
> between them and most of GenLayer security follows (chapter 4).

Next: [writing your first contract](02-first-contract.md).
