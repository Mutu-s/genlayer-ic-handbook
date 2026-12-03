# 5. Testing with gltest (offline, no network, no cost)

GenLayer's test tool, `gltest`, has a **direct mode** that runs your contract with
the web and the LLM **mocked**. The whole suite is offline and free, so you can
drive every branch — including attacks — deterministically.

```bash
pip install genlayer-test==0.30.2
gltest tests/ -q
```

## A first test

```python
def test_resolve_yes(direct_deploy, direct_vm, direct_owner):
    c = direct_deploy("contracts/claim_oracle.py")
    direct_vm.sender = direct_owner
    c.open_claim("q1", "Did it land?", "news.example.com")

    direct_vm.mock_web(r"https?://news\.example\.com/.*",
                       {"status": 200, "body": "It landed on the droneship."})
    direct_vm.mock_llm(r".*", '{"supports": "yes"}')
    c.resolve("q1", "https://news.example.com/landing")

    assert c.get_claim("q1")["outcome"] == "YES"
```

The fixtures you get for free:

- `direct_deploy(path)` — deploy a contract, returns a handle whose methods you call.
- `direct_vm` — the VM context: set `direct_vm.sender`, and call `mock_web`,
  `mock_llm`, `expect_revert`, `run_validator`.
- `direct_owner`, `direct_alice`, `direct_bob`, `direct_charlie` — distinct accounts.

## Mocking the web and the model

```python
direct_vm.mock_web(r"https?://host/.*", {"status": 200, "body": "page text"})
direct_vm.mock_llm(r".*", '{"supports": "no"}')   # the raw JSON *text* the model returns
```

Two gotchas worth knowing up front:

- **First matching mock wins.** If you register two `mock_llm(r".*", …)` in one
  test, the first is used for both calls. Use a fresh contract/test (a new
  `direct_vm`) per distinct model answer, or make the patterns specific.
- **A shim is needed for genlayer-test 0.30.2 + the v0.4 runner.** gltest hands the
  SDK a parsed dict where the real node sends JSON *text*, so `exec_prompt(…,
  response_format="json")` errors. Drop this `tests/conftest.py` in:

```python
import json, gltest.direct.wasi_mock as wasi_mock
_orig = wasi_mock._handle_llm_request
def _as_text(vm, data):
    r = _orig(vm, data)
    return {"ok": json.dumps(r["ok"])} if isinstance(r, dict) and isinstance(r.get("ok"), (dict, list)) else r
wasi_mock._handle_llm_request = _as_text
```

## Testing the validator directly

Direct mode runs the leader to produce state. To test the **validator** path — the
security-critical re-derivation — drive it explicitly:

```python
c.resolve("v1", URL)                               # leader + validator derive "yes"
assert direct_vm.run_validator(leader_result="no") is False   # a lying leader is rejected
assert direct_vm.run_validator(leader_result="yes") is True   # an honest one is accepted
```

## Testing reverts and attacks

```python
with direct_vm.expect_revert("not on the claim's allow-list"):
    c.resolve("a1", "https://evil.example.org/fake")   # Rule 2 (chapter 4)
```

Write an **attack test for every security rule**: feed a page/model-response that
injects a huge amount and assert the payout is unchanged; feed an off-list domain
and assert a revert; drive `run_validator` with a disagreeing leader. A rule you
have not tested is a rule you do not have.

Next: [deploying to Studio and the testnet](06-deploying.md).
