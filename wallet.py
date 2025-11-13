"""
Bitcoin-style Wallet for managing keys and creating transactions
"""
import hashlib
from ecdsa import SigningKey, SECP256k1
import json
import os


class Wallet:
    """Wallet manages public/private key pairs and creates transactions"""

    def __init__(self, private_key=None):
        """Initialize wallet with existing private key or generate new one"""
        if private_key:
            self.private_key = SigningKey.from_string(private_key, curve=SECP256k1)
        else:
            # Generate new private key
            self.private_key = SigningKey.generate(curve=SECP256k1)

        self.public_key = self.private_key.get_verifying_key()

    def get_private_key_bytes(self):
        """Get private key as bytes"""
        return self.private_key.to_string()

    def get_public_key_bytes(self):
        """Get public key as bytes"""
        return self.public_key.to_string()

    def get_address(self):
        """
        Generate Bitcoin-style address from public key
        Address = RIPEMD160(SHA256(public_key))
        Simplified version using SHA256 twice
        """
        # First SHA256
        sha256_hash = hashlib.sha256(self.get_public_key_bytes()).digest()

        # Second SHA256 (simplified, Bitcoin uses RIPEMD160 here)
        address_hash = hashlib.sha256(sha256_hash).hexdigest()

        return address_hash

    def save_to_file(self, filename):
        """Save wallet to file"""
        wallet_data = {
            'private_key': self.get_private_key_bytes().hex(),
            'public_key': self.get_public_key_bytes().hex(),
            'address': self.get_address()
        }

        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w') as f:
            json.dump(wallet_data, f, indent=2)

        print(f"Wallet saved to {filename}")
        print(f"Address: {self.get_address()}")

    @staticmethod
    def load_from_file(filename):
        """Load wallet from file"""
        with open(filename, 'r') as f:
            wallet_data = json.load(f)

        private_key_bytes = bytes.fromhex(wallet_data['private_key'])
        return Wallet(private_key=private_key_bytes)

    def create_transaction(self, inputs, outputs):
        """
        Create a new transaction

        Args:
            inputs: List of dicts with 'tx_id' and 'output_index'
            outputs: List of dicts with 'address' and 'amount'

        Returns:
            Transaction object
        """
        from transaction import Transaction, TransactionInput, TransactionOutput

        # Create transaction inputs
        tx_inputs = [
            TransactionInput(inp['tx_id'], inp['output_index'])
            for inp in inputs
        ]

        # Create transaction outputs
        tx_outputs = [
            TransactionOutput(out['address'], out['amount'])
            for out in outputs
        ]

        # Create transaction
        tx = Transaction(inputs=tx_inputs, outputs=tx_outputs)

        # Sign all inputs
        for i in range(len(tx_inputs)):
            tx.sign_input(i, self.get_private_key_bytes())

        # Recalculate transaction ID after signing
        tx.tx_id = tx.calculate_hash()

        return tx

    def __repr__(self):
        return f"Wallet(address={self.get_address()[:16]}...)"


def create_wallet(name="default"):
    """Helper function to create and save a new wallet"""
    wallet = Wallet()
    filename = f"wallets/{name}_wallet.json"
    wallet.save_to_file(filename)
    return wallet


def load_wallet(name="default"):
    """Helper function to load an existing wallet"""
    filename = f"wallets/{name}_wallet.json"
    return Wallet.load_from_file(filename)
