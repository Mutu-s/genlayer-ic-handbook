# The GenLayer Intelligent Contracts Handbook

A from-zero learning resource for developers new to GenLayer. It teaches how to
write, test, deploy and **secure** Intelligent Contracts — the contracts that read
the web and query an LLM while staying verifiable. Its angle is security-first and
hands-on: every chapter has runnable snippets, and the security chapter and the
gotchas list are distilled from real contracts, measured attack rates, and mistakes
actually hit in the GenVM.

Read the chapters in order:

1. [The mental model: why an Intelligent Contract is not a smart contract](chapters/01-mental-model.md)
2. [Your first contract: structure, storage, methods](chapters/02-first-contract.md)
3. [Non-determinism: the web and the LLM](chapters/03-nondeterminism.md)
4. [The four security rules](chapters/04-security.md)
5. [Testing with gltest (offline, no cost)](chapters/05-testing.md)
6. [Deploying to Studio and the testnet](chapters/06-deploying.md)
7. [The gotchas cheat-sheet](chapters/07-gotchas.md)

## Who it is for

A developer who can read Python and has maybe written a smart contract before, and
wants to ship a GenLayer contract without learning the sharp edges the hard way.

## Build the static site (optional)

The chapters are plain Markdown and read fine on GitHub. To generate a single
self-contained HTML site (no dependencies, standard-library only):

```bash
python3 build_site.py        # writes site/index.html
```

## A worked example to read alongside

The [ClaimOracle contract, tests, and tutorial](https://github.com/Mutu-s/genlayer-claim-oracle)
is a complete contract built to the rules this handbook teaches.

## License

MIT (see [LICENSE](LICENSE)). Code snippets are yours to reuse.
