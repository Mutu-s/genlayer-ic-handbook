# 2. Your first contract: structure, storage, methods

A minimal Intelligent Contract is a Python class. Here is the whole skeleton,
annotated.

```python
# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }
from dataclasses import dataclass

import genlayer as gl
from genlayer.types import *
from genlayer.storage import TreeMap, DynArray


class Counter(gl.contract.Contract):
    total: u256                      # a storage field
    by_user: TreeMap[Address, u256]  # a storage mapping

    def __init__(self) -> None:
        self.total = u256(0)

    @gl.public.write
    def bump(self, amount: int) -> None:
        if amount <= 0:
            raise gl.vm.UserError("amount must be positive")
        self.total = u256(int(self.total) + amount)
        me = gl.message.sender_address
        self.by_user[me] = u256(int(self.by_user.get(me) or 0) + amount)

    @gl.public.view
    def get_total(self) -> int:
        return int(self.total)
```

## The two header lines are mandatory

```python
# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }
```

The first pins the language version; the second pins the exact standard-library
build your contract depends on. Get the hash wrong and deployment fails with a
runner-not-found error. Copy these verbatim from a working contract — the hash in
the docs' older examples (`1jb45…`) is a *different*, older version and will not
match a v0.4 contract. (More header gotchas in [chapter 7](07-gotchas.md).)

## Storage is typed, and it is not a dict

Declare state as typed class attributes. Use GenLayer's storage collections, not
plain `dict`/`list`:

- `u256`, `Address`, `str`, `bool` for scalars.
- `TreeMap[K, V]` for mappings, `DynArray[V]` for growable arrays.
- A stored dataclass must be annotated `@gl.storage.allow`:

```python
@gl.storage.allow
@dataclass
class Account:
    balance: u256
    credit: u256
```

`u256` is a real safety net: assigning a negative or overflowing value *raises* and
reverts rather than wrapping — but it raises opaquely, so validate inputs yourself
for clear errors (chapters 4 and 7).

## Methods: write vs view

- `@gl.public.write` changes state, costs fees, and can do non-deterministic work.
- `@gl.public.view` is read-only and free; it must not write (a view that calls a
  method which inserts into storage will fail).

Inside any method, `gl.message.sender_address` is the caller (an `Address`), and
`raise gl.vm.UserError("…")` is how you reject bad input with a readable reason.

## Reading storage safely

`TreeMap` does **not** behave like a `defaultdict`. `self.by_user[k]` for a missing
key raises `KeyError`. Use:

- `self.by_user.get(k)` → returns `None` if absent (good in views),
- `self.by_user.get_or_insert_default(k)` → creates a default and returns it (good
  in writes, e.g. before appending to a nested `DynArray`).

This one trips up almost everyone once; see [chapter 7](07-gotchas.md).

Next: [non-determinism — talking to the web and an LLM](03-nondeterminism.md).
