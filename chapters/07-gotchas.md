# 7. The gotchas cheat-sheet

Real mistakes, each one hit while building and testing contracts, with the symptom
and the fix. These are the things the official docs do not warn you about.

## Storage

**Mutating a detached object does not persist.** If you build or read a storage
dataclass *before* it is in its map and mutate the local reference, the write is
lost — silently, because top-level scalar fields still save fine, so only the mapped
value goes missing.

```python
# WRONG: `a` is detached; a.balance change may not persist
def _acct(self, who):
    if self.accounts.get(who) is None:
        a = Account(balance=u256(0), credit=u256(0))
        return a                          # <-- returned before it is stored
# RIGHT: store first, then return the stored proxy and mutate THAT
def _acct(self, who):
    if self.accounts.get(who) is None:
        self.accounts[who] = Account(balance=u256(0), credit=u256(0))
    return self.accounts[who]
```

**`TreeMap` is not a defaultdict.** `self.m[k]` on a missing key raises `KeyError`.

```python
self.m.get(k)                     # -> None if absent (use in @gl.public.view; never writes)
self.m.get_or_insert_default(k)   # -> creates default, returns it (use before appending to a nested DynArray)
```

A `@gl.public.view` that calls `get_or_insert_default` will fail — views must not
write. Use `.get` in views.

**Stored dataclasses need `@gl.storage.allow`.** Omit it and deployment fails with
"class is not marked for usage within storage". Put it *above* `@dataclass`.

## Numbers

**`u256` blocks underflow/overflow, but opaquely.** Assigning a negative or
overflowing value raises and reverts — good — but on an unvalidated path it surfaces
as an uncaught `OverflowError` with no reason string. Validate first for a clean
message:

```python
if amount > int(a.balance):
    raise gl.vm.UserError("insufficient balance")   # clear, instead of a bare OverflowError
a.balance = u256(int(a.balance) - amount)
```

**Negative values reach `int` parameters.** A method typed `amount: int` accepts a
negative value from calldata; it is not rejected at the ABI layer. With no sign
check it silently decrements. Always check the sign in the contract.

## Non-determinism

**A rubber-stamp validator is a vulnerability, not a shortcut.** `return
isinstance(leader_res, gl.vm.Return)` accepts any leader value. Re-derive and
compare (chapters 3–4).

**Never persist a value you read non-deterministically.** Storing
`random.randint(...)` or a timestamp read inside the leader makes every validator
compute a different value, so they never agree and the transaction stalls — a
liveness failure. Read it in the leader, agree on it via the validator, store only
the agreed result.

**Bound the page before prompting.** Pages are untrusted and unbounded; slice to a
fixed size (`str(page)[:12_000]`) before putting it in a prompt.

## Headers and tooling

**The two header lines are load-bearing.**

```python
# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }
```

A wrong or missing `Depends` hash fails with runner-not-found. The hash in older
docs examples (`1jb45…`) is a **v0.2** build and will not match v0.4 code. Copy from
a working v0.4 contract.

**gltest 0.30.2 + v0.4 needs the LLM-mock shim** (chapter 5): without
`tests/conftest.py` re-serialising the mocked response to text, `exec_prompt(…,
response_format="json")` fails with "JSON result is not text".

**`gltest` mock ordering:** the first matching `mock_web`/`mock_llm` wins. One
pattern per expected answer, or a fresh test per answer.

## Deploy

- `BudgetTooLow` can pass `eth_estimateGas` and still revert on chain (chapter 6).
- Lowering time-unit prices also shortens phase deadlines → more timeouts.
- The public testnet RPC needs a `User-Agent` and rate-limits above ~8 req/s.

## The one habit that prevents most of these

Keep the deterministic/non-deterministic line sharp: the model extracts a small
label, the contract validates inputs and computes outcomes. Most gotchas above are a
symptom of that line blurring.

— End of the handbook. Start again at [chapter 1](01-mental-model.md), or open a
real example: the [ClaimOracle contract + tutorial](https://github.com/Mutu-s/genlayer-claim-oracle).
