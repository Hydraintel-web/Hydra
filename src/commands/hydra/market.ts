import {
  type CommandIO,
  InputFieldType,
  type InputSchema,
  PluginCommand,
  schemaToArgs,
  schemaToFlags,
} from "@metamask/agent-wallet/plugin";

const inputs = {
  query: {
    type: InputFieldType.Text,
    flag: "query",
    message: "Token, pair, or contract address to search",
    required: true,
    prompt: false,
    index: 0,
  },
  chain: {
    type: InputFieldType.Text,
    flag: "chain",
    message: "Optional DEX Screener chain id, such as base or ethereum",
    required: false,
    prompt: false,
  },
  minLiquidityUsd: {
    type: InputFieldType.Text,
    flag: "min-liquidity-usd",
    message: "Minimum pool liquidity in USD",
    required: false,
    prompt: false,
  },
  limit: {
    type: InputFieldType.Text,
    flag: "limit",
    message: "Maximum number of pairs to return (1-20)",
    required: false,
    prompt: false,
  },
} satisfies InputSchema;

type JsonRecord = Record<string, unknown>;

type PairSummary = {
  chainId: string;
  dexId: string;
  pairAddress: string;
  baseToken: string;
  baseTokenAddress?: string;
  quoteToken: string;
  quoteTokenAddress?: string;
  priceUsd?: string;
  liquidityUsd?: number;
  volume24hUsd?: number;
  priceChange24hPct?: number;
  buys24h?: number;
  sells24h?: number;
  fdvUsd?: number;
  marketCapUsd?: number;
  pairUrl?: string;
};

type MarketSearchResult = {
  source: string;
  query: string;
  chainFilter: string;
  fetchedAt: string;
  resultCount: number;
  pairs: PairSummary[];
  executionNote: string;
};

function asRecord(value: unknown): JsonRecord | undefined {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    return undefined;
  }
  return value as JsonRecord;
}

function asString(value: unknown): string | undefined {
  return typeof value === "string" && value.length > 0 ? value : undefined;
}

function asNumber(value: unknown): number | undefined {
  if (value === null || value === undefined || value === "") return undefined;
  const parsed = typeof value === "number" ? value : Number(value);
  return Number.isFinite(parsed) ? parsed : undefined;
}

function summarizePair(value: unknown): PairSummary | undefined {
  const pair = asRecord(value);
  const base = asRecord(pair?.baseToken);
  const quote = asRecord(pair?.quoteToken);
  const chainId = asString(pair?.chainId);
  const dexId = asString(pair?.dexId);
  const pairAddress = asString(pair?.pairAddress);
  if (!pair || !base || !quote || !chainId || !dexId || !pairAddress) return undefined;

  const liquidity = asRecord(pair.liquidity);
  const volume = asRecord(pair.volume);
  const change = asRecord(pair.priceChange);
  const transactions = asRecord(pair.txns);
  const dayTransactions = asRecord(transactions?.h24);
  const url = asString(pair.url);

  return {
    chainId,
    dexId,
    pairAddress,
    baseToken: asString(base.symbol) ?? asString(base.name) ?? "Unknown",
    baseTokenAddress: asString(base.address),
    quoteToken: asString(quote.symbol) ?? asString(quote.name) ?? "Unknown",
    quoteTokenAddress: asString(quote.address),
    priceUsd: asString(pair.priceUsd),
    liquidityUsd: asNumber(liquidity?.usd),
    volume24hUsd: asNumber(volume?.h24),
    priceChange24hPct: asNumber(change?.h24),
    buys24h: asNumber(dayTransactions?.buys),
    sells24h: asNumber(dayTransactions?.sells),
    fdvUsd: asNumber(pair.fdv),
    marketCapUsd: asNumber(pair.marketCap),
    pairUrl: url?.startsWith("https://dexscreener.com/") ? url : undefined,
  };
}

export default class HydraMarket extends PluginCommand<MarketSearchResult> {
  static override description = "Search live public DEX pairs and liquidity data. Read-only; does not place trades.";

  static override examples = [
    "<%= config.bin %> hydra market ETH/USDC",
    "<%= config.bin %> hydra market 0xTokenAddress --chain base",
    "<%= config.bin %> hydra market WBTC/USDC --chain ethereum --min-liquidity-usd 100000 --limit 5",
  ];

  static override requiresAuth = false;
  static override requiresInit = false;
  static override flags = schemaToFlags(inputs);
  static override args = schemaToArgs(inputs);

  protected readonly pluginCommandId = "hydra:market";

  async execute(io: CommandIO): Promise<MarketSearchResult> {
    const resolved = await io.resolveInputs(inputs);
    if (typeof resolved.query !== "string") {
      throw new Error("A token, pair, or contract-address query is required.");
    }
    const query = resolved.query.trim();
    const chainInput = resolved.chain?.trim();
    const chain = chainInput || undefined;
    const minLiquidityText = resolved.minLiquidityUsd?.trim();
    const limitText = resolved.limit?.trim();

    if (query.length < 2 || query.length > 120) {
      throw new Error("Search query must contain between 2 and 120 characters.");
    }

    const minLiquidityUsd = minLiquidityText ? Number(minLiquidityText) : 0;
    if (!Number.isFinite(minLiquidityUsd) || minLiquidityUsd < 0) {
      throw new Error("--min-liquidity-usd must be a non-negative number.");
    }

    const limit = limitText ? Number(limitText) : 10;
    if (!Number.isInteger(limit) || limit < 1 || limit > 20) {
      throw new Error("--limit must be a whole number between 1 and 20.");
    }

    const endpoint = new URL("https://api.dexscreener.com/latest/dex/search");
    endpoint.searchParams.set("q", query);

    let response: Response;
    try {
      response = await fetch(endpoint, {
        headers: { Accept: "application/json" },
        signal: AbortSignal.timeout(12_000),
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unknown network error";
      throw new Error("DEX Screener request failed: " + message);
    }

    if (response.status === 429) {
      throw new Error("DEX Screener rate limit reached. Wait before requesting another market search.");
    }
    if (!response.ok) {
      throw new Error("DEX Screener returned HTTP " + response.status + ".");
    }

    const payload: unknown = await response.json();
    const body = asRecord(payload);
    if (!body || !Array.isArray(body.pairs)) {
      throw new Error("DEX Screener returned an unexpected response shape.");
    }

    const pairs = body.pairs
      .map(summarizePair)
      .filter((pair): pair is PairSummary => pair !== undefined)
      .filter((pair) => !chain || pair.chainId.toLowerCase() === chain.toLowerCase())
      .filter((pair) => minLiquidityUsd === 0 || (pair.liquidityUsd ?? 0) >= minLiquidityUsd)
      .sort((a, b) => (b.liquidityUsd ?? -1) - (a.liquidityUsd ?? -1) || (b.volume24hUsd ?? -1) - (a.volume24hUsd ?? -1))
      .slice(0, limit);

    return {
      source: "DEX Screener public API",
      query,
      chainFilter: chain ?? "all chains",
      fetchedAt: new Date().toISOString(),
      resultCount: pairs.length,
      pairs,
      executionNote: "Market discovery only. Before a live order, resolve the exact token contract and chain, obtain a fresh quote with MetaMask Agent Wallet, review slippage and fees, and obtain the user’s explicit approval.",
    };
  }

  override successHint(data: MarketSearchResult): string {
    return "Found " + data.resultCount + " live DEX pair(s) for " + data.query + ".";
  }
}
