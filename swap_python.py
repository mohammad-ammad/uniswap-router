import os
import time
import json
from decimal import Decimal
from typing import Optional, Dict, Any
from web3 import Web3
from eth_account import Account
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv()

class UniswapSwapperPython:
    """
    Python implementation of Uniswap token swapper
    Equivalent to the Node.js version but using Python libraries
    """
    
    def __init__(self):
        self.w3: Optional[Web3] = None
        self.account: Optional[Account] = None
        self.wallet_address: Optional[str] = None
        self.initialized = False
        
        # Sepolia Testnet Configuration
        self.CHAIN_ID = 11155111  # Sepolia Chain ID
        
        # Token addresses on Sepolia testnet
        self.WETH_ADDRESS = '0xfff9976782d46cc05630d1f6ebab18b2324d6b14'  # Sepolia WETH
        self.DAI_ADDRESS = '0x3e622317f8C93f7328350cF0B56d9eD4C620C5d6'   # Sepolia DAI
        
        # Common ERC20 ABI for token interactions
        self.ERC20_ABI = [
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "decimals",
                "outputs": [{"name": "", "type": "uint8"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "symbol",
                "outputs": [{"name": "", "type": "string"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "name",
                "outputs": [{"name": "", "type": "string"}],
                "type": "function"
            },
            {
                "constant": False,
                "inputs": [
                    {"name": "_spender", "type": "address"},
                    {"name": "_value", "type": "uint256"}
                ],
                "name": "approve",
                "outputs": [{"name": "", "type": "bool"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [
                    {"name": "_owner", "type": "address"},
                    {"name": "_spender", "type": "address"}
                ],
                "name": "allowance",
                "outputs": [{"name": "", "type": "uint256"}],
                "type": "function"
            }
        ]
        
        # WETH ABI for wrapping ETH
        self.WETH_ABI = [
            {
                "constant": False,
                "inputs": [],
                "name": "deposit",
                "outputs": [],
                "payable": True,
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            }
        ]

    def initialize(self) -> bool:
        """Initialize Web3 connection and wallet"""
        try:
            # Validate environment variables
            private_key = os.getenv('PRIVATE_KEY')
            rpc_url = os.getenv('RPC_URL')
            
            if not private_key or not rpc_url:
                raise Exception('❌ Please set PRIVATE_KEY and RPC_URL in your .env file')
            
            # Initialize Web3 provider
            self.w3 = Web3(Web3.HTTPProvider(rpc_url))
            
            if not self.w3.is_connected():
                raise Exception('❌ Failed to connect to Ethereum network')
            
            # Initialize wallet
            self.account = Account.from_key(private_key)
            self.wallet_address = self.account.address
            
            # Test connection
            network_id = self.w3.eth.chain_id
            print(f"✅ Connected to network (Chain ID: {network_id})")
            print(f"📱 Wallet address: {self.wallet_address}")
            
            self.initialized = True
            return True
            
        except Exception as error:
            print(f"❌ Failed to initialize: {str(error)}")
            return False

    def get_token_balance(self, token_address: str, decimals: int = 18) -> str:
        """Get token balance for the wallet"""
        try:
            if token_address == '0x0000000000000000000000000000000000000000':
                # ETH balance
                balance = self.w3.eth.get_balance(self.wallet_address)
                return str(Web3.from_wei(balance, 'ether'))
            else:
                # Token balance
                contract = self.w3.eth.contract(
                    address=Web3.to_checksum_address(token_address),
                    abi=self.ERC20_ABI
                )
                balance = contract.functions.balanceOf(self.wallet_address).call()
                return str(balance / (10 ** decimals))
                
        except Exception as error:
            print(f"Error getting balance for {token_address}: {str(error)}")
            return '0'

    def get_token_info(self, token_address: str) -> Optional[Dict[str, Any]]:
        """Get token information (name, symbol, decimals)"""
        try:
            contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(token_address),
                abi=self.ERC20_ABI
            )
            
            name = contract.functions.name().call()
            symbol = contract.functions.symbol().call()
            decimals = contract.functions.decimals().call()
            
            return {
                'name': name,
                'symbol': symbol,
                'decimals': decimals
            }
            
        except Exception as error:
            print(f"Error getting token info for {token_address}: {str(error)}")
            return None

    def check_balances(self) -> Dict[str, str]:
        """Check current balances of ETH, WETH, and DAI"""
        try:
            print('\n📊 === Current Balances ===')
            
            # ETH balance
            eth_balance = self.get_token_balance('0x0000000000000000000000000000000000000000')
            print(f"ETH: {eth_balance}")
            
            # WETH balance
            weth_balance = self.get_token_balance(self.WETH_ADDRESS, 18)
            print(f"WETH: {weth_balance}")
            
            # DAI balance
            dai_balance = self.get_token_balance(self.DAI_ADDRESS, 18)
            print(f"DAI: {dai_balance}")
            
            return {
                'eth_balance': eth_balance,
                'weth_balance': weth_balance,
                'dai_balance': dai_balance
            }
            
        except Exception as error:
            print(f"Error checking balances: {str(error)}")
            return {}

    def approve_token(self, token_address: str, spender_address: str, amount: int) -> bool:
        """Approve token spending"""
        try:
            print('\n🔐 Approving token spending...')
            
            contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(token_address),
                abi=self.ERC20_ABI
            )
            
            # Check current allowance
            current_allowance = contract.functions.allowance(
                self.wallet_address, 
                spender_address
            ).call()
            
            print(f"Current allowance: {Web3.from_wei(current_allowance, 'ether')}")
            
            if current_allowance >= amount:
                print('✅ Sufficient allowance already exists')
                return True
            
            # Build approval transaction
            transaction = contract.functions.approve(
                spender_address, 
                amount
            ).build_transaction({
                'from': self.wallet_address,
                'gas': 100000,  # Standard gas limit for approval
                'gasPrice': self.w3.eth.gas_price,
                'nonce': self.w3.eth.get_transaction_count(self.wallet_address)
            })
            
            # Sign and send transaction
            signed_txn = self.account.sign_transaction(transaction)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            print(f"📤 Approval transaction sent: {tx_hash.hex()}")
            
            # Wait for confirmation
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                print('✅ Token approval confirmed')
                return True
            else:
                print('❌ Token approval failed')
                return False
                
        except Exception as error:
            print(f"Error approving token: {str(error)}")
            return False

    def wrap_eth(self, amount_eth: str) -> bool:
        """Wrap ETH to WETH"""
        try:
            print(f'\n🔄 Wrapping {amount_eth} ETH to WETH...')
            
            # Convert ETH amount to wei
            amount_wei = Web3.to_wei(Decimal(amount_eth), 'ether')
            
            # Check ETH balance
            eth_balance = self.w3.eth.get_balance(self.wallet_address)
            if eth_balance < amount_wei:
                raise Exception(f"Insufficient ETH balance. Have: {Web3.from_wei(eth_balance, 'ether')}, Need: {amount_eth}")
            
            # Create WETH contract instance
            weth_contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(self.WETH_ADDRESS),
                abi=self.WETH_ABI
            )
            
            # Build transaction
            transaction = weth_contract.functions.deposit().build_transaction({
                'from': self.wallet_address,
                'value': amount_wei,
                'gas': 50000,  # Standard gas limit for WETH deposit
                'gasPrice': self.w3.eth.gas_price,
                'nonce': self.w3.eth.get_transaction_count(self.wallet_address)
            })
            
            # Sign and send transaction
            signed_txn = self.account.sign_transaction(transaction)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            print(f"📤 Wrap transaction sent: {tx_hash.hex()}")
            
            # Wait for confirmation
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                print('✅ ETH wrapped successfully!')
                return True
            else:
                print('❌ ETH wrapping failed')
                return False
                
        except Exception as error:
            print(f"Error wrapping ETH: {str(error)}")
            return False

    def get_quote_from_1inch(self, from_token: str, to_token: str, amount: str) -> Optional[Dict]:
        """Get swap quote from 1inch API (alternative to Uniswap SDK)"""
        try:
            # Convert amount to wei (assuming 18 decimals for simplicity)
            amount_wei = int(float(amount) * (10 ** 18))
            
            # 1inch API endpoint for Sepolia (if available) or mainnet
            url = f"https://api.1inch.io/v5.0/{self.CHAIN_ID}/quote"
            
            params = {
                'fromTokenAddress': from_token,
                'toTokenAddress': to_token,
                'amount': str(amount_wei)
            }
            
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Failed to get quote: {response.text}")
                return None
                
        except Exception as error:
            print(f"Error getting quote: {str(error)}")
            return None

    def swap_tokens(self, token_in_address: str, token_out_address: str, amount_in: str, slippage_tolerance: float = 0.5) -> Optional[str]:
        """Swap tokens (simplified version)"""
        try:
            if not self.initialized:
                raise Exception('Swapper not initialized. Call initialize() first.')
            
            print('\n🔄 === Starting Token Swap ===')
            
            # Get token information
            token_in_info = self.get_token_info(token_in_address)
            token_out_info = self.get_token_info(token_out_address)
            
            if not token_in_info or not token_out_info:
                raise Exception('Failed to get token information')
            
            print(f"💱 Swapping {amount_in} {token_in_info['symbol']} for {token_out_info['symbol']}")
            
            # For this example, we'll simulate the swap process
            # In a real implementation, you would:
            # 1. Find the best route using Uniswap V2/V3 routers
            # 2. Calculate expected output
            # 3. Build and execute the swap transaction
            
            print('🔍 Finding best route...')
            
            # Get quote (using 1inch as an example)
            quote = self.get_quote_from_1inch(token_in_address, token_out_address, amount_in)
            
            if not quote:
                print('❌ No route found for token swap')
                print('💡 This might be because:')
                print('   1. No liquidity pool exists for this pair on Sepolia')
                print('   2. The token addresses are incorrect')
                print('   3. Insufficient liquidity in the pool')
                print('\n🔄 Try using the Uniswap web app instead:')
                print('   https://app.uniswap.org/ (switch to Sepolia network)')
                return None
            
            # Check balances
            token_in_balance = float(self.get_token_balance(token_in_address, token_in_info['decimals']))
            if token_in_balance < float(amount_in):
                raise Exception(f"Insufficient {token_in_info['symbol']} balance. Have: {token_in_balance}, Need: {amount_in}")
            
            print(f"💰 Expected output: ~{quote.get('toTokenAmount', 'Unknown')} {token_out_info['symbol']}")
            
            # In a real implementation, you would execute the swap here
            print('🚀 Swap simulation completed (not executed on testnet due to liquidity limitations)')
            
            return "simulated_tx_hash"
            
        except Exception as error:
            print(f"❌ Swap failed: {str(error)}")
            return None


def main():
    """Main function to demonstrate the swapper"""
    print('🦄 Uniswap Python Token Swapper')
    print('====================================')
    
    # Create swapper instance
    swapper = UniswapSwapperPython()
    
    # Initialize the swapper (no longer async)
    initialized = swapper.initialize()
    if not initialized:
        print('❌ Failed to initialize swapper')
        return
    
    # Check current balances
    swapper.check_balances()
    
    # Example: Try to wrap some ETH (commented out for safety)
    # swapper.wrap_eth("0.01")
    
    # Wait a moment
    time.sleep(2)
    
    # Example swap: 0.0001 WETH for DAI (very small amount)
    print('\n⚠️  Attempting swap with very small amount (0.0001 WETH)...')
    time.sleep(2)
    
    swapper.swap_tokens(
        swapper.WETH_ADDRESS,    # Input token (WETH)
        swapper.DAI_ADDRESS,     # Output token (DAI)
        '0.0001',                # Very small amount
        10.0                     # 10% slippage tolerance
    )
    
    # Check balances after swap
    print('\n📊 === Balances After Swap ===')
    swapper.check_balances()
    
    print('\n💡 Python Implementation Notes:')
    print('   1. Uses web3.py instead of ethers.js')
    print('   2. Same logic and safety checks as Node.js version')
    print('   3. Can be extended with full Uniswap SDK integration')
    print('   4. Currently simulates swaps due to testnet limitations')
    
    print('\n🔧 To enable real swaps:')
    print('   1. Integrate with Uniswap Python SDK')
    print('   2. Use mainnet with proper liquidity')
    print('   3. Implement full router contract interactions')


def get_testnet_info():
    """Helper function to display testnet information"""
    print('\n💧 Get Sepolia Testnet ETH:')
    print('   - Sepolia Faucet: https://sepoliafaucet.com/')
    print('   - Alchemy Faucet: https://sepoliafaucet.com/')
    print('   - Infura Faucet: https://www.infura.io/faucet/sepolia')
    print('\n🔄 Get Sepolia Test Tokens:')
    print('   - Uniswap App: https://app.uniswap.org/ (switch to Sepolia)')
    print('   - Wrap ETH to WETH on Uniswap')


if __name__ == "__main__":
    main()
    get_testnet_info()
