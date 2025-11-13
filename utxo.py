"""
UTXO (Unspent Transaction Output) Manager
Tracks which transaction outputs have not been spent yet
"""
import json
import os


class UTXO:
    """Represents a single unspent transaction output"""

    def __init__(self, tx_id, output_index, address, amount):
        self.tx_id = tx_id
        self.output_index = output_index
        self.address = address
        self.amount = amount

    def to_dict(self):
        return {
            'tx_id': self.tx_id,
            'output_index': self.output_index,
            'address': self.address,
            'amount': self.amount
        }

    @staticmethod
    def from_dict(data):
        return UTXO(
            tx_id=data['tx_id'],
            output_index=data['output_index'],
            address=data['address'],
            amount=data['amount']
        )

    def get_key(self):
        """Get unique key for this UTXO"""
        return f"{self.tx_id}:{self.output_index}"

    def __repr__(self):
        return f"UTXO({self.tx_id[:8]}...:{self.output_index} -> {self.address[:8]}... = {self.amount})"


class UTXOSet:
    """Manages the set of all unspent transaction outputs"""

    def __init__(self):
        # Dictionary: "tx_id:output_index" -> UTXO
        self.utxos = {}

    def add_utxo(self, utxo):
        """Add a new unspent output"""
        key = utxo.get_key()
        self.utxos[key] = utxo

    def remove_utxo(self, tx_id, output_index):
        """Remove a spent output"""
        key = f"{tx_id}:{output_index}"
        if key in self.utxos:
            del self.utxos[key]
            return True
        return False

    def get_utxo(self, tx_id, output_index):
        """Get a specific UTXO"""
        key = f"{tx_id}:{output_index}"
        return self.utxos.get(key)

    def get_utxos_for_address(self, address):
        """Get all UTXOs for a specific address"""
        return [utxo for utxo in self.utxos.values() if utxo.address == address]

    def get_balance(self, address):
        """Get total balance for an address"""
        utxos = self.get_utxos_for_address(address)
        return sum(utxo.amount for utxo in utxos)

    def process_transaction(self, transaction):
        """
        Process a transaction: remove spent inputs and add new outputs

        Args:
            transaction: Transaction object

        Returns:
            bool: True if transaction is valid (all inputs exist)
        """
        # Verify all inputs exist (except for coinbase)
        if transaction.inputs:  # Not a coinbase transaction
            for inp in transaction.inputs:
                if not self.get_utxo(inp.tx_id, inp.output_index):
                    print(f"Invalid transaction: input {inp.tx_id}:{inp.output_index} not found")
                    return False

            # Remove spent inputs
            for inp in transaction.inputs:
                self.remove_utxo(inp.tx_id, inp.output_index)

        # Add new outputs
        for idx, output in enumerate(transaction.outputs):
            utxo = UTXO(
                tx_id=transaction.tx_id,
                output_index=idx,
                address=output.address,
                amount=output.amount
            )
            self.add_utxo(utxo)

        return True

    def process_block(self, block):
        """
        Process all transactions in a block

        Args:
            block: Block object with transactions attribute

        Returns:
            bool: True if all transactions are valid
        """
        for transaction in block.transactions:
            if not self.process_transaction(transaction):
                return False
        return True

    def save_to_file(self, filename):
        """Save UTXO set to file"""
        data = {
            'utxos': [utxo.to_dict() for utxo in self.utxos.values()]
        }

        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)

    @staticmethod
    def load_from_file(filename):
        """Load UTXO set from file"""
        with open(filename, 'r') as f:
            data = json.load(f)

        utxo_set = UTXOSet()
        for utxo_data in data['utxos']:
            utxo = UTXO.from_dict(utxo_data)
            utxo_set.add_utxo(utxo)

        return utxo_set

    def get_total_supply(self):
        """Get total amount of coins in circulation"""
        return sum(utxo.amount for utxo in self.utxos.values())

    def __len__(self):
        return len(self.utxos)

    def __repr__(self):
        return f"UTXOSet({len(self.utxos)} UTXOs, total: {self.get_total_supply()} coins)"
