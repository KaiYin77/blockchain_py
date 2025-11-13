# blockchain_py

## My first blockchain project implemented by python

- [x]  block.py
- [x]  mine.py
- [x]  node.py
- [x]  sync.py

---

## Bitcoin Prototype Example

A simplified Bitcoin implementation demonstrating the three core features:

1. **MINING** - Proof of Work consensus mechanism
2. **TRANSACTIONS** - Signed transactions with UTXO model
3. **BROADCAST** - Block propagation between nodes

### Features

- **Wallet Management**: ECDSA key pairs for secure transactions
- **Transaction Signing**: Digital signatures using elliptic curve cryptography
- **UTXO Model**: Unspent Transaction Output tracking (like Bitcoin)
- **Proof of Work**: SHA-256 based mining with configurable difficulty
- **Block Validation**: Full signature and hash verification
- **Coinbase Transactions**: Mining rewards for block creators

### Quick Start

#### 1. Install Dependencies

Using `uv` (recommended):
```bash
uv pip install -r requirements.txt
```

Or using pip:
```bash
pip install -r requirements.txt
```

#### 2. Run the Bitcoin Prototype

```bash
python3 bitcoin_example.py
```

This will demonstrate:
- Creating wallets for Alice, Bob, and Charlie
- Mining a genesis block with coinbase reward
- Creating signed transactions between users
- Mining blocks containing transactions
- Broadcasting blocks to the network (simulated)
- Validating the entire blockchain

### File Structure

**Bitcoin Prototype Files:**
- `transaction.py` - Transaction, TransactionInput, TransactionOutput classes with ECDSA signatures
- `wallet.py` - Wallet class for key management and transaction creation
- `utxo.py` - UTXO and UTXOSet classes for tracking unspent outputs
- `bitcoin_block.py` - BitcoinBlock and BitcoinChain classes with transaction support
- `bitcoin_example.py` - Complete demonstration of mining, transactions, and broadcasting

**Original Blockchain Files:**
- `block.py` - Basic block implementation
- `chain.py` - Blockchain management
- `mine.py` - Mining logic
- `node.py` - Flask-based node server
- `sync.py` - Blockchain synchronization
- `genesis.py` - Genesis block creation
- `config.py` - Configuration constants

### How It Works

#### 1. Mining

Blocks are mined using Proof of Work (SHA-256 hashing):
```python
bitcoin = SimpleBitcoin(difficulty=4)
bitcoin.create_genesis_block(miner_address)
```

The miner must find a nonce that produces a hash with the required number of leading zeros.

#### 2. Transactions

Transactions use the UTXO model:
```python
# Create a wallet
wallet = Wallet()

# Create a transaction
tx = wallet.create_transaction(
    inputs=[{'tx_id': '...', 'output_index': 0}],
    outputs=[{'address': recipient_address, 'amount': 30}]
)
```

Each transaction:
- References previous transaction outputs as inputs
- Creates new outputs that can be spent later
- Is signed with the sender's private key
- Can be verified using the sender's public key

#### 3. Broadcasting

Blocks are broadcasted to the network:
```python
block = bitcoin.mine_block(miner_address, [tx1, tx2])
bitcoin.broadcast_block(block)
```

### Example Output

```
CREATING GENESIS BLOCK
Mining block 0 with 1 transactions...
Block mined! Hash: 00004dfb40f7bc89...
Genesis block created!
Miner received 50 coins

CREATING TRANSACTION
Sender: 64aa6bc03515db90...
Sending: 30 coins to 8ae9fb9ef178d50d...
✓ All signatures verified

MINING NEW BLOCK
Block index: 1
Transactions: 2 (1 coinbase + 1 regular)
Block mined! Hash: 0000ec14b6914792...

FINAL BALANCES
Alice: 60 coins
Bob: 75 coins
Charlie: 15 coins
```

### Key Concepts

**UTXO (Unspent Transaction Output)**
- Each transaction output can only be spent once
- Inputs reference previous outputs
- Change is returned as a new output

**Coinbase Transaction**
- First transaction in each block
- Creates new coins (mining reward)
- Has no inputs, only outputs

**Digital Signatures**
- Transactions are signed with ECDSA (Elliptic Curve Digital Signature Algorithm)
- Uses SECP256k1 curve (same as Bitcoin)
- Prevents tampering and proves ownership

**Address Generation**
- Address = SHA256(SHA256(public_key))
- Simplified version of Bitcoin's address format

### Configuration

In `bitcoin_example.py`, you can adjust:
- `difficulty`: Number of leading zeros in block hash (default: 4)
- `mining_reward`: Coins rewarded for mining a block (default: 50)

### Data Storage

After running the example:
- `bitcoin_chaindata/` - Contains mined blocks
- `bitcoin_chaindata/broadcast/` - Contains broadcasted blocks
- `bitcoin_chaindata/utxo_set.json` - Current UTXO set
- `wallets/` - Wallet files with private/public keys

**⚠️ Warning**: Wallet files contain private keys. In a real implementation, these should be encrypted!

### Testing

Run the example to see all features in action:
```bash
python3 bitcoin_example.py
```

The script will:
1. Create 3 wallets (Alice, Bob, Charlie)
2. Mine genesis block (Alice gets 50 coins)
3. Alice sends 30 coins to Bob
4. Mine block with that transaction (Alice gets 50 more coins as mining reward)
5. Alice sends 10 coins to Charlie, Bob sends 5 coins to Charlie
6. Mine block with both transactions (Bob gets 50 coins as mining reward)
7. Display final balances and save blockchain

### Next Steps

To extend this prototype:
- Add a transaction pool (mempool)
- Implement peer-to-peer networking
- Add difficulty adjustment
- Implement Merkle trees for efficient verification
- Add transaction fees
- Create a REST API for the blockchain
- Build a simple wallet UI
