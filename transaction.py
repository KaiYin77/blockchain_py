"""
Bitcoin-style Transaction with ECDSA signatures
"""
import hashlib
import json
from ecdsa import SigningKey, VerifyingKey, SECP256k1
import time


class TransactionInput:
    """Input referencing a previous transaction output"""
    def __init__(self, tx_id, output_index, signature=None, public_key=None):
        self.tx_id = tx_id  # Hash of the previous transaction
        self.output_index = output_index  # Index of the output in that transaction
        self.signature = signature  # Digital signature
        self.public_key = public_key  # Public key to verify signature

    def to_dict(self):
        return {
            'tx_id': self.tx_id,
            'output_index': self.output_index,
            'signature': self.signature.hex() if self.signature else None,
            'public_key': self.public_key.hex() if self.public_key else None
        }

    @staticmethod
    def from_dict(data):
        return TransactionInput(
            tx_id=data['tx_id'],
            output_index=data['output_index'],
            signature=bytes.fromhex(data['signature']) if data.get('signature') else None,
            public_key=bytes.fromhex(data['public_key']) if data.get('public_key') else None
        )


class TransactionOutput:
    """Output that can be spent in future transactions"""
    def __init__(self, address, amount):
        self.address = address  # Recipient's address (hash of public key)
        self.amount = amount  # Amount of coins

    def to_dict(self):
        return {
            'address': self.address,
            'amount': self.amount
        }

    @staticmethod
    def from_dict(data):
        return TransactionOutput(
            address=data['address'],
            amount=data['amount']
        )


class Transaction:
    """Bitcoin-style transaction with inputs, outputs, and signatures"""
    def __init__(self, inputs=None, outputs=None, tx_id=None, timestamp=None):
        self.inputs = inputs or []  # List of TransactionInput
        self.outputs = outputs or []  # List of TransactionOutput
        self.timestamp = timestamp or time.time()
        self.tx_id = tx_id or self.calculate_hash()

    def calculate_hash(self):
        """Calculate transaction hash (ID)"""
        # Hash the transaction data (excluding signatures)
        tx_data = {
            'inputs': [{'tx_id': inp.tx_id, 'output_index': inp.output_index} for inp in self.inputs],
            'outputs': [out.to_dict() for out in self.outputs],
            'timestamp': self.timestamp
        }
        tx_string = json.dumps(tx_data, sort_keys=True)
        return hashlib.sha256(tx_string.encode()).hexdigest()

    def get_signing_data(self):
        """Get data to be signed (without signatures)"""
        tx_data = {
            'inputs': [{'tx_id': inp.tx_id, 'output_index': inp.output_index} for inp in self.inputs],
            'outputs': [out.to_dict() for out in self.outputs],
            'timestamp': self.timestamp
        }
        return json.dumps(tx_data, sort_keys=True).encode()

    def sign_input(self, input_index, private_key_bytes):
        """Sign a specific input with a private key"""
        if input_index >= len(self.inputs):
            raise IndexError("Input index out of range")

        # Create signing key from bytes
        signing_key = SigningKey.from_string(private_key_bytes, curve=SECP256k1)

        # Sign the transaction data
        data_to_sign = self.get_signing_data()
        signature = signing_key.sign(data_to_sign)

        # Store signature and public key in the input
        self.inputs[input_index].signature = signature
        self.inputs[input_index].public_key = signing_key.get_verifying_key().to_string()

    def verify_input_signature(self, input_index):
        """Verify the signature of a specific input"""
        if input_index >= len(self.inputs):
            return False

        inp = self.inputs[input_index]
        if not inp.signature or not inp.public_key:
            return False

        try:
            # Create verifying key from public key bytes
            verifying_key = VerifyingKey.from_string(inp.public_key, curve=SECP256k1)

            # Verify the signature
            data_to_verify = self.get_signing_data()
            verifying_key.verify(inp.signature, data_to_verify)
            return True
        except Exception:
            return False

    def verify_all_signatures(self):
        """Verify all input signatures"""
        if not self.inputs:
            return True  # Coinbase transaction has no inputs
        return all(self.verify_input_signature(i) for i in range(len(self.inputs)))

    def get_input_sum(self):
        """Get total amount from inputs (requires UTXO lookup)"""
        # This would require access to the blockchain to look up input values
        # For now, we'll need to pass this information separately
        pass

    def get_output_sum(self):
        """Get total amount sent to outputs"""
        return sum(out.amount for out in self.outputs)

    def to_dict(self):
        return {
            'tx_id': self.tx_id,
            'timestamp': self.timestamp,
            'inputs': [inp.to_dict() for inp in self.inputs],
            'outputs': [out.to_dict() for out in self.outputs]
        }

    @staticmethod
    def from_dict(data):
        return Transaction(
            inputs=[TransactionInput.from_dict(inp) for inp in data['inputs']],
            outputs=[TransactionOutput.from_dict(out) for out in data['outputs']],
            tx_id=data.get('tx_id'),
            timestamp=data.get('timestamp')
        )

    @staticmethod
    def create_coinbase(address, amount, block_height):
        """Create a coinbase transaction (mining reward)"""
        # Coinbase has no inputs, special tx_id
        output = TransactionOutput(address, amount)
        tx = Transaction(
            inputs=[],
            outputs=[output],
            timestamp=time.time()
        )
        # Special coinbase transaction ID
        tx.tx_id = hashlib.sha256(f"coinbase_{block_height}_{tx.timestamp}".encode()).hexdigest()
        return tx

    def __repr__(self):
        return f"Transaction({self.tx_id[:8]}... {len(self.inputs)} inputs, {len(self.outputs)} outputs)"
