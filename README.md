# Blockchain, Smart Contract & Web3 Security Labs

This repository is a practical learning path for understanding blockchain systems,
developing smart contracts, and identifying vulnerabilities in Web3 applications.

The first section is based on Hack The Box (HTB) blockchain labs. The repository
will later include additional curated labs that cover more smart-contract
vulnerabilities, DeFi attack patterns, and defensive development techniques.

## Learning goals

By working through this repository, you will learn to:

- Understand accounts, transactions, blocks, gas, wallets, and consensus.
- Read and reason about Solidity smart contracts.
- Use Ethereum JSON-RPC and tools such as `cast`, `forge`, and Foundry.
- Trace `msg.sender`, `tx.origin`, state changes, and call flows.
- Identify exploit primitives and convert observations into a proof of concept.
- Verify vulnerabilities locally before testing against a live instance.
- Apply secure design patterns and write regression tests for vulnerable code.
- Document findings clearly and responsibly.

## Repository structure

```text
.
├── htb_block/
│   └── blockchain_distract_and_destroy/
│       ├── Creature.sol       # Vulnerable target
│       ├── Setup.sol          # Deployment and win condition
│       ├── Exploit.sol        # Proof-of-concept exploit
│       ├── foundry.toml       # Foundry configuration
│       ├── solve.sh           # Automated local/live workflow
│       └── WRITEUP.md         # Analysis and exploitation notes
└── README.md
```

## Phase 1: HTB blockchain labs

The first learning track uses HTB blockchain challenges.

### Current lab

| Lab | Vulnerability focus | Status |
| --- | --- | --- |
| [Distract and Destroy](./htb_block/blockchain_distract_and_destroy/) | `tx.origin`, helper-contract calls, broken state logic, unbounded damage | Complete |

Before viewing a writeup, try to:

1. Inspect the deployment and target contracts.
2. Identify the win condition.
3. Map the relevant state variables and functions.
4. Determine how transaction and call context affects the target.
5. Build the smallest exploit needed to prove the issue.
6. Verify it locally with a Foundry test.
7. Add a remediation and a test that prevents the vulnerable behavior.

## Learning roadmap

### 1. Blockchain foundations

- Public and private keys
- EOAs and contract accounts
- Transactions and receipts
- Blocks and confirmations
- Gas and transaction fees
- Wallets and nodes
- EVM execution and storage
- Reverts and consensus

### 2. Solidity foundations

- Types, variables, mappings, and arrays
- Constructors and inheritance
- Functions, modifiers, and interfaces
- Events and error handling
- `payable`, Ether transfers, and callbacks
- Storage, memory, and calldata
- Delegate calls and low-level calls

### 3. Security mental models

- Trust boundaries
- State-machine design
- Access control
- External-call risk
- Atomicity and transaction ordering
- Economic and protocol incentives
- Upgradeability and governance

### 4. Exploitation methodology

1. Establish the scope and win condition.
2. Read constructors and initialization logic.
3. Trace privileged functions and fund movement.
4. Identify external calls and callback opportunities.
5. Model the attacker’s entry points.
6. Build a minimal proof of concept.
7. Document root cause, impact, and remediation.

## Common vulnerability areas

The later labs should include, in roughly this order:

| Area | Vulnerabilities and attack patterns |
| --- | --- |
| Authentication | `tx.origin`, weak role checks, missing or incorrect modifiers |
| Access control | Unprotected initializers, arbitrary ownership changes, privilege escalation |
| Reentrancy | Cross-function, cross-contract, read-only, and ERC-777 callbacks |
| Arithmetic | Overflows, precision loss, rounding errors, unsafe scaling |
| External calls | Unchecked calls, callback abuse, return-value assumptions |
| Randomness | Block data, timestamps, predictable off-chain seeds |
| Oracle use | Stale prices, manipulated pools, incorrect decimal handling |
| DeFi mechanics | Flash loans, sandwich attacks, slippage, share-inflation attacks |
| Token standards | ERC-20 approval races, fee-on-transfer tokens, ERC-777 hooks |
| Account abstraction | EntryPoint validation, paymaster abuse, signature replay |
| Proxy patterns | Storage collisions, bad initialization, implementation selfdestruct |
| Governance | Flash voting, quorum manipulation, timelock and multisig errors |
| Cross-chain | Message replay, inconsistent finality, bridge validation errors |
| Frontends and RPC | Malicious approvals, transaction simulation, blind signing |

##  Next labs

These are useful additions after completing the HTB blockchain track:

1. [Ethernaut](https://ethernaut.openzeppelin.com/) — a progressive Solidity
   challenge series covering basic and intermediate vulnerabilities.
2. [Damn Vulnerable DeFi](https://www.damnvulnerabledefi.xyz/) — practical
   challenges for flash loans, oracles, lending, governance, and DeFi attacks.
3. [Damn Vulnerable Smart Contracts](https://github.com/theredguild/damn-vulnerable-smart-contract) —
   a modern collection of vulnerable contracts for broader security training.
4. [Capture the Ether](https://capturetheether.com/) — classic Ethereum puzzle
   categories covering Solidity behavior and weak contract logic.
5. [Solidity by Example](https://solidity-by-example.org/hacks/) — short,
   focused demonstrations of individual vulnerability classes.
6. [Paradigm CTF](https://github.com/paradigmxyz/paradigm-ctf-2021) — advanced
   protocol and EVM challenges for experienced learners.
7. [Ethernaut DAO](https://ethernautdao.io/) — community CTF resources and
   Solidity learning material.
8. [Curta](https://curta.wtf/) — gas golfing and adversarial on-chain puzzles.
9. [SecGuides / Web3 Security DAO](https://github.com/OffcierCia/DeFiHackLabs) —
   historical DeFi incident references and exploit reproduction datasets.

The planned repository progression is:

```text
HTB blockchain labs
  -> Ethernaut fundamentals
  -> Damn Vulnerable DeFi
  -> Capture the Ether puzzles
  -> Damn Vulnerable Smart Contracts
  -> CTF and real-incident reproductions
  -> Secure code review exercises
```

## Recommended workflow

Use a local test network whenever possible before interacting with a live instance.

```bash
# Install dependencies
forge install

# Build contracts
forge build

# Run tests
forge test -vvvv
```

For a deployed lab:

```bash
cast call <contract-address> "<function>()(<return-type>)" --rpc-url <rpc-url>
cast balance <contract-address> --rpc-url <rpc-url>
```

Keep private keys, challenge credentials, and RPC endpoints out of committed files.
Use environment variables or an encrypted Foundry keystore instead.

## Lab documentation template

Each lab should add:

```text
lab_name/
├── README.md             # Objective and local reproduction instructions
├── WRITEUP.md            # Vulnerability analysis and exploit walkthrough
├── src/                  # Challenge and exploit contracts
├── test/                 # Foundry proof-of-concept tests
├── foundry.toml          # Project configuration
└── solve.sh              # Optional reproducible solve script
```

Where possible, a lab README should explain:

- The objective and win condition
- Relevant contract source
- Root-cause vulnerability
- Assumptions required for exploitation
- Minimal reproduction steps
- Impact and affected trust boundaries
- Remediation and regression-test strategy

## Safety and responsible use

Use these materials only in authorized labs, local test networks, and systems you
own or are explicitly permitted to assess. Never deploy or reuse exploit code
against unrelated public contracts or sensitive systems.

Documenting and reproducing vulnerabilities is valuable when it improves security;
publishing secrets or instructions for use outside an authorized environment is not.

## Lab index

- [Track index](./tracks/README.md)
- [HTB blockchain labs](./htb_block/)
- [Ethernaut environment](./ethernaut/)
- [Damn Vulnerable DeFi environment](./dvdefi/damn-vulnerable-defi/)

## Root track locations

- [Ethernaut](./ethernaut/)
- [Damn Vulnerable DeFi](./damn-vulnerable-defi/README.md)
- [QuillCTF 2027-01](./quillctf-2027-01/README.md)
- [Further labs](./further-labs/README.md)
- [Audits](./audits/README.md)
- [Bounties](./bounties/README.md)
