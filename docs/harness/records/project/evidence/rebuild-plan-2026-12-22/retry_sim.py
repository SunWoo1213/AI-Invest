"""Selection effect of 'retry until the judge passes'. Stdlib only, no LLM.

Model (per draft):
  q = P(draft is good)            (writer quality on that report-day)
  t = P(judge+gates accept | good) (true-accept rate)
  f = P(judge+gates accept | bad)  (false-accept rate)
Loop: draw drafts until one is accepted or N drafts are spent. Accepted draft is published.
"""
import random

def iid(q, t, f, N):
    a = q * t + (1 - q) * f
    y = 1 - (1 - a) ** N
    bad_share = (1 - q) * f / a if a else float("nan")
    drafts = (1 - (1 - a) ** N) / a if a else N
    return dict(yield_=y, bad_share=bad_share, bad_per_day=y * bad_share, good_per_day=y * (1 - bad_share), drafts=drafts)

def mixture(u, q, t, f, N):
    """Fraction u of report-days are unfixable (q=0: missing data, prompt contradiction, judge blind input)."""
    U = iid(0.0, t, f, N)
    F = iid(q, t, f, N)
    pub = u * U["yield_"] + (1 - u) * F["yield_"]
    bad = u * U["yield_"] * 1.0 + (1 - u) * F["yield_"] * F["bad_share"]
    return dict(yield_=pub, bad_share=bad / pub if pub else float("nan"), bad_per_day=bad)

def adaptive(q, t, f, g, N):
    """Illustrative assumption: each rewrite that sees the judge's objection makes bad drafts g times likelier
    to pass the judge (writer learns to satisfy the judge, not to be right). f_k = min(1, f*g**(k-1))."""
    alive, pub_good, pub_bad = 1.0, 0.0, 0.0
    for k in range(1, N + 1):
        fk = min(1.0, f * g ** (k - 1))
        pub_good += alive * q * t
        pub_bad += alive * (1 - q) * fk
        alive *= 1 - (q * t + (1 - q) * fk)
    y = pub_good + pub_bad
    return dict(yield_=y, bad_share=pub_bad / y if y else float("nan"), bad_per_day=pub_bad)

def mc_iid(q, t, f, N, trials, rng):
    pub = bad = 0
    for _ in range(trials):
        for _ in range(N):
            good = rng.random() < q
            if rng.random() < (t if good else f):
                pub += 1
                bad += (not good)
                break
    return pub / trials, (bad / pub if pub else float("nan"))

def pct(x):
    return f"{100*x:5.1f}%"

Ns = [1, 3, 7, 21, 50, 200]

print("== A. Independent drafts: yield, bad share among published, bad publications per report-day ==")
print("q    t    f     " + "  ".join(f"N={n:<3} yield/bad-share/bad-per-day" for n in Ns[:1]) + " ... (one row per N below)")
for q in (0.05, 0.2, 0.5, 0.8):
    for f in (0.02, 0.05, 0.1, 0.2):
        t = 0.9
        row = [f"q={q:<4} t={t} f={f:<4}"]
        for n in Ns:
            r = iid(q, t, f, n)
            row.append(f"N={n}: Y {pct(r['yield_'])} bad|pub {pct(r['bad_share'])} bad/day {pct(r['bad_per_day'])}")
        print(" | ".join(row))
print()

print("== A0. Unfixable report-day (q=0, e.g. 005930 required topics with no data): every publication is bad ==")
for f in (0.01, 0.02, 0.05, 0.1):
    print(f"f={f:<4} " + "  ".join(f"N={n}: P(bad published) {pct(iid(0,0.9,f,n)['yield_'])}" for n in Ns))
print()

print("== B. Mixed days: u = share of report-days that are unfixable (q=0); fixable days q=0.5, t=0.9 ==")
for u in (0.1, 0.25, 0.5):
    for f in (0.02, 0.05, 0.1):
        print(f"u={u:<4} f={f:<4} " + "  ".join(
            f"N={n}: Y {pct(m['yield_'])} bad|pub {pct(m['bad_share'])}" for n in Ns for m in [mixture(u, 0.5, 0.9, f, n)]))
print()

print("== D. Illustrative: writer adapts to judge objections (bad drafts' pass rate x g per rewrite), q=0.2 t=0.9 f=0.05 ==")
for g in (1.0, 1.2, 1.5):
    print(f"g={g:<4} " + "  ".join(
        f"N={n}: Y {pct(m['yield_'])} bad|pub {pct(m['bad_share'])}" for n in Ns for m in [adaptive(0.2, 0.9, 0.05, g, n)]))
print()

print("== Monte Carlo check of A (200,000 report-days each, seed 7) ==")
rng = random.Random(7)
for (q, t, f, n) in [(0.2, 0.9, 0.05, 7), (0.2, 0.9, 0.05, 50), (0.0, 0.9, 0.05, 21), (0.5, 0.9, 0.1, 3)]:
    y, b = mc_iid(q, t, f, n, 200_000, rng)
    c = iid(q, t, f, n)
    print(f"q={q} t={t} f={f} N={n}: MC yield {pct(y)} vs formula {pct(c['yield_'])}; MC bad|pub {pct(b) if b==b else '  n/a'} vs formula {pct(c['bad_share']) if c['bad_share']==c['bad_share'] else 'n/a'}")
print()

print("== Measured history: 005930.KS, 8 pipeline runs x 7 drafts = 56 drafts, 0 passed ==")
for p in (0.01, 0.03, 0.05, 0.1):
    print(f"if per-draft pass prob were {p}: P(0 of 56) = {(1-p)**56:.4f}")
print("rule-of-three 95% upper bound on per-draft pass prob (assumes independent drafts): 3/56 =", round(3/56, 4))
print("run 2 editor: 5 PASS of 47 calls =", round(5/47, 3), "; run 1 editor: 0 of 51 (date bug, systematic)")

print()
print("== E. Mixed days: P(published draft is bad | it passed on attempt k)  (q=0.5 on fixable days, t=0.9) ==")
def bad_given_pass_at(u, q, t, f, k):
    aF = q * t + (1 - q) * f
    aU = f
    # probability of first pass exactly at attempt k, and of it being bad
    pF = (1 - aF) ** (k - 1)
    pU = (1 - aU) ** (k - 1)
    bad = u * pU * f + (1 - u) * pF * (1 - q) * f
    allp = u * pU * aU + (1 - u) * pF * aF
    return bad / allp
for u in (0.1, 0.25, 0.5):
    for f in (0.02, 0.05, 0.1):
        print(f"u={u:<4} f={f:<4} " + "  ".join(f"k={k}: {pct(bad_given_pass_at(u,0.5,0.9,f,k))}" for k in (1, 2, 3, 5, 7, 10, 21)))
