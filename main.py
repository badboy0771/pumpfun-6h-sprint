"""Pump.fun 6H paper bot: strict launch rider.

Strategy (written from scratch for this bounty):
  - Watch the hello message, then every batch of chain events. A new launch
    only becomes a candidate shortly after its CreateEvent, while it is still
    young (age in slots), has attracted real buyers (real SOL reserves in a
    band), and its price has already ticked up from its first print.
  - Buy a small fixed stake (0.015 SOL) per coin, at most 5 open positions,
    at most 2 new buys per batch. One buy per mint per batch, sized down to
    the harness cap (100 bps of real reserves) when that cap binds.
  - Exit a position on take-profit, hard stop-loss, a trailing stop once the
    peak is high enough, or a hold cap in slots. Sell the whole holding.
  - Deterministic: no randomness, no clock, no network, no environment.
    Iteration order is first-seen order of the curves dict (insertion
    ordered), so the orders emitted per batch are identical across runs.
    Diagnostics go to stderr only; stdout carries replies alone.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot

LAMPORTS_PER_SOL = makefun_bot.LAMPORTS_PER_SOL

# ---- parameters (FINAL v4: v2 entry, quick scalp exits — best of sweep) ----
STAKE_LAMPORTS = 15_000_000          # 0.015 SOL per buy
MIN_BUY_LAMPORTS = 10_000_000        # guardrail counts buys >= 0.01 SOL
MAX_OPEN = 5
MAX_BUYS_PER_BATCH = 1
MAX_AGE_SLOTS = 90                   # launch must be at most ~36 s old
MIN_TRADES = 5                       # real early trading must already exist
MIN_REAL_SOL = 2.0                   # real quote reserves lower bound
MAX_REAL_SOL = 30.0                  # real quote reserves upper bound
MIN_UP_BPS = 800                     # price must be >= +8% vs first print
SLIPPAGE_BPS = 500
TAKE_PROFIT = 1.50                   # bank +50% quickly, before the reversal
STOP_LOSS = 0.90                     # sell all at -10%
TRAIL_ARM = 1.25                     # trailing stop arms at +25% peak
TRAIL_GIVEBACK = 0.85                # sell if price falls to 85% of peak
HOLD_MAX_SLOTS = 2000                # ~13 min max hold

# mint -> first-seen info, kept in first-seen order
_seen = {}
# mint -> entry tracking for open positions
_track = {}


def _price(curve):
    if curve.virtual_token_reserves <= 0:
        return None
    return curve.virtual_quote_reserves / curve.virtual_token_reserves


def _note_seen(state):
    slot = state.slot
    for mint, curve in state.curves.items():
        if mint in _seen:
            continue
        price = _price(curve)
        if price is None:
            continue
        _seen[mint] = {
            "first_slot": curve.created_slot if curve.created_slot is not None else slot,
            "first_price": price,
        }


def _exits(state, orders):
    slot = state.slot
    pending_sells = {
        p.order["mint"] for p in state.pending.values() if p.order["side"] == "sell"
    }
    for mint, holding in list(state.positions.items()):
        if mint in pending_sells:
            continue
        curve = state.curves.get(mint)
        if curve is None or curve.complete:
            continue
        price = _price(curve)
        if price is None or holding.token_amount <= 0 or holding.cost_lamports <= 0:
            continue
        entry = holding.cost_lamports / holding.token_amount
        info = _track.get(mint)
        if info is None:
            info = {"peak": price, "entry_slot": slot}
            _track[mint] = info
        if price > info["peak"]:
            info["peak"] = price
        ratio = price / entry
        peak_ratio = info["peak"] / entry
        reason = None
        if ratio >= TAKE_PROFIT:
            reason = "tp"
        elif ratio <= STOP_LOSS:
            reason = "sl"
        elif peak_ratio >= TRAIL_ARM and price <= info["peak"] * TRAIL_GIVEBACK:
            reason = "trail"
        elif slot - info["entry_slot"] >= HOLD_MAX_SLOTS:
            reason = "holdcap"
        if reason is not None:
            orders.append({
                "side": "sell",
                "mint": mint,
                "token_amount": holding.token_amount,
                "max_slippage_bps": SLIPPAGE_BPS,
            })
            _track.pop(mint, None)
            print(f"exit {reason} {mint[:8]} ratio={ratio:.3f}", file=sys.stderr)


def _entries(state, orders):
    slot = state.slot
    if state.committed_position_count() >= MAX_OPEN:
        return
    if state.free_cash_lamports() < STAKE_LAMPORTS + state.tx_fee_lamports() + 1_000_000:
        return
    buys = 0
    pending_buys = {
        p.order["mint"] for p in state.pending.values() if p.order["side"] == "buy"
    }
    for mint, curve in state.curves.items():
        if buys >= MAX_BUYS_PER_BATCH:
            break
        if mint in state.positions or mint in pending_buys:
            continue
        if curve.complete:
            continue
        info = _seen.get(mint)
        if info is None:
            continue
        age = slot - info["first_slot"]
        if age < 0 or age > MAX_AGE_SLOTS:
            continue
        if curve.trades < MIN_TRADES:
            continue
        real_sol = curve.real_quote_reserves / LAMPORTS_PER_SOL
        if real_sol < MIN_REAL_SOL or real_sol > MAX_REAL_SOL:
            continue
        price = _price(curve)
        if price is None:
            continue
        if price < info["first_price"] * (1.0 + MIN_UP_BPS / 10_000.0):
            continue
        quote = min(STAKE_LAMPORTS, state.max_buy_lamports(mint))
        if quote < MIN_BUY_LAMPORTS:
            continue
        orders.append({
            "side": "buy",
            "mint": mint,
            "quote_lamports": quote,
            "max_slippage_bps": SLIPPAGE_BPS,
        })
        pending_buys.add(mint)
        _track[mint] = {"peak": price, "entry_slot": slot}
        buys += 1
        print(f"buy {mint[:8]} age={age} real={real_sol:.2f} quote={quote}", file=sys.stderr)


def on_batch(state, batch):
    _note_seen(state)
    orders = []
    _exits(state, orders)
    _entries(state, orders)
    return orders


def on_hello(state):
    print(
        f"hello seed={state.hello.get('seed')} caps={state.hello.get('caps')}",
        file=sys.stderr,
    )


makefun_bot.run(on_batch, on_hello=on_hello)
