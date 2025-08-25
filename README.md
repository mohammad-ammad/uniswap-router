# Uniswap Token Swapper - Sepolia Testnet

A simple Node.js application for swapping tokens using the Uniswap SDK on Sepolia testnet.

## 🚀 Quick Start

1. **Setup environment variables:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your:
   - `PRIVATE_KEY`: Your wallet private key
   - `RPC_URL`: Sepolia RPC endpoint (Infura/Alchemy)
   - `WALLET_ADDRESS`: Your wallet address

2. **Run the application:**
   ```bash
   yarn start
   ```

## 📋 Features

- ✅ Token swapping on Sepolia testnet
- ✅ Balance checking for ETH, WETH, and USDC
- ✅ Automatic token approval handling
- ✅ Gas estimation and safety checks
- ✅ Slippage protection
- ✅ Transaction confirmation tracking

## 🔧 Configuration

### Default Settings
- **Network**: Sepolia Testnet (Chain ID: 11155111)
- **Slippage**: 0.5%
- **Deadline**: 30 minutes
- **Gas Buffer**: 20%

### Token Addresses (Sepolia)
- **WETH**: `0xfff9976782d46cc05630d1f6ebab18b2324d6b14`
- **USDC**: `0x94a9d9ac8a22534e3faca9f4e7f2e2cf85d5e4c8`

## 💧 Getting Testnet Tokens

### Sepolia ETH
- [Sepolia Faucet](https://sepoliafaucet.com/)
- [Alchemy Faucet](https://sepoliafaucet.com/)
- [Infura Faucet](https://www.infura.io/faucet/sepolia)

### Test Tokens (WETH, USDC)
1. Visit [Uniswap App](https://app.uniswap.org/)
2. Switch network to Sepolia
3. Wrap ETH to WETH
4. Swap for other test tokens

## 🔄 Usage Examples

### Check Balances
```javascript
const swapper = new UniswapSwapper();
await swapper.initialize();
await swapper.checkBalances();
```

### Execute a Swap
```javascript
// Swap 0.01 WETH for USDC with 0.5% slippage
await swapper.swapTokens(
  WETH_ADDRESS,     // Input token
  USDC_ADDRESS,     // Output token
  '0.01',           // Amount
  0.5               // Slippage tolerance (%)
);
```

### Custom Token Swap
```javascript
await swapper.swapTokens(
  '0x...inputTokenAddress',
  '0x...outputTokenAddress',
  '1.5',    // Amount to swap
  1.0       // 1% slippage
);
```

## 🛡️ Safety Features

- **Balance Validation**: Checks sufficient token balance before swap
- **Gas Estimation**: Estimates and validates gas costs
- **Allowance Check**: Manages token approvals automatically
- **Slippage Protection**: Configurable slippage tolerance
- **Error Handling**: Comprehensive error messages and recovery

## ⚠️ Important Notes

- 🔒 **NEVER** commit your `.env` file or share your private key
- 🧪 This is for **TESTNET ONLY** - always test before mainnet
- ⛽ Ensure you have enough Sepolia ETH for gas fees
- 📊 Check token addresses are correct for Sepolia testnet
- 🎯 Start with small amounts to test functionality

## 📁 Project Structure

```
├── app.js              # Main application file
├── package.json        # Dependencies and scripts
├── .env.example        # Environment variables template
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## 🔍 Troubleshooting

### Common Issues

1. **"No route found"**
   - Check token addresses are valid on Sepolia
   - Ensure sufficient liquidity exists
   - Try different token pairs

2. **"Insufficient balance"**
   - Get more testnet tokens from faucets
   - Check you're using the correct network

3. **"Gas estimation failed"**
   - Ensure sufficient Sepolia ETH
   - Check network connectivity
   - Verify RPC URL is working

4. **"Token approval failed"**
   - Check token contract is valid
   - Ensure sufficient gas for approval
   - Try manual approval first

## 🧩 Dependencies

- `@uniswap/sdk-core`: Core Uniswap SDK functionality
- `@uniswap/v3-sdk`: Uniswap V3 specific features
- `@uniswap/smart-order-router`: Optimal route finding
- `ethers`: Ethereum interaction library
- `dotenv`: Environment variable management

## 📜 License

MIT License - Feel free to use and modify as needed.
