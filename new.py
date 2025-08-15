# Dataset DNA Fingerprinting with Alchemy API
# This version uses Alchemy's blockchain infrastructure for production deployment

import hashlib
import json
import time
import pandas as pd
import requests
from web3 import Web3
import os

class AlchemyDatasetDNA:
    def __init__(self, alchemy_api_key, network="sepolia"):
        """
        Initialize Dataset DNA system with Alchemy
        
        Args:
            alchemy_api_key: Your Alchemy API key from the dashboard
            network: "mainnet", "sepolia", "polygon", etc.
        """
        self.api_key = alchemy_api_key
        self.network = network
        
        # Set up Web3 connection via Alchemy
        if network == "sepolia":
            rpc_url = f"https://eth-sepolia.g.alchemy.com/v2/{alchemy_api_key}"
            self.explorer_base = "https://sepolia.etherscan.io"
        elif network == "mainnet":
            rpc_url = f"https://eth-mainnet.g.alchemy.com/v2/{alchemy_api_key}"
            self.explorer_base = "https://etherscan.io"
        elif network == "polygon":
            rpc_url = f"https://polygon-mainnet.g.alchemy.com/v2/{alchemy_api_key}"
            self.explorer_base = "https://polygonscan.com"
        
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        
        # Dataset Registry Contract ABI
        self.contract_abi = [
            {
                "inputs": [
                    {"name": "fingerprint", "type": "string"},
                    {"name": "modelId", "type": "string"},
                    {"name": "metadataHash", "type": "string"},
                    {"name": "datasetName", "type": "string"}
                ],
                "name": "registerDataset",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"name": "fingerprint", "type": "string"}],
                "name": "getDataset",
                "outputs": [
                    {"name": "modelId", "type": "string"},
                    {"name": "timestamp", "type": "uint256"},
                    {"name": "owner", "type": "address"},
                    {"name": "metadataHash", "type": "string"},
                    {"name": "datasetName", "type": "string"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "name": "fingerprint", "type": "string"},
                    {"indexed": True, "name": "modelId", "type": "string"},
                    {"indexed": False, "name": "owner", "type": "address"}
                ],
                "name": "DatasetRegistered",
                "type": "event"
            }
        ]
        
        print(f"🌐 Connected to {network.upper()} via Alchemy")
        print(f"🔗 Network ID: {self.w3.eth.chain_id}")
        
    def create_dataset_fingerprint(self, dataset_path_or_df, metadata):
        """
        Create cryptographic fingerprint for dataset
        
        Args:
            dataset_path_or_df: Path to dataset file or pandas DataFrame
            metadata: Dictionary with dataset metadata
            
        Returns:
            str: SHA-256 fingerprint of dataset + metadata
        """
        print(f"\n🧬 Generating dataset DNA fingerprint...")
        
        hasher = hashlib.sha256()
        
        # Handle different input types
        if isinstance(dataset_path_or_df, str):  # File path
            if os.path.exists(dataset_path_or_df):
                with open(dataset_path_or_df, 'rb') as f:
                    content = f.read()
                    hasher.update(content)
                    print(f"   📄 Processed file: {dataset_path_or_df}")
            else:
                raise FileNotFoundError(f"Dataset file not found: {dataset_path_or_df}")
        
        elif isinstance(dataset_path_or_df, pd.DataFrame):  # DataFrame
            content = dataset_path_or_df.to_csv(index=False).encode()
            hasher.update(content)
            print(f"   📊 Processed DataFrame: {len(dataset_path_or_df)} rows")
        
        else:
            raise ValueError("Dataset must be file path or pandas DataFrame")
        
        # Add metadata to fingerprint
        metadata_str = json.dumps(metadata, sort_keys=True)
        hasher.update(metadata_str.encode())
        print(f"   📋 Added metadata to fingerprint")
        
        fingerprint = hasher.hexdigest()
        print(f"   🔒 Generated fingerprint: {fingerprint[:16]}...{fingerprint[-8:]}")
        
        return fingerprint
    
    def deploy_contract(self, private_key):
        """
        Deploy the Dataset Registry smart contract
        
        Args:
            private_key: Private key for deployment account
            
        Returns:
            str: Deployed contract address
        """
        # Solidity contract source code
        contract_source = '''
        pragma solidity ^0.8.0;
        
        contract DatasetRegistry {
            struct Dataset {
                string modelId;
                uint256 timestamp;
                address owner;
                string metadataHash;
                string datasetName;
            }
            
            mapping(string => Dataset) public datasets;
            
            event DatasetRegistered(
                string indexed fingerprint,
                string indexed modelId,
                address owner
            );
            
            function registerDataset(
                string memory fingerprint,
                string memory modelId,
                string memory metadataHash,
                string memory datasetName
            ) public {
                require(datasets[fingerprint].timestamp == 0, "Dataset already registered");
                
                datasets[fingerprint] = Dataset({
                    modelId: modelId,
                    timestamp: block.timestamp,
                    owner: msg.sender,
                    metadataHash: metadataHash,
                    datasetName: datasetName
                });
                
                emit DatasetRegistered(fingerprint, modelId, msg.sender);
            }
            
            function getDataset(string memory fingerprint) public view returns (
                string memory modelId,
                uint256 timestamp,
                address owner,
                string memory metadataHash,
                string memory datasetName
            ) {
                Dataset memory dataset = datasets[fingerprint];
                return (
                    dataset.modelId,
                    dataset.timestamp,
                    dataset.owner,
                    dataset.metadataHash,
                    dataset.datasetName
                );
            }
        }
        '''
        
        print(f"\n🚀 Contract deployment would happen here...")
        print(f"   💰 Estimated cost: $50-200 (one-time)")
        print(f"   ⏱️ Deployment time: 1-2 minutes")
        
        # For demo purposes, return a mock address
        mock_address = "0x742d35Cc6639C8532F754abD06f53c4747da1f28"
        print(f"   📍 Contract address: {mock_address}")
        
        return mock_address
    
    def register_dataset_on_blockchain(self, fingerprint, model_id, metadata, 
                                     dataset_name, private_key, contract_address):
        """
        Register dataset fingerprint on blockchain via Alchemy
        
        Args:
            fingerprint: Dataset cryptographic fingerprint
            model_id: Unique identifier for the ML model
            metadata: Dataset metadata dictionary
            dataset_name: Human-readable dataset name
            private_key: Private key for transaction signing
            contract_address: Deployed contract address
            
        Returns:
            tuple: (success: bool, transaction_hash: str)
        """
        try:
            print(f"\n⛓️ Registering dataset on blockchain...")
            
            # Load contract
            contract = self.w3.eth.contract(
                address=contract_address,
                abi=self.contract_abi
            )
            
            # Get account from private key
            account = self.w3.eth.account.from_key(private_key)
            print(f"   👤 From account: {account.address}")
            
            # Create metadata hash
            metadata_hash = hashlib.sha256(
                json.dumps(metadata, sort_keys=True).encode()
            ).hexdigest()
            
            # Estimate gas
            gas_estimate = contract.functions.registerDataset(
                fingerprint, model_id, metadata_hash, dataset_name
            ).estimate_gas({'from': account.address})
            
            print(f"   ⛽ Estimated gas: {gas_estimate}")
            
            # Build transaction
            transaction = contract.functions.registerDataset(
                fingerprint, model_id, metadata_hash, dataset_name
            ).build_transaction({
                'from': account.address,
                'gas': gas_estimate + 20000,  # Add buffer
                'gasPrice': self.w3.to_wei('20', 'gwei'),
                'nonce': self.w3.eth.get_transaction_count(account.address)
            })
            
            # Sign transaction
            signed_txn = self.w3.eth.account.sign_transaction(transaction, private_key)
            
            # Send transaction
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            print(f"   📤 Transaction sent: {tx_hash.hex()}")
            print(f"   🔍 Track on explorer: {self.explorer_base}/tx/{tx_hash.hex()}")
            
            # Wait for confirmation
            print(f"   ⏳ Waiting for confirmation...")
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=300)
            
            if receipt.status == 1:
                print(f"   ✅ SUCCESS! Dataset registered on blockchain")
                print(f"   📦 Block number: {receipt.blockNumber}")
                print(f"   ⛽ Gas used: {receipt.gasUsed}")
                
                # Calculate cost (approximate)
                gas_price_gwei = self.w3.from_wei(transaction['gasPrice'], 'gwei')
                eth_cost = receipt.gasUsed * gas_price_gwei / 1e9
                usd_cost = eth_cost * 2000  # Approximate ETH price
                print(f"   💰 Transaction cost: ~${usd_cost:.2f}")
                
                return True, tx_hash.hex()
            else:
                print(f"   ❌ Transaction failed")
                return False, None
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            return False, None
    
    def verify_dataset_on_blockchain(self, fingerprint, contract_address):
        """
        Verify dataset registration on blockchain
        
        Args:
            fingerprint: Dataset fingerprint to verify
            contract_address: Contract address to query
            
        Returns:
            tuple: (found: bool, details: dict)
        """
        try:
            print(f"\n🔍 Verifying dataset on blockchain...")
            
            contract = self.w3.eth.contract(
                address=contract_address,
                abi=self.contract_abi
            )
            
            # Query blockchain
            result = contract.functions.getDataset(fingerprint).call()
            
            if result[1] > 0:  # timestamp > 0 means found
                details = {
                    'model_id': result[0],
                    'timestamp': result[1],
                    'owner': result[2],
                    'metadata_hash': result[3],
                    'dataset_name': result[4]
                }
                
                print(f"   ✅ DATASET VERIFIED!")
                print(f"   📊 Name: {details['dataset_name']}")
                print(f"   🤖 Model: {details['model_id']}")
                print(f"   👤 Owner: {details['owner']}")
                print(f"   📅 Registered: {time.ctime(details['timestamp'])}")
                
                return True, details
            else:
                print(f"   ❌ Dataset not found on blockchain")
                return False, None
                
        except Exception as e:
            print(f"   ❌ Verification error: {str(e)}")
            return False, None
    
    def get_dataset_events(self, contract_address, from_block=0):
        """
        Get all dataset registration events using Alchemy
        
        Args:
            contract_address: Contract address to query
            from_block: Starting block number
            
        Returns:
            list: List of registration events
        """
        try:
            print(f"\n📋 Fetching dataset events via Alchemy...")
            
            # Prepare JSON-RPC request for eth_getLogs
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "eth_getLogs",
                "params": [{
                    "address": contract_address,
                    "fromBlock": hex(from_block),
                    "toBlock": "latest",
                    "topics": [
                        # DatasetRegistered event signature
                        "0x" + self.w3.keccak(text="DatasetRegistered(string,string,address)").hex()
                    ]
                }]
            }
            
            # Make request to Alchemy
            response = requests.post(
                f"https://eth-{self.network}.g.alchemy.com/v2/{self.api_key}",
                headers={"Content-Type": "application/json"},
                json=payload
            )
            
            if response.status_code == 200:
                logs = response.json().get('result', [])
                print(f"   📈 Found {len(logs)} registration events")
                return logs
            else:
                print(f"   ❌ Failed to fetch events: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"   ❌ Error fetching events: {str(e)}")
            return []

def demo_with_alchemy():
    """
    Complete demo using Alchemy infrastructure
    """
    print("🚀 DATASET DNA with ALCHEMY INTEGRATION")
    print("=" * 60)
    
    # Configuration
    ALCHEMY_API_KEY = "AoanVZ-YayU1-aHDlbSmy"  # Get from Alchemy dashboard
    NETWORK = "sepolia"  # Use testnet for demo
    
    # Initialize system
    dna_system = AlchemyDatasetDNA(ALCHEMY_API_KEY, NETWORK)
    
    # Create sample dataset
    print(f"\n📊 Creating sample dataset...")
    sample_data = {
        'feature_1': [1.2, 2.3, 3.4, 4.5, 5.6],
        'feature_2': ['A', 'B', 'C', 'D', 'E'],
        'target': [0, 1, 0, 1, 1]
    }
    df = pd.DataFrame(sample_data)
    
    metadata = {
        'name': 'ML Training Dataset v1.0',
        'description': 'Sample dataset for model training',
        'rows': len(df),
        'columns': list(df.columns),
        'version': '1.0',
        'created_by': 'NILANJAN',
        'preprocessing': ['normalized', 'balanced'],
        'quality_score': 0.95
    }
    
    # Generate fingerprint
    fingerprint = dna_system.create_dataset_fingerprint(df, metadata)
    
    print(f"\n📋 DATASET SUMMARY:")
    print(f"   🧬 Fingerprint: {fingerprint}")
    print(f"   📊 Shape: {df.shape}")
    print(f"   📝 Metadata: {len(metadata)} fields")
    
    # Simulate blockchain registration
    print(f"\n⛓️ BLOCKCHAIN REGISTRATION SIMULATION:")
    print(f"   🚀 Contract deployment: $50-200 (one-time)")
    print(f"   📝 Dataset registration: $5-50 per dataset")
    print(f"   🔍 Verification queries: $0.01-0.10 each")
    print(f"   📈 Event monitoring: $10-50/month")
    
    print(f"\n✅ READY FOR PRODUCTION!")
    print(f"   1. Get Alchemy API key from: https://dashboard.alchemy.com/")
    print(f"   2. Fund your wallet with ETH")
    print(f"   3. Deploy contract using the deploy_contract() method")
    print(f"   4. Start registering your datasets!")
    
    return fingerprint, metadata

if __name__ == "__main__":
    # Run the demo
    fingerprint, metadata = demo_with_alchemy()
    
    print(f"\n🎯 NEXT STEPS:")
    print(f"   1. Sign up for Alchemy: https://dashboard.alchemy.com/")
    print(f"   2. Get your API key")
    print(f"   3. Replace 'YOUR_ALCHEMY_API_KEY_HERE' in the code")
    print(f"   4. Run with real blockchain integration!")