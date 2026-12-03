# 6. Deploying to Studio and the testnet

Once the tests pass offline, deploy to a real node. The quickest path is GenLayer
**Studio**, which runs the web and a model for you; the same code then runs on the
Bradbury/Clarke testnets.

## Deploy with genlayer-js

```js
import { createClient, createAccount } from "genlayer-js";
import { studionet } from "genlayer-js/chains";

const client = createClient({ chain: studionet, account: createAccount(PRIVATE_KEY) });
await client.request({ method: "sim_fundAccount", params: [account.address, 1000] }); // Studio test GEN

const est = await client.estimateTransactionFees({
  leaderTimeunitsAllocation: 100n,
  validatorTimeunitsAllocation: 200n,
});
const hash = await client.deployContract({
  code: fs.readFileSync("contracts/claim_oracle.py", "utf8"),
  args: [],
  leaderOnly: false,
  fees: { distribution: est.distribution, feeValue: est.feeValue },
});
const receipt = await client.waitForTransactionReceipt({ hash, status: "ACCEPTED" });
```

Call methods with `writeContract({ address, functionName, args, fees })` and read
with `readContract({ address, functionName, args })`.

## The fee profile: budget vs settled cost

A fee-charging write carries a **policy** — time-unit allocations for the leader and
validators, execution budget, appeal rounds, rotations, a price ceiling. You get a
quote with `estimateTransactionFees` and pass it as `fees`. Two things that surprise
people (measured on Bradbury):

- **The quote is an upper bound.** It locks a budget (~0.004 GEN in one test);
  unused budget and the overlay are refunded after finalization. Seven transactions
  plus three appeals netted **0.000292 GEN** — almost all of it EVM gas, not the
  modelled fees.
- **Timing: non-determinism dominates.** A deterministic call finalized in ~**20 s**;
  the same contract with a web fetch + an LLM judgment took ~**198 s** — about 10×.
  Each contested consensus round adds more. Design your UX and your client timeouts
  around the LLM path, not the happy-path block time.

A practical habit: measure your contract's fee policy in tests, commit a
`fee-profile.json`, and combine it with current network prices at signing time.

## Pitfalls at deploy time

- **`BudgetTooLow`.** A too-small execution budget can pass `eth_estimateGas` (which
  can price gas at 0) and still revert on chain where gas is priced. Use the SDK's
  floor rather than hand-shrinking the budget to save fees.
- **Lower timeouts = shorter deadlines.** The leader/validator time-unit prices are
  also the phase deadlines in seconds and the chain bounds them; cutting them to
  save fees also raises the chance of a timeout path.
- **Public RPC etiquette.** The testnet RPC wants a `User-Agent` header and rate
  limits aggressive clients; keep well under ~8 requests/second.

## Running your contract on a real validator

On the testnet your contract is judged by independent validators running their own
models — which is exactly why chapter 4 matters. You cannot pick their models, so
ship the four rules and assume a weak model is in the committee.

Next: [the gotchas cheat-sheet](07-gotchas.md).
