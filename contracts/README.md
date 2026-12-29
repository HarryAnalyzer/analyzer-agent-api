# AnalyzerBacktestProofRegistry (BNB Smart Chain, Robinhood Chain & Arbitrum One)

Append-only, **zero-custody** SHA-256 fingerprint registry for deterministic Analyzer Finance signals, strategy backtests, and 250-combo TP/SL optimizations.

- Zero `payable` functions, zero `receive`/`fallback`, zero token transfers, zero external calls, zero upgradeability.
- License: **MIT**
- Source: [`AnalyzerBacktestProofRegistry.sol`](./AnalyzerBacktestProofRegistry.sol)
- ABI: [`abi.json`](./abi.json)
- Standard JSON Input: [`standard-json-input.json`](./standard-json-input.json)
- Deployment Metadata: [`deployments.json`](./deployments.json)

## Live Deployments

| Network | Contract Address | Deploy Block | Official Proofs | Sourcify |
|---|---|---:|---:|---|
| **Robinhood Chain (`eip155:4663`)** | [`0x615a643c712F5E1f45424273A5df98BF4e88fA13`](https://robinhoodchain.blockscout.com/address/0x615a643c712F5E1f45424273A5df98BF4e88fA13) | `148713041` | `3` | [`exact_match`](https://sourcify.dev/#/lookup/0x615a643c712F5E1f45424273A5df98BF4e88fA13) |
| **Arbitrum One (`eip155:42161`)** | [`0xdc0fD3CD9038e91357aD2baEecfe9763058A50d2`](https://arbiscan.io/address/0xdc0fD3CD9038e91357aD2baEecfe9763058A50d2) | `537589568` | `3` | [`exact_match`](https://sourcify.dev/#/lookup/0xdc0fD3CD9038e91357aD2baEecfe9763058A50d2) |
| **BNB Smart Chain (`eip155:56`)** | [`0x3b41Bc373203829e63d4b8a595883837Cf0c7134`](https://bscscan.com/address/0x3b41Bc373203829e63d4b8a595883837Cf0c7134) | `141577628` | `3` | [`exact_match`](https://sourcify.dev/#/lookup/0x3b41Bc373203829e63d4b8a595883837Cf0c7134) |

### Shared Compilation & Ownership

| Field | Value |
|---|---|
| Owner (`OWNER` constant) | `0x46f0Dd464C7884dB16d0eC46F779971CfE132f99` |
| Compiler | `0.8.26+commit.8a97fa7a` |
| Optimizer | Enabled (`200` runs) |
| EVM Version | `paris` |
| Constructor Arguments | None |

### Deployment & Seed Transactions

- **Robinhood Chain (`eip155:4663`):** Deploy [`0x4b34f5de…6612c6`](https://robinhoodchain.blockscout.com/tx/0x4b34f5de14dfc6f7dcdfe67cdc60db2c643d402d28b34dc7a0119b917f6612c6) · Seed 3 samples [`0x260effee…1a95e1`](https://robinhoodchain.blockscout.com/tx/0x260effee4632bec210ca7a9aa8b6cec51bdeab82edf60307b50e49ef451a95e1)
- **Arbitrum One (`eip155:42161`):** Deploy [`0x8c8f3c25…d41c6b2`](https://arbiscan.io/tx/0x8c8f3c25bc3dc2b0fc17ec959846d28a9eac3bfacdb230b735ff71742d41c6b2) · Seed 3 samples [`0x3c023091…28e97da`](https://arbiscan.io/tx/0x3c023091dfb40c1058cdadfaec5d5628ee21dabb6d962fd2dd55f899f28e97da)
- **BNB Smart Chain (`eip155:56`):** Deploy [`0x15066ae1…bf677f`](https://bscscan.com/tx/0x15066ae1d0e4f0fc3dadfe19c0e223f46aadf25d221eb31c005d0f82d4bf677f) · Seed 3 samples [`0x02187d38…b33f6c`](https://bscscan.com/tx/0x02187d386ebbc2f4b2b1d48fc13c646bf202962c2aaa0b29ab88114838b33f6c)

## Anchored Official Sample Proofs (All 3 Chains)

All three SHA-256 fingerprints match the live free samples served by `https://analyzer.finance/api/v1/agent-sales/samples`:

| Reference ID | Product | `reportSha256` |
|---|---|---|
| `optimization-sample-1` | `optimization` | `0xdfa78c4aeebcce68e871c734d5decbbb585aae3187076adbde25a11f8ccf6067` |
| `backtest-sample-1` | `backtest` | `0x3b7434975d23df456828cf5f284a90b5bbe09e598220ae45c7294fb884ee0274` |
| `signal-sample-1` | `signal` | `0xcadeab54a734a8fc09ad44d64547b8b965ff6d5588871ba96979c6b0aefd663c` |

## Live Anchored User Receipts (`anchorReceipt`, Verified On-Chain)

| Network | Order ID | `reportSha256` | Anchor Tx |
|---|---|---|---|
| **Robinhood Chain (`4663`)** | `bc705da6-dc04-4c0e-8d62-52b9622d4d04` | `0xcfae0c3dbd46cc3c566e3ea02a13d227116331f5ea418255a67758008c0c7230` | [`0x528e2820…9fb9f74`](https://robinhoodchain.blockscout.com/tx/0x528e28203bf8fe68095f445bb6a3b1728c2bb6ad3ced24cd065d885539fb9f74) (Block `148713217`) |
| **Arbitrum One (`42161`)** | `50049b89-a155-4275-b14a-a089b2d3dca3` | `0xfcf394d4968d3ef4ff2f2f4dc26c5603f7cc531fca36af4f755de1330f17aa13` | [`0xcf173739…d1b306e`](https://arbiscan.io/tx/0xcf17373934e56445c99cfb571ebef3e310c13791b4161a8c300d8e116d1b306e) (Block `537590749`) |

## Verify or Anchor a Receipt

### Read an official proof (`ethers` v6)

```js
import { Contract, JsonRpcProvider } from "ethers";
import abi from "./abi.json" assert { type: "json" };

// Switch RPC and address for any of the 3 deployments:
// - Robinhood Chain: https://rpc.mainnet.chain.robinhood.com  | 0x615a643c712F5E1f45424273A5df98BF4e88fA13
// - Arbitrum One:    https://arb1.arbitrum.io/rpc              | 0xdc0fD3CD9038e91357aD2baEecfe9763058A50d2
// - BNB Smart Chain: https://bsc-dataseed.binance.org          | 0x3b41Bc373203829e63d4b8a595883837Cf0c7134
const provider = new JsonRpcProvider("https://rpc.mainnet.chain.robinhood.com");
const registry = new Contract("0x615a643c712F5E1f45424273A5df98BF4e88fA13", abi, provider);

const [exists, record] = await registry.verifyOfficialProof(
  "0x3b7434975d23df456828cf5f284a90b5bbe09e598220ae45c7294fb884ee0274"
);
console.log({ exists, product: record.product, referenceId: record.referenceId });
```

### Permissionless user/agent receipt anchoring

Any wallet can anchor its own report fingerprint and order hash using `anchorReceipt(bytes32 reportSha256, bytes32 orderHash, string calldata product)` and read it back via `verifyUserReceipt(address account, bytes32 reportSha256)`.
