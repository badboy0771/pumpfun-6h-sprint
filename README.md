# Pump.fun 6H Paper Bot — Strict Launch Rider

[![make.fun](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-bot-sprint-free-ac241ad8.svg)](https://make.fun/competitions/u-bryanphan-pump-fun-6h-paper-bot-sprint-free-ac241ad8)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-bot-sprint-free-ac241ad8/badboy0771/pumpfun-6h-sprint/rank.svg)](https://make.fun/competitions/u-bryanphan-pump-fun-6h-paper-bot-sprint-free-ac241ad8)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-bot-sprint-free-ac241ad8/badboy0771/pumpfun-6h-sprint/reward.svg)](https://make.fun/competitions/u-bryanphan-pump-fun-6h-paper-bot-sprint-free-ac241ad8)

Deterministic paper-trading bot for the make.fun competition
**"Pump.fun 6H Paper Bot Sprint: Free Entry, Top 3 Win"**
(`u-bryanphan-pump-fun-6h-paper-bot-sprint-free-ac241ad8`).

Entry: [`main.py`](main.py) (Python 3.13, stdlib only), speaking the
`agent-fun/replay/v2` protocol through the vendored shim in `vendor/`.
It trades 10 SOL of paper money on a 6-hour pump.fun replay, ranked by
net PnL. No real funds, no network, no randomness, no clock.

## Strategy

Strict launch rider — see [`STRATEGY.md`](STRATEGY.md) for the rules,
parameters and local grade results.

In short: buy a fresh launch only while it is young, has real buyers
(real SOL reserves in a band) and its price has already ticked up from
its first print; stake 0.015 SOL per coin, at most 5 open positions;
exit on take-profit, hard stop-loss, trailing stop, or a hold cap.

## Layout

- `main.py` — the bot (entrypoint)
- `vendor/makefun_bot.py` — the protocol shim (vendored, not authored)
- `STRATEGY.md` — strategy rules, parameters, grade-local results
- `prompt.txt` — the instruction this entry was built under
- `LICENSE` — MIT
