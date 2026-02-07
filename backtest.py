import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import os

# Configuration
FAANG_TICKERS = ['META', 'AMZN', 'AAPL', 'NFLX', 'GOOGL']
BENCHMARK_TICKERS = ['SPY', 'VOO', 'VUG']
START_DATE = '2013-01-01'
END_DATE = '2025-12-31'
INITIAL_CAPITAL = 10000
LTCG_RATE = 0.15

def fetch_data(tickers, start_date, end_date):
    print(f"Fetching data for {tickers}...")
    data = yf.download(tickers, start=start_date, end=end_date)['Close']
    return data

def get_annual_returns(data):
    # Resample to yearly and calculate percentage change
    annual_returns = data.resample('Y').last().pct_change()
    return annual_returns

def run_strategy(faang_data):
    print("Running Strategy...")
    portfolio_value = INITIAL_CAPITAL
    capital_gains_tax_paid = 0
    carryover_loss = 0
    
    # Store yearly details for report
    history = []
    
    # We need data from 2014 to determine the worst performer for 2015 investment
    # The loop should obtain years from 2015 to 2025
    years = range(2015, 2026)
    
    # We need annual returns to select the worst performer
    # data is daily, let's get annual returns relative to the previous year end
    # Note: pct_change on resampled data gives return for that year.
    # For selection in year Y, we need return of year Y-1.
    annual_returns = faang_data.resample('YE').last().pct_change()
    
    current_holdings = None # Ticker
    
    equity_curve = {pd.Timestamp(f'{2014}-12-31'): INITIAL_CAPITAL}

    for year in years:
        prev_year = year - 1
        
        # 1. Identify Worst Performer of prev_year
        # We look at the row for prev_year in annual_returns
        # The index of annual_returns is the year end date
        prev_year_returns = annual_returns[annual_returns.index.year == prev_year]
        
        if prev_year_returns.empty:
            print(f"No data for {prev_year}, skipping...")
            continue
            
        worst_performer = prev_year_returns.iloc[0].idxmin()
        prev_perf = prev_year_returns.iloc[0].min()
        
        print(f"Year {year}: Investing in {worst_performer} (Worst of {prev_year}: {prev_perf:.2%})")
        
        # 2. Simulate Trading
        # If we held a stock, we sell it at the end of prev_year (or beginning of current year). 
        # For simplicity in annual simulation, we assume:
        # - Sell old holding on Dec 31 of prev_year (or Jan 2 of current year, effectively same price for this granularity)
        # - Pay tax on gains
        # - Buy new holding
        
        # In the very first year (2015), current_holdings is None, we just buy.
        # But wait, if we buy at Jan 1 2015, we hold until Dec 31 2015.
        
        # Let's get the return for the *current* year for the selected stock
        current_year_return = annual_returns[annual_returns.index.year == year].iloc[0][worst_performer]
        
        # Calculate Value Change
        # Value at End of Year (pre-tax logic for next rotation)
        gross_value = portfolio_value * (1 + current_year_return)
        gain_loss = gross_value - portfolio_value
        
        tax = 0
        if gain_loss > 0:
            # Check if we have carryover losses
            taxable_gain = gain_loss
            if carryover_loss > 0:
                if carryover_loss >= taxable_gain:
                    carryover_loss -= taxable_gain
                    taxable_gain = 0
                else:
                    taxable_gain -= carryover_loss
                    carryover_loss = 0
            
            tax = taxable_gain * LTCG_RATE
        else:
            carryover_loss += abs(gain_loss)
            
        net_value = gross_value - tax
        
        # Record history
        history.append({
            'Year': year,
            'Selected Stock': worst_performer,
            'Return': current_year_return,
            'Start Value': portfolio_value,
            'End Value': gross_value,
            'Gain/Loss': gain_loss,
            'Tax Paid': tax,
            'Net Value': net_value,
            'Carryover Loss': carryover_loss
        })
        
        equity_curve[pd.Timestamp(f'{year}-12-31')] = net_value
        portfolio_value = net_value
        current_holdings = worst_performer

    return pd.DataFrame(history), pd.Series(equity_curve)

def run_benchmark(ticker, data):
    # Buy and Hold
    # Start 2015-01-01 (or end of 2014)
    # End 2025-12-31
    # Initial Capital -> Grows by daily returns (or annual for consistency)
    
    # Let's use annual returns for consistency with strategy simulation resolution,
    # or better, use daily data for equity curve but let's stick to annual check points for the table.
    
    # Actually, simpler: Get price at start of 2015 and end of each year.
    # Start of 2015 price is effectively End of 2014 price.
    
    annual_data = data[ticker].resample('YE').last()
    start_price = annual_data[annual_data.index.year == 2014].iloc[0]
    
    equity_curve = {pd.Timestamp(f'{2014}-12-31'): INITIAL_CAPITAL}
    
    shares = INITIAL_CAPITAL / start_price
    
    for year in range(2015, 2026):
        try:
            price = annual_data[annual_data.index.year == year].iloc[0]
            val = shares * price
            equity_curve[pd.Timestamp(f'{year}-12-31')] = val
        except IndexError:
             pass # Data might not be complete for 2025 if today is early 2025? User said "end of 2025" but it's future/current date.
             # Wait, current date is 2026! So 2025 data should be available.
             
    return pd.Series(equity_curve)

def main():
    # 1. Fetch Data
    all_tickers = FAANG_TICKERS + BENCHMARK_TICKERS
    data = fetch_data(all_tickers, START_DATE, END_DATE)
    
    # 2. Run Strategy
    strategy_history, strategy_equity = run_strategy(data[FAANG_TICKERS])
    
    # 3. Run Benchmarks
    benchmarks_equity = {}
    for b in BENCHMARK_TICKERS:
        benchmarks_equity[b] = run_benchmark(b, data)
        
    # 4. Visualization
    plt.figure(figsize=(12, 6))
    plt.plot(strategy_equity.index, strategy_equity.values, label='FAANG Rotation Strategy', linewidth=2)
    
    for b, eq in benchmarks_equity.items():
        plt.plot(eq.index, eq.values, label=f'{b} Buy & Hold', linestyle='--')
        
    plt.title('Strategy vs Benchmarks (2015-2025)')
    plt.xlabel('Year')
    plt.ylabel('Portfolio Value ($)')
    plt.legend()
    plt.grid(True)
    plt.savefig('performance_chart.png')
    print("Chart saved to performance_chart.png")
    
    # 5. Report Generation
    with open('report.md', 'w') as f:
        f.write('# Investment Strategy Backtest Report\n\n')
        f.write(f'**Strategy**: Rotating into previous year\'s worst performing FAANG stock.\n')
        f.write(f'**Period**: 2015 - 2025\n')
        f.write(f'**Initial Capital**: ${INITIAL_CAPITAL}\n')
        f.write(f'**Tax Assumption**: {LTCG_RATE*100}% LTCG on realized gains.\n\n')
        
        f.write('## Strategy Performance (Year-by-Year)\n\n')
        f.write(strategy_history.to_markdown(index=False, floatfmt=".2f"))
        f.write('\n\n')
        
        f.write('## Final Results Comparison\n\n')
        final_strat_val = strategy_equity.iloc[-1]
        f.write(f'- **Strategy Final Value**: ${final_strat_val:,.2f}\n')
        
        for b, eq in benchmarks_equity.items():
            final_b_val = eq.iloc[-1]
            f.write(f'- **{b} Final Value**: ${final_b_val:,.2f}\n')
            
    print("Report saved to report.md")

if __name__ == "__main__":
    main()
