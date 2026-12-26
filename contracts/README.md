# AnalyzerBacktestProofRegistry (BNB Smart Chain)

Append-only, **zero-custody** SHA-256 fingerprint registry for deterministic Analyzer Finance signals, strategy backtests, and 250-combo TP/SL optimizations.

- Zero `payable` functions, zero `receive`/`fallback`, zero token transfers, zero external calls, zero upgradeability.
- License: **MIT**
- Source: [`AnalyzerBacktestProofRegistry.sol`](./AnalyzerBacktestProofRegistry.sol)
- ABI: [`abi.json`](./abi.json)
- Standard JSON Input: [`standard-json-input.json`](./standard-json-input.json)
- Deployment Metadata: [`deployments.json`](./deployments.json)

## Live Deployment

| Field | Value |
|---|---|
| Network | BNB Smart Chain Mainnet (`eip155:56`, Chain ID `56`) |
| Contract Address | `0x3b41Bc373203829e63d4b8a595883837Cf0c7134` |
| BscScan | https://bscscan.com/address/0x3b41Bc373203829e63d4b8a595883837Cf0c7134 |
| Sourcify Verification | [`exact_match`](https://sourcify.dev/#/lookup/0x3b41Bc373203829e63d4b8a595883837Cf0c7134) (`matchId: 63778466`) |
| Owner (`OWNER` constant) | `0x46f0Dd464C7884dB16d0eC46F779971CfE132f99` |
| Deployment Tx (Block `141577628`) | https://bscscan.com/tx/0x15066ae1d0e4f0fc3dadfe19c0e223f46aadf25d221eb31c005d0f82d4bf677f |
| Anchored Samples Tx (`3` proofs) | https://bscscan.com/tx/0x02187d386ebbc2f4b2b1d48fc13c646bf202962c2aaa0b29ab88114838b33f6c |
| Compiler | `0.8.26+commit.8a97fa7a` |
| Optimizer | Enabled (`200` runs) |
| EVM Version | `paris` |
| Constructor Arguments | None |

## Anchored Official Sample Proofs

All three SHA-256 fingerprints match the live free samples served by `https://analyzer.finance/api/v1/agent-sales/samples`:

| Reference ID | Product | `reportSha256` |
|---|---|---|
| `optimization-sample-1` | `optimization` | `0xdfa78c4aeebcce68e871c734d5decbbb585aae3187076adbde25a11f8ccf6067` |
| `backtest-sample-1` | `backtest` | `0x3b7434975d23df456828cf5f284a90b5bbe09e598220ae45c7294fb884ee0274` |
| `signal-sample-1` | `signal` | `0xcadeab54a734a8fc09ad44d64547b8b965ff6d5588871ba96979c6b0aefd663c` |

## Verify or Anchor a Receipt

### Read an official proof (`ethers` v6)

```js
import { Contract, JsonRpcProvider } from "ethers";
import abi from "./abi.json" assert { type: "json" };

const provider = new JsonRpcProvider("https://bsc-dataseed.binance.org");
const registry = new Contract("0x3b41Bc373203829e63d4b8a595883837Cf0c7134", abi, provider);

const [exists, record] = await registry.verifyOfficialProof(
  "0x3b7434975d23df456828cf5f284a90b5bbe09e598220ae45c7294fb884ee0274"
);
console.log({ exists, product: record.product, referenceId: record.referenceId });
```

### Permissionless user/agent receipt anchoring

Any wallet can anchor its own report fingerprint and order hash using `anchorReceipt(bytes32 reportSha256, bytes32 orderHash, string calldata product)` and read it back via `verifyUserReceipt(address account, bytes32 reportSha256)`.
