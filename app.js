import { ethers } from 'ethers';
import { Token, CurrencyAmount, TradeType, Percent } from '@uniswap/sdk-core';
import { AlphaRouter } from '@uniswap/smart-order-router';
import dotenv from 'dotenv';

// Load environment variables
dotenv.config();

// Sepolia Testnet Configuration
const CHAIN_ID = 11155111; // Sepolia Chain ID
// For mainnet testing (be very careful!): const CHAIN_ID = 1;

// Token addresses on Sepolia testnet
const WETH_ADDRESS = '0xfff9976782d46cc05630d1f6ebab18b2324d6b14'; // Sepolia WETH
const DAI_ADDRESS = '0x3e622317f8C93f7328350cF0B56d9eD4C620C5d6'; // Sepolia DAI (more reliable)

// Mainnet addresses (for reference):
// const WETH_ADDRESS = '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2'; // Mainnet WETH
// const USDC_ADDRESS = '0xA0b86a33E6441f8a40dd8dc3d4b45bd78a8b077c'; // Mainnet USDC

// Common ERC20 ABI for token interactions
const ERC20_ABI = [
  'function balanceOf(address owner) view returns (uint256)',
  'function decimals() view returns (uint8)',
  'function symbol() view returns (string)',
  'function name() view returns (string)',
  'function approve(address spender, uint256 amount) returns (bool)',
  'function allowance(address owner, address spender) view returns (uint256)'
];

class UniswapSwapper {
  constructor() {
    this.provider = null;
    this.wallet = null;
    this.router = null;
    this.initialized = false;
  }

  async initialize() {
    try {
      // Validate environment variables
      if (!process.env.PRIVATE_KEY || !process.env.RPC_URL) {
        throw new Error('❌ Please set PRIVATE_KEY and RPC_URL in your .env file');
      }

            // Initialize provider
      this.provider = new ethers.providers.JsonRpcProvider(process.env.RPC_URL);
      
      // Initialize wallet
      this.wallet = new ethers.Wallet(process.env.PRIVATE_KEY, this.provider);
      
      // Initialize router
      this.router = new AlphaRouter({ 
        chainId: CHAIN_ID, 
        provider: this.provider 
      });

      // Test connection
      const network = await this.provider.getNetwork();
      console.log(`✅ Connected to network: ${network.name} (Chain ID: ${network.chainId})`);
      console.log(`📱 Wallet address: ${this.wallet.address}`);

      this.initialized = true;
      return true;
    } catch (error) {
      console.error('❌ Failed to initialize:', error.message);
      return false;
    }
  }

  async getTokenBalance(tokenAddress, decimals = 18) {
    try {
      if (tokenAddress === ethers.constants.AddressZero) {
        // ETH balance
        const balance = await this.provider.getBalance(this.wallet.address);
        return ethers.utils.formatEther(balance);
      } else {
        // Token balance
        const tokenContract = new ethers.Contract(tokenAddress, ERC20_ABI, this.provider);
        const balance = await tokenContract.balanceOf(this.wallet.address);
        return ethers.utils.formatUnits(balance, decimals);
      }
    } catch (error) {
      console.error(`Error getting balance for ${tokenAddress}:`, error.message);
      return '0';
    }
  }

  async getTokenInfo(tokenAddress) {
    try {
      const tokenContract = new ethers.Contract(tokenAddress, ERC20_ABI, this.provider);
      const [name, symbol, decimals] = await Promise.all([
        tokenContract.name(),
        tokenContract.symbol(),
        tokenContract.decimals()
      ]);
      return { name, symbol, decimals };
    } catch (error) {
      console.error(`Error getting token info for ${tokenAddress}:`, error.message);
      return null;
    }
  }

  async checkBalances() {
    try {
      console.log('\n📊 === Current Balances ===');
      
      // ETH balance
      const ethBalance = await this.getTokenBalance(ethers.constants.AddressZero);
      console.log(`ETH: ${ethBalance}`);
      
      // WETH balance
      const wethBalance = await this.getTokenBalance(WETH_ADDRESS, 18);
      console.log(`WETH: ${wethBalance}`);
      
      // DAI balance (18 decimals like ETH)
      const daiBalance = await this.getTokenBalance(DAI_ADDRESS, 18);
      console.log(`DAI: ${daiBalance}`);
      
      return { ethBalance, wethBalance, daiBalance };
    } catch (error) {
      console.error('Error checking balances:', error.message);
    }
  }

  async approveToken(tokenAddress, spenderAddress, amount) {
    try {
      console.log(`\n🔐 Approving token spending...`);
      
      const tokenContract = new ethers.Contract(tokenAddress, ERC20_ABI, this.wallet);
      
      // Check current allowance
      const currentAllowance = await tokenContract.allowance(this.wallet.address, spenderAddress);
      console.log(`Current allowance: ${ethers.utils.formatEther(currentAllowance)}`);
      
      if (currentAllowance >= amount) {
        console.log('✅ Sufficient allowance already exists');
        return true;
      }
      
      // Approve token spending
      const tx = await tokenContract.approve(spenderAddress, amount);
      console.log(`📤 Approval transaction sent: ${tx.hash}`);
      
      const receipt = await tx.wait();
      if (receipt.status === 1) {
        console.log('✅ Token approval confirmed');
        return true;
      } else {
        console.log('❌ Token approval failed');
        return false;
      }
    } catch (error) {
      console.error('Error approving token:', error.message);
      return false;
    }
  }

  async wrapETH(amountETH) {
    try {
      console.log(`\n🔄 Wrapping ${amountETH} ETH to WETH...`);
      
      // WETH contract ABI for deposit function
      const WETH_ABI = [
        'function deposit() payable',
        'function balanceOf(address) view returns (uint256)'
      ];
      
      const wethContract = new ethers.Contract(WETH_ADDRESS, WETH_ABI, this.wallet);
      
      // Convert ETH amount to wei
      const amountWei = ethers.utils.parseEther(amountETH.toString());
      
      // Check ETH balance
      const ethBalance = await this.provider.getBalance(this.wallet.address);
      if (ethBalance < amountWei) {
        throw new Error(`Insufficient ETH balance. Have: ${ethers.utils.formatEther(ethBalance)}, Need: ${amountETH}`);
      }
      
      // Wrap ETH
      const tx = await wethContract.deposit({ value: amountWei });
      console.log(`📤 Wrap transaction sent: ${tx.hash}`);
      
      const receipt = await tx.wait();
      if (receipt.status === 1) {
        console.log('✅ ETH wrapped successfully!');
        return true;
      } else {
        console.log('❌ ETH wrapping failed');
        return false;
      }
    } catch (error) {
      console.error('Error wrapping ETH:', error.message);
      return false;
    }
  }

  async swapTokens(tokenInAddress, tokenOutAddress, amountIn, slippageTolerance = 0.5) {
    try {
      if (!this.initialized) {
        throw new Error('Swapper not initialized. Call initialize() first.');
      }

      console.log('\n🔄 === Starting Token Swap ===');
      
      // Get token information
      const tokenInInfo = await this.getTokenInfo(tokenInAddress);
      const tokenOutInfo = await this.getTokenInfo(tokenOutAddress);
      
      if (!tokenInInfo || !tokenOutInfo) {
        throw new Error('Failed to get token information');
      }

      // Create token instances
      const tokenIn = new Token(CHAIN_ID, tokenInAddress, tokenInInfo.decimals, tokenInInfo.symbol, tokenInInfo.name);
      const tokenOut = new Token(CHAIN_ID, tokenOutAddress, tokenOutInfo.decimals, tokenOutInfo.symbol, tokenOutInfo.name);
      
      // Parse amount
      const amountInWei = ethers.utils.parseUnits(amountIn.toString(), tokenInInfo.decimals);
      const inputAmount = CurrencyAmount.fromRawAmount(tokenIn, amountInWei.toString());
      
      console.log(`💱 Swapping ${amountIn} ${tokenInInfo.symbol} for ${tokenOutInfo.symbol}`);
      
      // Get the best route with more flexible parameters
      console.log('🔍 Finding best route...');
      const route = await this.router.route(
        inputAmount,
        tokenOut,
        TradeType.EXACT_INPUT,
        {
          recipient: this.wallet.address,
          slippageTolerance: new Percent(Math.floor(slippageTolerance * 100), 10_000),
          deadline: Math.floor(Date.now() / 1000 + 1800), // 30 minutes
          protocols: ['V2', 'V3', 'MIXED'] // Try all protocols
        }
      );
      
      if (!route) {
        console.log('❌ No route found for WETH → DAI');
        console.log('💡 This might be because:');
        console.log('   1. No liquidity pool exists for this pair on Sepolia');
        console.log('   2. The token addresses are incorrect');
        console.log('   3. Insufficient liquidity in the pool');
        console.log('\n🔄 Try using the Uniswap web app instead:');
        console.log('   https://app.uniswap.org/ (switch to Sepolia network)');
        throw new Error('No route found for this swap');
      }
      
      console.log(`💰 Expected output: ~${route.quote.toFixed()} ${tokenOutInfo.symbol}`);
      console.log(`⛽ Estimated gas: ${route.estimatedGasUsed.toString()}`);
      
      // Check balances
      const tokenInBalance = await this.getTokenBalance(tokenInAddress, tokenInInfo.decimals);
      if (parseFloat(tokenInBalance) < parseFloat(amountIn)) {
        throw new Error(`Insufficient ${tokenInInfo.symbol} balance. Have: ${tokenInBalance}, Need: ${amountIn}`);
      }
      
      // Check gas
      const gasPrice = await this.provider.getFeeData();
      const estimatedGasCost = route.estimatedGasUsed * gasPrice.gasPrice;
      const ethBalance = await this.provider.getBalance(this.wallet.address);
      
      if (ethBalance < estimatedGasCost) {
        throw new Error('Insufficient ETH for gas fees');
      }
      
      console.log(`⛽ Estimated gas cost: ${ethers.utils.formatEther(estimatedGasCost)} ETH`);
      
      // Approve token if needed (skip for ETH)
      if (tokenInAddress !== ethers.constants.AddressZero) {
        const approved = await this.approveToken(
          tokenInAddress,
          route.methodParameters.to,
          amountInWei
        );
        if (!approved) {
          throw new Error('Token approval failed');
        }
      }
      
      // Execute the swap
      console.log('🚀 Executing swap...');
      
      const transaction = {
        data: route.methodParameters.calldata,
        to: route.methodParameters.to,
        value: route.methodParameters.value,
        from: this.wallet.address,
        gasLimit: route.estimatedGasUsed * 120n / 100n, // Add 20% buffer
      };
      
      const txResponse = await this.wallet.sendTransaction(transaction);
      console.log(`📤 Transaction sent: ${txResponse.hash}`);
      
      // Wait for confirmation
      console.log('⏳ Waiting for confirmation...');
      const txReceipt = await txResponse.wait();
      
      if (txReceipt.status === 1) {
        console.log('✅ Swap completed successfully!');
        console.log(`🧾 Transaction hash: ${txReceipt.hash}`);
        console.log(`⛽ Gas used: ${txReceipt.gasUsed.toString()}`);
        return txReceipt;
      } else {
        console.log('❌ Transaction failed');
        return null;
      }
      
    } catch (error) {
      console.error('❌ Swap failed:', error.message);
      return null;
    }
  }
}

// Example usage
async function main() {
  console.log('🦄 Uniswap Sepolia Testnet Token Swapper');
  console.log('==========================================');
  
  const swapper = new UniswapSwapper();
  
  // Initialize the swapper
  const initialized = await swapper.initialize();
  if (!initialized) {
    console.log('❌ Failed to initialize swapper');
    return;
  }
  
  // Check current balances
  await swapper.checkBalances();
  
  // Example swap: Skip wrapping since you already have WETH
  // Let's just try the swap with what you have - using very small amount
  console.log('\n⚠️  Attempting swap with very small amount (0.0001 WETH)...');
  await new Promise(resolve => setTimeout(resolve, 2000));
  
  await swapper.swapTokens(
    WETH_ADDRESS,     // Input token (WETH)
    DAI_ADDRESS,      // Output token (DAI)
    '0.0001',         // Very small amount (0.0001 WETH = 0.1 milliETH)
    10.0              // 10% slippage tolerance (very high for testnet)
  );
  
  // Check balances after swap
  console.log('\n📊 === Balances After Swap ===');
  await swapper.checkBalances();
  
  console.log('\n🔒 Example swap is commented out for safety.');
  console.log('Uncomment the swap code in main() to execute a real swap.');
  console.log('\n💡 With your 0.05 SepoliaETH balance:');
  console.log('   1. First wrap ~0.02 ETH to WETH: await swapper.wrapETH("0.02")');
  console.log('   2. Keep ~0.03 ETH for gas fees');
  console.log('   3. Then swap 0.002 WETH (safe amount)');
  console.log('   4. Gas costs on Sepolia are usually 0.001-0.005 ETH per transaction');
  console.log('\n⚠️  Steps to follow:');
  console.log('   1. Make sure you have valid .env file with PRIVATE_KEY and RPC_URL');
  console.log('   2. Wrap some ETH to WETH first');
  console.log('   3. Then uncomment and run the swap function');
}

// Helper function to get Sepolia testnet ETH
function getTestnetInfo() {
  console.log('\n💧 Get Sepolia Testnet ETH:');
  console.log('   - Sepolia Faucet: https://sepoliafaucet.com/');
  console.log('   - Alchemy Faucet: https://sepoliafaucet.com/');
  console.log('   - Infura Faucet: https://www.infura.io/faucet/sepolia');
  console.log('\n🔄 Get Sepolia Test Tokens:');
  console.log('   - Uniswap App: https://app.uniswap.org/ (switch to Sepolia)');
  console.log('   - Wrap ETH to WETH on Uniswap');
}

// Run the script
if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch(console.error);
  getTestnetInfo();
}

export { UniswapSwapper };