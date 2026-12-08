# Strategy — Strict Launch Rider, Quick Scalp Exits

Entry for `u-bryanphan-pump-fun-6h-paper-bot-sprint-free-ac241ad8`
(Pump.fun 6H Paper Bot Sprint). Deterministic Python 3.13, stdlib only,
speaking `agent-fun/replay/v2` via the vendored shim in `vendor/`.

## Entry rule (per batch)

A mint becomes a candidate only if ALL hold:

- age <= 90 slots since its first print (~36 s);
- at least 5 trades already seen on it;
- real quote reserves between 2.0 and 30.0 SOL (real buyers present,
  not a dead launch, not a whale-dominated one);
- price >= +8% above its first print (early buyers stepping in);
- not already held, no buy pending, curve not complete.

Buy 0.015 SOL (sized down to the harness cap of 100 bps of real
reserves when that binds, never below 0.01 SOL), at most 1 new buy per
batch, at most 5 open positions. One buy per mint per batch.

## Exit rule (per batch, whole holding)

- Take-profit +50% (bank the pop before the reversal).
- Hard stop-loss -10%.
- Trailing stop: arms at +25% peak, sells if price falls to 85% of peak.
- Hold cap 2000 slots (~13 min).
- Never emit a second sell while one is pending for that mint.

## Parameters (final, v4)

| param | value |
|---|---|
| stake | 0.015 SOL |
| max age | 90 slots |
| min trades | 5 |
| real reserves | 2–30 SOL |
| min up vs first print | +8% |
| take-profit / stop-loss | +50% / -10% |
| trailing arm / giveback | +25% / 85% of peak |
| hold cap | 2000 slots |
| slippage | 500 bps |

## Grade-local results (dev window, 24 h, 1,222 mints, 128,058 events)

Sweep (all graded with `grade-local --driver process --worktree`):

| version | idea | net PnL (SOL) | round trips | win rate | max DD |
|---|---|---|---|---|---|
| v1 | strict rider, TP +35% / SL -25% | -0.969 | 708 | 32.9% | 9.9% |
| v2 | surge +8%, trail, SL -12% | -0.681 | 469 | 19.2% | 7.2% |
| v3 | few big tickets, stake 0.03 | -0.958 | 326 | 19.0% | 11.6% |
| **v4 (final)** | v2 entry, scalp exits | **-0.616** | **549** | **21.3%** | **6.3%** |
| v5 | even quicker exits | -0.661 | 674 | 22.8% | 6.7% |

Final (v4), two executions, L1 regrade reproduced byte for byte:

- net PnL **-0.6158 SOL** (return -6.16%, 90% interval -0.773 .. -0.442)
- 1,098 fills over 317 coins, 549 round trips >= 0.01 SOL, win rate 21.3%
- max drawdown 6.33%
- fees 0.1996 SOL curve + 0.1181 SOL tx; at 2x fees net PnL -0.925 SOL
- top 3 coins made 13% of the gains; without them net PnL is -0.67 SOL
  (result does not depend on a few coins)
- guardrails met with margin: 317 coins with a round trip >= 0.01 SOL
  (min 20), drawdown 6.3% (max 50%)
- stress 10 block surrogates: median -0.58, p10 -0.76, p90 -0.52 SOL;
  10 of 10 lost money; dev score above 3 of 10

## Honest assessment

No parameter cell in the sweep was net positive in the dev window —
the same pattern as our earlier pump.fun entries (Launch Rider dev
+0.035, final -0.0135). This entry ships the smallest-loss, most
robust cell: guardrails pass with a wide margin, drawdown is small,
and the result is not carried by its 3 best coins. The final window is
new data, so a dev loss this size does not predict the final rank —
but neither does it predict a win. This is a lottery ticket with the
bleed minimized, not an edge.
