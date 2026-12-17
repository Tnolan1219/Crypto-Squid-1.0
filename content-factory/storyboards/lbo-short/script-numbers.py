"""Every number in script.md / the stills comes from here. ILLUSTRATIVE: not a real deal.
Simplifications (state them on screen/caption): no interest, fees or taxes; debt paydown comes from company cash flow;
the exit multiple is assumed unchanged; value growth is assumed, not forecast."""
price, debt0, years = 100.0, 60.0, 5
equity0 = price - debt0                      # sponsor cash
ev_exit, debt_exit = 140.0, 30.0             # assumed: value grows, half the debt is repaid
equity_exit = ev_exit - debt_exit
moic_lev = equity_exit / equity0
irr_lev = moic_lev ** (1 / years) - 1
moic_cash = ev_exit / price
irr_cash = moic_cash ** (1 / years) - 1
print(f"entry : price ${price:.0f}M = equity ${equity0:.0f}M ({equity0/price:.0%}) + debt ${debt0:.0f}M ({debt0/price:.0%})")
print(f"exit  : value ${ev_exit:.0f}M - debt ${debt_exit:.0f}M = equity ${equity_exit:.0f}M   (debt repaid: ${debt0-debt_exit:.0f}M = {1-debt_exit/debt0:.0%})")
print(f"levered   : {moic_lev:.2f}x  IRR {irr_lev:.1%}")
print(f"all cash  : {moic_cash:.2f}x  IRR {irr_cash:.1%}")
