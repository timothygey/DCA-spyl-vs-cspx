#!/usr/bin/env python3
"""
TER Cost Impact Comparison: SPYL (0.03%) vs CSPX (0.07%)
Monthly DCA over a configurable period with adjustable parameters.

═══════════════════════════════════════════════════════════════════════
HOW TO RUN THIS SCRIPT
═══════════════════════════════════════════════════════════════════════

Option A — VSCode Terminal:
  1. Open VSCode
  2. Open a terminal: menu Terminal → New Terminal  (or press Ctrl+`)
  3. Type one of the commands below and press Enter

Option B — VSCode "Run Python File" button:
  1. Open this file in VSCode
  2. Click the ▶ (Play) button in the top-right corner
     → This runs with DEFAULT settings (SGD 1,000/month, 25 years, 8%)
  3. To pass custom arguments, edit the "monthly", "years", and
     "gross_return" defaults directly in the argparse section below,
     or use the terminal method instead.

═══════════════════════════════════════════════════════════════════════
COMMAND-LINE EXAMPLES (paste into VSCode terminal)
═══════════════════════════════════════════════════════════════════════

  python3 ter_comparison.py                              # defaults: SGD 1,000/month, 25 years, 8% return
  python3 ter_comparison.py --monthly 2000               # SGD 2,000/month
  python3 ter_comparison.py --monthly 500 --years 30     # SGD 500/month, 30 years
  python3 ter_comparison.py -m 1500 -y 20 -r 9           # SGD 1,500/month, 20 years, 9% return
  python3 ter_comparison.py -m 3000 -y 10 -r 7.5         # SGD 3,000/month, 10 years, 7.5% return

Flags:
  -m / --monthly      Monthly investment in SGD  (default: 1000)
  -y / --years        Investment period in years  (default: 25)
  -r / --return-rate  Gross annual return as %    (default: 8.0)
"""

import argparse


def calculate_portfolio(monthly_invest, months, gross_annual_return, ter):
    """Calculate portfolio value with monthly DCA and continuous TER drag."""
    net_annual_return = gross_annual_return - ter
    monthly_return = (1 + net_annual_return) ** (1 / 12) - 1
    balance = 0.0
    for _ in range(months):
        balance = balance * (1 + monthly_return) + monthly_invest
    return balance


def portfolio_at_month(monthly_invest, month, gross_annual_return, ter):
    """Portfolio value at a specific month."""
    net_annual_return = gross_annual_return - ter
    monthly_return = (1 + net_annual_return) ** (1 / 12) - 1
    balance = 0.0
    for _ in range(month):
        balance = balance * (1 + monthly_return) + monthly_invest
    return balance


def fmt(value):
    """Format as SGD currency."""
    return f"SGD {value:>15,.2f}"


def main():
    parser = argparse.ArgumentParser(
        description="TER Cost Impact Comparison: SPYL (0.03%%) vs CSPX (0.07%%) for S&P 500 DCA investing.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python ter_comparison.py                          # SGD 1,000/month, 25 years, 8%% return\n"
            "  python ter_comparison.py --monthly 2000           # SGD 2,000/month\n"
            "  python ter_comparison.py -m 500 -y 30 -r 7.5     # SGD 500/month, 30 years, 7.5%% return\n"
        ),
    )
    parser.add_argument(
        "-m", "--monthly",
        type=float,
        default=1000,
        help="Monthly investment amount in SGD (default: 1000)",
    )
    parser.add_argument(
        "-y", "--years",
        type=int,
        default=25,
        help="Investment period in years (default: 25)",
    )
    parser.add_argument(
        "-r", "--return-rate",
        type=float,
        default=8.0,
        dest="gross_return",
        help="Gross annual return percentage, e.g. 8 for 8%% (default: 8.0)",
    )
    args = parser.parse_args()

    # Parameters
    monthly = args.monthly
    years = args.years
    months = years * 12
    gross_return = args.gross_return / 100  # convert percentage to decimal
    ter_spyl = 0.0003
    ter_cspx = 0.0007
    ter_zero = 0.0

    total_invested = monthly * months

    # Final portfolio values
    pv_zero = calculate_portfolio(monthly, months, gross_return, ter_zero)
    pv_spyl = calculate_portfolio(monthly, months, gross_return, ter_spyl)
    pv_cspx = calculate_portfolio(monthly, months, gross_return, ter_cspx)

    # TER costs (opportunity cost vs 0% TER)
    ter_cost_spyl = pv_zero - pv_spyl
    ter_cost_cspx = pv_zero - pv_cspx

    # Savings from choosing SPYL over CSPX
    savings = pv_spyl - pv_cspx

    # TER cost as % of final portfolio
    ter_pct_spyl = (ter_cost_spyl / pv_spyl) * 100
    ter_pct_cspx = (ter_cost_cspx / pv_cspx) * 100

    # ── Header ──────────────────────────────────────────────────────────
    print("=" * 78)
    print("  TER COST IMPACT ANALYSIS — SPYL vs CSPX (S&P 500 ETFs)")
    print("=" * 78)
    print()
    print("  Assumptions")
    print("  ─────────────────────────────────────────────────────────")
    print(f"  Monthly investment        : SGD {monthly:,.0f}")
    print(f"  Investment period          : {years} years ({months} months)")
    print(f"  Gross annual return (S&P)  : {gross_return:.2%}")
    print(f"  SPYL TER                   : {ter_spyl:.2%}")
    print(f"  CSPX TER                   : {ter_cspx:.2%}")
    print(f"  FX / commissions           : Ignored (TER-only analysis)")
    print()

    # ── Summary ─────────────────────────────────────────────────────────
    print("─" * 78)
    print("  RESULTS SUMMARY")
    print("─" * 78)
    print()
    print(f"  1) Total amount invested          : {fmt(total_invested)}")
    print()
    print(f"  2) Final portfolio — 0% TER       : {fmt(pv_zero)}")
    print(f"     Final portfolio — SPYL (0.03%)  : {fmt(pv_spyl)}")
    print(f"     Final portfolio — CSPX (0.07%)  : {fmt(pv_cspx)}")
    print()
    print(f"  3) TER cost — SPYL                : {fmt(ter_cost_spyl)}")
    print(f"     TER cost — CSPX                : {fmt(ter_cost_cspx)}")
    print()
    print(f"  4) TER cost as % of portfolio")
    print(f"     SPYL                            : {ter_pct_spyl:.4f}%")
    print(f"     CSPX                            : {ter_pct_cspx:.4f}%")
    print()
    print(f"  5) Savings (SPYL vs CSPX)         : {fmt(savings)}")
    print()

    # ── Year-by-year breakdown every 5 years ────────────────────────────
    print("─" * 78)
    print("  YEAR-BY-YEAR BREAKDOWN (every 5 years)")
    print("─" * 78)
    print()

    header = (
        f"  {'Year':>4}  │ {'Invested':>15} │ {'SPYL Value':>15} │ "
        f"{'CSPX Value':>15} │ {'SPYL TER Cost':>14} │ {'CSPX TER Cost':>14}"
    )
    sep = "  " + "─" * 4 + "──┼─" + "─" * 15 + "─┼─" + "─" * 15 + "─┼─" + \
          "─" * 15 + "─┼─" + "─" * 14 + "─┼─" + "─" * 14

    print(header)
    print(sep)

    for y in range(5, years + 1, 5):
        m = y * 12
        inv = monthly * m
        v0 = portfolio_at_month(monthly, m, gross_return, ter_zero)
        vs = portfolio_at_month(monthly, m, gross_return, ter_spyl)
        vc = portfolio_at_month(monthly, m, gross_return, ter_cspx)
        cs = v0 - vs
        cc = v0 - vc
        print(
            f"  {y:>4}  │ {inv:>15,.2f} │ {vs:>15,.2f} │ "
            f"{vc:>15,.2f} │ {cs:>14,.2f} │ {cc:>14,.2f}"
        )

    # Show the final year if it doesn't land on a multiple of 5
    if years % 5 != 0:
        m = years * 12
        inv = monthly * m
        v0 = portfolio_at_month(monthly, m, gross_return, ter_zero)
        vs = portfolio_at_month(monthly, m, gross_return, ter_spyl)
        vc = portfolio_at_month(monthly, m, gross_return, ter_cspx)
        cs = v0 - vs
        cc = v0 - vc
        print(
            f"  {years:>4}  │ {inv:>15,.2f} │ {vs:>15,.2f} │ "
            f"{vc:>15,.2f} │ {cs:>14,.2f} │ {cc:>14,.2f}"
        )

    print()
    print("  All values in SGD. TER cost = (0% TER portfolio) − (actual portfolio).")
    print("=" * 78)


if __name__ == "__main__":
    main()
