# Kryptie v8.6

**Bulk Crypto Wallet Inspector** — check balances, NFTs, DeFi positions and transaction history across 65+ chains from a list of wallets, mnemonics or private keys.

```
 ██╗  ██╗██████╗ ██╗   ██╗██████╗ ████████╗██╗███████╗
 ██║ ██╔╝██╔══██╗╚██╗ ██╔╝██╔══██╗╚══██╔══╝██║██╔════╝
 █████╔╝ ██████╔╝ ╚████╔╝ ██████╔╝   ██║   ██║█████╗
 ██╔═██╗ ██╔══██╗  ╚██╔╝  ██╔═══╝    ██║   ██║██╔══╝
 ██║  ██╗██║  ██║   ██║   ██║        ██║   ██║███████╗
 ╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝   ╚═╝        ╚═╝   ╚═╝╚══════╝
```

## Features

- **EVM (65+ chains)** — Ethereum, BSC, Polygon, Arbitrum, Optimism, Base, Avalanche + more via Zerion
- **Solana** — native SOL + all SPL tokens (Token + Token-2022) via Helius RPC + Jupiter prices
- **Bitcoin** — balance + history via blockchain.info / Blockstream fallback
- **Tron** — TRX + TRC-20 via Tronscan
- **DeFi positions** — Aave deposits, Uniswap LP, staked tokens, borrowed (via Zerion)
- **NFTs** — EVM (Ankr) + Solana (Helius DAS)
- **Transaction history** — 1 year, EVM (Moralis) + Solana (Helius) + BTC
- **BIP39 autocorrect** — fixes typos in mnemonics (only on invalid words, checksum validated)
- **Spam filter** — blocks airdrop/phishing tokens, domain-name tokens, dust inflation

## Input Formats (`wallets.txt`)

| Format | Example |
|--------|---------|
| 12-24 word mnemonic | `abandon ability able about...` |
| EVM private key | `0xabc123...` (64 hex) |
| EVM address | `0x742d35Cc...` |
| Solana address | `9WzDXwBb...` |
| Bitcoin address | `bc1qar0sr...` |
| Tron address | `TN3W4H6r...` |

Words can be split across multiple lines — they are auto-joined.

## Output Files

| File | Contents |
|------|----------|
| `kryptie_report.csv` | Per-chain token balances |
| `kryptie_HITS.csv` | Only wallets with balance/activity |
| `kryptie_nfts.csv` | All NFTs found |
| `kryptie_history.csv` | Transaction history (1 year) |
| `kryptie_summary.csv` | Full PnL summary per wallet |
| `kryptie_defi.csv` | DeFi positions (deposits, staking, LP) |

## Setup

```bash
# Clone
git clone https://github.com/YOUR_USERNAME/kryptie.git
cd kryptie

# Install dependencies (only 3 packages needed)
pip install eth-account requests cryptography

# Add your wallets
cp wallets.example.txt wallets.txt
nano wallets.txt   # add your entries

# Run
python3 kryptie.py
```

## API Keys

Edit the `CONFIG` section at the top of `kryptie.py`:

| Variable | Service | Free tier |
|----------|---------|-----------|
| `ANKR_KEY` | [Ankr](https://www.ankr.com/rpc/) | 30M req/month |
| `HELIUS_KEY` | [Helius](https://helius.dev) | 100k credits/month |
| `MORALIS_KEY` | [Moralis](https://moralis.io) | 40k req/month |
| `ZERION_KEY` | [Zerion](https://developers.zerion.io) | 2000 req/day |

## How Balances Are Checked

```
EVM:
  Zerion API  → all token balances (50+ chains, CoinGecko prices)
  Ankr API    → NFTs
  Moralis API → transaction history

Solana:
  Helius RPC  → native SOL balance (exact lamports)
  Helius RPC  → SPL token accounts (Token + Token-2022 programs)
  Jupiter API → real-time prices (same as Phantom)
  Birdeye API → fallback prices for unlisted tokens
  Helius DAS  → NFTs (compressed + standard)

Bitcoin:
  blockchain.info → balance + history
  Blockstream API → fallback

Tron:
  Tronscan API → TRX + TRC-20 balances
```

## Spam Filter

Automatically blocks:
- Tokens with domain names (`.org`, `.com`, `.io`, etc.)
- Airdrop/phishing keywords (`claim`, `visit`, `reward`, etc.)
- Dust inflation (tiny balance, huge fake USD)
- Massive supply unknown tokens (BSC spam classic)

## Disclaimer

This tool is for **personal wallet auditing only**. Only use it on wallets you own or have explicit permission to inspect. The authors are not responsible for any misuse.

## License

MIT
