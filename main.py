"""BTC Ledger bot: momentum trend-rider on ETH/SOL/RAY vs BTC (15m candles).
Protocol: read one JSON candle per line on stdin, answer one JSON decision
per line on stdout. Stdlib only, deterministic integer math, no I/O besides
stdin/stdout. Self-simulates fills (next-open, 0.3% fee) to size correctly.
"""
import sys, json

E0 = 10**12  # 1 BTC in pBTC
A = ("ETH", "SOL", "RAY")
# thresholds in bps: 2h / 8h / 24h momentum, trail stop, equity-DD guard
E8, E32, E96, TRAIL, GUARD, COOL, FLAT, NOBUY, BP = 40, 80, 0, 800, 300, 24, 286, 280, 50

cash = E0
pos = {a: 0 for a in A}
pend = []  # (asset, side 0=buy/1=sell, amount) not yet filled
last, hist, pk = {}, {a: [] for a in A}, {a: 0 for a in A}
peak_e = E0
cool, step, pt = -1, -1, None


def val(q, p):
    return q * p // E0


def equity():
    e = cash
    for a in A:
        if pos[a] and a in last:
            e += val(pos[a], last[a])
    return e


def mom(a, n):
    h = hist[a]
    if len(h) < n + 1:
        return None
    return (h[-1] - h[-n - 1]) * 10000 // h[-n - 1]


def out(d):
    sys.stdout.write(json.dumps(d, separators=(",", ":")) + "\n")
    sys.stdout.flush()


for line in sys.stdin:
    try:
        m = json.loads(line)
        a, op, cl = m["asset"], int(m["open"]), int(m["close"])
    except Exception:
        out({"action": "hold"})
        continue
    if m.get("t") != pt:
        pt, step = m.get("t"), step + 1
    keep = []  # settle this asset's pending orders at this open
    for pa, side, amt in pend:
        if pa != a:
            keep.append((pa, side, amt))
            continue
        if side == 0:
            if amt <= cash:
                q = (amt * 9970 // 10000) * E0 // op
                if q:
                    cash -= amt
                    pos[a] += q
        else:
            q = amt if amt < pos[a] else pos[a]
            if q:
                cash += val(q, op) * 9970 // 10000
                pos[a] -= q
    pend = keep
    last[a] = cl
    hist[a].append(cl)
    if len(hist[a]) > 200:
        hist[a] = hist[a][-120:]
    e = equity()
    if e > peak_e:
        peak_e = e
    d = {"action": "hold"}
    # guard: equity down >=3% from peak -> flatten all, 24-step cooldown
    if (peak_e - e) * 10000 // peak_e >= GUARD:
        cool = step + COOL
        if pos[a]:
            d = {"action": "sell", "pct": 100}
    elif step < cool:
        if pos[a]:
            d = {"action": "sell", "pct": 100}
    elif step >= FLAT:  # last useful exit: fills at open of final step
        if pos[a]:
            d = {"action": "sell", "pct": 100}
    elif pos[a]:  # holding: 8% trailing stop from peak close since entry
        if cl > pk[a]:
            pk[a] = cl
        if (pk[a] - cl) * 10000 // pk[a] >= TRAIL:
            d = {"action": "sell", "pct": 100}
    elif step < NOBUY:  # entry: 2h>=+0.4% and 8h>=+0.8% and 24h>=0
        m8, m32, m96 = mom(a, 8), mom(a, 32), mom(a, 96)
        if m8 is not None and m32 is not None and m96 is not None and \
                m8 >= E8 and m32 >= E32 and m96 >= E96:
            pct = BP
            spend = e * pct // 100
            avail = cash - sum(x[2] for x in pend if x[1] == 0)
            if spend > avail:
                pct = avail * 100 // e if e else 0
            if pct >= 20:
                pk[a] = cl
                d = {"action": "buy", "pct": pct}
    if d["action"] == "buy":
        pend.append((a, 0, e * d["pct"] // 100))
    elif d["action"] == "sell":
        pend.append((a, 1, (e * d["pct"] // 100) * E0 // cl))
    out(d)
