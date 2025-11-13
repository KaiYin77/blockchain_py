"""
Bitcoin-style Block with transaction support
"""
import hashlib
import json
import time
from transaction import Transaction


class BitcoinBlock:
    """Block that contains transactions instead of arbitrary data"""

    def __init__(self, index, transactions, prev_hash, nonce=0, timestamp=None, hash_val=None):
        self.index = index
        self.transactions = transactions  # List of Transaction objects
        self.prev_hash = prev_hash
        self.nonce = nonce
        self.timestamp = timestamp or time.time()
        self.hash = hash_val or self.calculate_hash()

    def calculate_hash(self):
        """Calculate block hash including all transactions"""
        block_data = {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'prev_hash': self.prev_hash,
            'nonce': self.nonce
        }
        block_string = json.dumps(block_data, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine(self, difficulty=5):
        """
        Mine the block by finding a valid nonce (Proof of Work)

        Args:
            difficulty: Number of leading zeros required in hash
        """
        target = '0' * difficulty
        print(f"Mining block {self.index} with {len(self.transactions)} transactions...")

        start_time = time.time()
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()

            # Progress indicator
            if self.nonce % 100000 == 0:
                print(f"  Tried {self.nonce} nonces...")

        elapsed = time.time() - start_time
        print(f"Block mined! Hash: {self.hash}")
        print(f"Nonce: {self.nonce}, Time: {elapsed:.2f}s")

    def is_valid(self, difficulty=5):
        """Check if block is valid"""
        target = '0' * difficulty

        # Check hash has correct number of leading zeros
        if not self.hash.startswith(target):
            return False

        # Check hash is correct
        if self.hash != self.calculate_hash():
            return False

        # Verify all transaction signatures
        for tx in self.transactions:
            if not tx.verify_all_signatures():
                return False

        return True

    def get_merkle_root(self):
        """
        Calculate Merkle root of transactions (simplified version)
        In a full implementation, this would build a Merkle tree
        """
        if not self.transactions:
            return hashlib.sha256(b'').hexdigest()

        # Simplified: hash of all transaction IDs concatenated
        tx_hashes = ''.join([tx.tx_id for tx in self.transactions])
        return hashlib.sha256(tx_hashes.encode()).hexdigest()

    def to_dict(self):
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'prev_hash': self.prev_hash,
            'nonce': self.nonce,
            'hash': self.hash
        }

    @staticmethod
    def from_dict(data):
        transactions = [Transaction.from_dict(tx) for tx in data['transactions']]
        return BitcoinBlock(
            index=data['index'],
            transactions=transactions,
            prev_hash=data['prev_hash'],
            nonce=data['nonce'],
            timestamp=data['timestamp'],
            hash_val=data['hash']
        )

    def save_to_file(self, directory='bitcoin_chaindata/'):
        """Save block to file"""
        import os
        os.makedirs(directory, exist_ok=True)

        filename = f"{directory}{self.index}.json"
        with open(filename, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)

        print(f"Block saved to {filename}")

    @staticmethod
    def load_from_file(filename):
        """Load block from file"""
        with open(filename, 'r') as f:
            data = json.load(f)
        return BitcoinBlock.from_dict(data)

    def __repr__(self):
        return f"BitcoinBlock(#{self.index}, {len(self.transactions)} txs, hash={self.hash[:16]}...)"


class BitcoinChain:
    """Blockchain that manages Bitcoin-style blocks"""

    def __init__(self):
        self.blocks = []

    def add_block(self, block):
        """Add a block to the chain"""
        self.blocks.append(block)

    def get_latest_block(self):
        """Get the most recent block"""
        if not self.blocks:
            return None
        return self.blocks[-1]

    def is_valid(self, difficulty=5):
        """Validate the entire blockchain"""
        for i, block in enumerate(self.blocks):
            # Check block is valid
            if not block.is_valid(difficulty):
                print(f"Block {i} is invalid")
                return False

            # Check link to previous block (skip genesis)
            if i > 0:
                if block.prev_hash != self.blocks[i-1].hash:
                    print(f"Block {i} has invalid previous hash")
                    return False

                if block.index != self.blocks[i-1].index + 1:
                    print(f"Block {i} has invalid index")
                    return False

        return True

    def save_to_directory(self, directory='bitcoin_chaindata/'):
        """Save all blocks to directory"""
        import os
        os.makedirs(directory, exist_ok=True)

        for block in self.blocks:
            block.save_to_file(directory)

        print(f"Saved {len(self.blocks)} blocks to {directory}")

    @staticmethod
    def load_from_directory(directory='bitcoin_chaindata/'):
        """Load blockchain from directory"""
        import os
        import glob

        chain = BitcoinChain()

        # Get all block files and sort by index
        block_files = glob.glob(f"{directory}*.json")
        block_files.sort(key=lambda x: int(os.path.basename(x).replace('.json', '')))

        for filename in block_files:
            block = BitcoinBlock.load_from_file(filename)
            chain.add_block(block)

        print(f"Loaded {len(chain.blocks)} blocks from {directory}")
        return chain

    def __len__(self):
        return len(self.blocks)

    def __repr__(self):
        return f"BitcoinChain({len(self.blocks)} blocks)"
