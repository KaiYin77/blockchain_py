#!/usr/bin/env python3
"""
Simple Bitcoin Prototype Example

Demonstrates:
1. MINING - Mining blocks with proof-of-work
2. TRANSACTIONS - Creating and signing transactions
3. BROADCAST - Sharing blocks between nodes (simulated)

This is a simplified educational implementation of Bitcoin concepts.
"""

import os
import shutil
from wallet import Wallet
from transaction import Transaction, TransactionInput, TransactionOutput
from bitcoin_block import BitcoinBlock, BitcoinChain
from utxo import UTXOSet


class SimpleBitcoin:
    """Simplified Bitcoin implementation"""

    def __init__(self, difficulty=4):
        self.chain = BitcoinChain()
        self.utxo_set = UTXOSet()
        self.difficulty = difficulty
        self.mining_reward = 50  # Block reward

    def create_genesis_block(self, miner_address):
        """Create the first block in the blockchain"""
        print("\n" + "="*60)
        print("CREATING GENESIS BLOCK")
        print("="*60)

        # Create coinbase transaction (mining reward)
        coinbase = Transaction.create_coinbase(miner_address, self.mining_reward, 0)

        # Create genesis block
        genesis = BitcoinBlock(
            index=0,
            transactions=[coinbase],
            prev_hash="0" * 64,
            timestamp=0
        )

        # Mine the block
        genesis.mine(self.difficulty)

        # Add to chain
        self.chain.add_block(genesis)

        # Update UTXO set
        self.utxo_set.process_transaction(coinbase)

        print(f"Genesis block created!")
        print(f"Miner {miner_address[:16]}... received {self.mining_reward} coins")
        print(f"UTXO Set: {self.utxo_set}")

        return genesis

    def create_transaction(self, sender_wallet, recipient_address, amount):
        """
        Create a new transaction

        Args:
            sender_wallet: Wallet object of sender
            recipient_address: Address of recipient
            amount: Amount to send
        """
        print("\n" + "="*60)
        print("CREATING TRANSACTION")
        print("="*60)

        sender_address = sender_wallet.get_address()

        # Get UTXOs for sender
        sender_utxos = self.utxo_set.get_utxos_for_address(sender_address)
        sender_balance = sum(utxo.amount for utxo in sender_utxos)

        print(f"Sender: {sender_address[:16]}...")
        print(f"Balance: {sender_balance} coins")
        print(f"Sending: {amount} coins")
        print(f"To: {recipient_address[:16]}...")

        if sender_balance < amount:
            print(f"ERROR: Insufficient balance!")
            return None

        # Select UTXOs to spend (simple: use first UTXO that covers amount)
        # In practice, you'd implement coin selection algorithm
        inputs_data = []
        inputs_total = 0

        for utxo in sender_utxos:
            inputs_data.append({
                'tx_id': utxo.tx_id,
                'output_index': utxo.output_index
            })
            inputs_total += utxo.amount
            if inputs_total >= amount:
                break

        # Create outputs
        outputs_data = [
            {'address': recipient_address, 'amount': amount}
        ]

        # Add change output if necessary
        change = inputs_total - amount
        if change > 0:
            outputs_data.append({'address': sender_address, 'amount': change})
            print(f"Change: {change} coins back to sender")

        # Create and sign transaction
        tx = sender_wallet.create_transaction(inputs_data, outputs_data)

        print(f"Transaction created: {tx.tx_id[:16]}...")
        print(f"Inputs: {len(tx.inputs)}, Outputs: {len(tx.outputs)}")

        # Verify signatures
        if tx.verify_all_signatures():
            print("✓ All signatures verified")
        else:
            print("✗ Signature verification failed!")
            return None

        return tx

    def mine_block(self, miner_address, transactions):
        """
        Mine a new block with given transactions

        Args:
            miner_address: Address to receive mining reward
            transactions: List of transactions to include
        """
        print("\n" + "="*60)
        print("MINING NEW BLOCK")
        print("="*60)

        latest_block = self.chain.get_latest_block()
        new_index = latest_block.index + 1

        # Create coinbase transaction (mining reward)
        coinbase = Transaction.create_coinbase(miner_address, self.mining_reward, new_index)

        # Add coinbase as first transaction
        all_transactions = [coinbase] + transactions

        print(f"Block index: {new_index}")
        print(f"Transactions: {len(all_transactions)} (1 coinbase + {len(transactions)} regular)")
        print(f"Previous hash: {latest_block.hash[:16]}...")

        # Create new block
        new_block = BitcoinBlock(
            index=new_index,
            transactions=all_transactions,
            prev_hash=latest_block.hash
        )

        # Mine the block (Proof of Work)
        new_block.mine(self.difficulty)

        # Validate block
        if not new_block.is_valid(self.difficulty):
            print("ERROR: Mined block is invalid!")
            return None

        # Add to chain
        self.chain.add_block(new_block)

        # Update UTXO set
        for tx in all_transactions:
            if not self.utxo_set.process_transaction(tx):
                print(f"ERROR: Transaction {tx.tx_id} failed UTXO validation")
                return None

        print(f"✓ Block mined and added to chain!")
        print(f"UTXO Set: {self.utxo_set}")

        return new_block

    def broadcast_block(self, block):
        """
        Simulate broadcasting block to network
        In real implementation, this would send to peer nodes
        """
        print("\n" + "="*60)
        print("BROADCASTING BLOCK")
        print("="*60)

        print(f"Broadcasting block #{block.index}")
        print(f"Hash: {block.hash}")
        print(f"Transactions: {len(block.transactions)}")

        # Simulate: save to broadcast directory
        broadcast_dir = "bitcoin_chaindata/broadcast/"
        os.makedirs(broadcast_dir, exist_ok=True)

        filename = f"{broadcast_dir}block_{block.index}_{block.hash[:8]}.json"
        block.save_to_file(broadcast_dir)

        print(f"✓ Block broadcasted to network (saved to {filename})")

    def receive_block(self, block):
        """
        Receive a block from another node (simulated)
        Validates and adds to chain if valid
        """
        print("\n" + "="*60)
        print("RECEIVING BLOCK FROM NETWORK")
        print("="*60)

        print(f"Received block #{block.index}")
        print(f"Hash: {block.hash}")

        # Validate block
        if not block.is_valid(self.difficulty):
            print("✗ Block validation failed - rejected")
            return False

        # Check if it fits in our chain
        latest = self.chain.get_latest_block()
        if block.index != latest.index + 1:
            print(f"✗ Block index mismatch - expected {latest.index + 1}, got {block.index}")
            return False

        if block.prev_hash != latest.hash:
            print(f"✗ Previous hash mismatch - rejected")
            return False

        # Add to chain and update UTXO set
        self.chain.add_block(block)
        for tx in block.transactions:
            self.utxo_set.process_transaction(tx)

        print("✓ Block accepted and added to chain")
        return True

    def print_blockchain(self):
        """Print blockchain summary"""
        print("\n" + "="*60)
        print("BLOCKCHAIN SUMMARY")
        print("="*60)

        print(f"Total blocks: {len(self.chain)}")
        print(f"Total UTXOs: {len(self.utxo_set)}")
        print(f"Total supply: {self.utxo_set.get_total_supply()} coins")
        print(f"Valid chain: {self.chain.is_valid(self.difficulty)}")

        print("\nBlocks:")
        for block in self.chain.blocks:
            print(f"  Block {block.index}: {block.hash[:16]}... ({len(block.transactions)} txs)")

    def get_balance(self, address):
        """Get balance for an address"""
        return self.utxo_set.get_balance(address)


def main():
    """Main demonstration of Bitcoin prototype"""

    print("\n" + "="*60)
    print("BITCOIN PROTOTYPE DEMONSTRATION")
    print("="*60)
    print("\nThis demonstrates:")
    print("  1. MINING - Proof of Work consensus")
    print("  2. TRANSACTIONS - Signed transactions with UTXO model")
    print("  3. BROADCAST - Block propagation (simulated)")
    print("="*60)

    # Clean up previous data
    if os.path.exists("bitcoin_chaindata"):
        shutil.rmtree("bitcoin_chaindata")
    if os.path.exists("wallets"):
        shutil.rmtree("wallets")

    # Create Bitcoin instance
    bitcoin = SimpleBitcoin(difficulty=4)

    # Create wallets
    print("\nCreating wallets...")
    alice = Wallet()
    bob = Wallet()
    charlie = Wallet()

    alice.save_to_file("wallets/alice_wallet.json")
    bob.save_to_file("wallets/bob_wallet.json")
    charlie.save_to_file("wallets/charlie_wallet.json")

    print(f"Alice's address: {alice.get_address()}")
    print(f"Bob's address: {bob.get_address()}")
    print(f"Charlie's address: {charlie.get_address()}")

    # ========================================
    # 1. MINING: Create genesis block
    # ========================================
    bitcoin.create_genesis_block(alice.get_address())

    # ========================================
    # 2. TRANSACTIONS: Alice sends to Bob
    # ========================================
    tx1 = bitcoin.create_transaction(alice, bob.get_address(), 30)

    if tx1:
        # 3. MINING: Mine block with transaction
        block1 = bitcoin.mine_block(alice.get_address(), [tx1])

        if block1:
            # 4. BROADCAST: Broadcast the block
            bitcoin.broadcast_block(block1)

    # ========================================
    # Multiple transactions
    # ========================================

    # Alice sends to Charlie
    tx2 = bitcoin.create_transaction(alice, charlie.get_address(), 10)

    # Bob sends to Charlie
    tx3 = bitcoin.create_transaction(bob, charlie.get_address(), 5)

    if tx2 and tx3:
        # Mine block with multiple transactions
        block2 = bitcoin.mine_block(bob.get_address(), [tx2, tx3])

        if block2:
            bitcoin.broadcast_block(block2)

    # ========================================
    # Print final state
    # ========================================
    bitcoin.print_blockchain()

    print("\n" + "="*60)
    print("FINAL BALANCES")
    print("="*60)
    print(f"Alice: {bitcoin.get_balance(alice.get_address())} coins")
    print(f"Bob: {bitcoin.get_balance(bob.get_address())} coins")
    print(f"Charlie: {bitcoin.get_balance(charlie.get_address())} coins")

    # Save blockchain
    print("\n" + "="*60)
    print("SAVING BLOCKCHAIN")
    print("="*60)
    bitcoin.chain.save_to_directory("bitcoin_chaindata/")
    bitcoin.utxo_set.save_to_file("bitcoin_chaindata/utxo_set.json")

    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE!")
    print("="*60)
    print("\nYou have successfully demonstrated:")
    print("  ✓ MINING - Mined 3 blocks with proof-of-work")
    print("  ✓ TRANSACTIONS - Created and signed 3 transactions")
    print("  ✓ BROADCAST - Broadcasted blocks to network")
    print("\nBlockchain data saved to: bitcoin_chaindata/")
    print("Wallet data saved to: wallets/")


if __name__ == "__main__":
    main()
