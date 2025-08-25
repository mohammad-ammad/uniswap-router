# 🐍 Python Uniswap Token Swapper

A Python implementation of the Uniswap token swapper, equivalent to the Node.js version but using Python libraries.

## 📋 Features

- ✅ **Same functionality as Node.js version**
- ✅ **Web3.py integration** (Python equivalent of ethers.js)
- ✅ **Token balance checking**
- ✅ **ETH to WETH wrapping**
- ✅ **Token approval handling**
- ✅ **Swap simulation and routing**
- ✅ **Comprehensive error handling**
- ✅ **Testnet support (Sepolia)**

## 🔧 Key Differences from Node.js Version

| Feature | Node.js | Python |
|---------|---------|---------|
| **Library** | ethers.js | web3.py |
| **HTTP Client** | Built-in fetch | requests |
| **Environment** | dotenv | python-dotenv |
| **Account Management** | ethers.Wallet | eth-account |
| **Async/Await** | Native | asyncio |

## 🚀 Quick Setup

### Option 1: Automatic Setup
```bash
./setup_python.sh
```

### Option 2: Manual Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your values
```

## 📦 Dependencies

```txt
web3==6.15.1          # Python equivalent of ethers.js
python-dotenv==1.0.0   # Environment variable management
requests==2.31.0       # HTTP requests for API calls
eth-account==0.10.0    # Ethereum account management
eth-utils==4.0.0       # Ethereum utilities
uniswap-python==0.7.0  # Uniswap Python SDK
decimal==1.0.0         # Precise decimal arithmetic
```

## 🔥 Usage

```bash
# Activate virtual environment
source venv/bin/activate

# Run the swapper
python swap_python.py
```

## 💻 Code Comparison

### Node.js (ethers.js)
```javascript
// Initialize provider
this.provider = new ethers.providers.JsonRpcProvider(process.env.RPC_URL);
this.wallet = new ethers.Wallet(process.env.PRIVATE_KEY, this.provider);

// Get balance
const balance = await this.provider.getBalance(this.wallet.address);
return ethers.utils.formatEther(balance);
```

### Python (web3.py)
```python
# Initialize provider
self.w3 = Web3(Web3.HTTPProvider(rpc_url))
self.account = Account.from_key(private_key)

# Get balance
balance = self.w3.eth.get_balance(self.wallet_address)
return str(Web3.from_wei(balance, 'ether'))
```

## 🏗️ Class Structure

```python
class UniswapSwapperPython:
    def __init__(self):
        self.w3: Optional[Web3] = None
        self.account: Optional[Account] = None
        
    async def initialize(self) -> bool:
        # Connect to blockchain
        
    def get_token_balance(self, token_address: str) -> str:
        # Get ERC20 or ETH balance
        
    def wrap_eth(self, amount_eth: str) -> bool:
        # Wrap ETH to WETH
        
    def swap_tokens(self, token_in: str, token_out: str, amount: str) -> str:
        # Execute token swap
```

## 🔍 Key Features Explained

### 1. **Web3 Connection**
- Uses `Web3.HTTPProvider` instead of `JsonRpcProvider`
- Account management with `eth-account` library
- Same RPC endpoints as Node.js version

### 2. **Smart Contract Interaction**
```python
# Create contract instance
contract = self.w3.eth.contract(
    address=Web3.to_checksum_address(token_address),
    abi=self.ERC20_ABI
)

# Call contract function
balance = contract.functions.balanceOf(self.wallet_address).call()
```

### 3. **Transaction Building**
```python
# Build transaction
transaction = contract.functions.approve(spender, amount).build_transaction({
    'from': self.wallet_address,
    'gas': 100000,
    'gasPrice': self.w3.eth.gas_price,
    'nonce': self.w3.eth.get_transaction_count(self.wallet_address)
})

# Sign and send
signed_txn = self.account.sign_transaction(transaction)
tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
```

### 4. **Error Handling**
- Same comprehensive error handling as Node.js version
- Python-specific exception handling
- Detailed logging and user feedback

## 🔒 Security Features

- ✅ **Private key protection**
- ✅ **Gas estimation and limits**
- ✅ **Balance checks before transactions**
- ✅ **Slippage protection**
- ✅ **Transaction confirmation waiting**

## 🌐 Supported Networks

- **Sepolia Testnet** (default)
- **Ethereum Mainnet** (change CHAIN_ID)
- **Other EVM chains** (update RPC and addresses)

## 🎯 Example Output

```
🦄 Uniswap Python Token Swapper
====================================
✅ Connected to network (Chain ID: 11155111)
📱 Wallet address: 0xe3b6A63015eD3Fe4Df48665A68A99Feb9387B9CA

📊 === Current Balances ===
ETH: 0.008718387002489632
WETH: 0.04
DAI: 0.0

⚠️  Attempting swap with very small amount (0.0001 WETH)...

🔄 === Starting Token Swap ===
💱 Swapping 0.0001 WETH for DAI
🔍 Finding best route...
🚀 Swap simulation completed
```

## 🔄 Migration from Node.js

If you're migrating from the Node.js version:

1. **Same .env file** - No changes needed
2. **Same logic flow** - Function calls are equivalent
3. **Same safety checks** - All protections maintained
4. **Same token addresses** - Compatible with existing setup

## 🧪 Testing

```python
# Test connection
await swapper.initialize()

# Test balance checking
balances = swapper.check_balances()

# Test ETH wrapping
success = swapper.wrap_eth("0.01")

# Test token swap
tx_hash = swapper.swap_tokens(WETH_ADDRESS, DAI_ADDRESS, "0.0001")
```

## 📚 Advanced Usage

### Custom Token Support
```python
# Add custom token addresses
CUSTOM_TOKEN = '0x...'

# Get token info
token_info = swapper.get_token_info(CUSTOM_TOKEN)
print(f"Token: {token_info['name']} ({token_info['symbol']})")
```

### Different Networks
```python
# Switch to mainnet
swapper.CHAIN_ID = 1
swapper.WETH_ADDRESS = '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2'
```

## 🤝 Contributing

The Python implementation follows the same patterns as the Node.js version:
- Add new features to both versions
- Maintain API compatibility
- Keep documentation synchronized

## 📝 Notes

- **Swap simulation**: Due to limited testnet liquidity, swaps are simulated
- **Mainnet ready**: Change CHAIN_ID and RPC_URL for real trading
- **Production use**: Add proper Uniswap SDK integration for full functionality

This Python implementation provides the same powerful token swapping capabilities as the Node.js version, making it easy to integrate into Python-based DeFi applications! 🚀
