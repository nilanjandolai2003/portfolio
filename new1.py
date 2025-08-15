from web3 import Web3

# Connect to the Ethereum network
w3 = Web3(Web3.HTTPProvider('https://eth-sepolia.g.alchemy.com/v2/AoanVZ-YayU1-aHDlbSmy'))

# Get block by number
block_number = "latest"  # Replace with the desired block number or use 'latest'
block = w3.eth.get_block(block_number)

print(block)