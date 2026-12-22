# Cost per business day for the rebuilt pipeline. All token sizes are ASSUMED (see FINDINGS).
# Prices: USD per 1M tokens, Standard tier, fetched 2026-12-22 from official pages.
P = {
 "gpt-6-luna": (0.10, 0.50, 1.0),
 "gpt-5.6-luna": (0.20, 1.20, 1.0),
 "gpt-5.4-mini": (0.75, 4.50, 1.0),
 "gpt-6.1-terra": (1.00, 5.00, 1.0),
 "gpt-6.2-sol": (2.00, 10.00, 1.0),
 "claude-haiku-5-5": (0.10, 0.50, 1.3),   # x1.3 tokenizer note (pricing page, vs older tokenizers; vs OpenAI unknown)
 "claude-sonnet-5-6": (2.00, 10.00, 1.3),
 "claude-opus-5-6": (4.00, 20.00, 1.3),
 "gemini-3.1-flash-lite": (0.25, 1.50, 1.0),
 "gemini-3.5-flash-lite": (0.30, 2.50, 1.0),
 "gemini-3.8-flash(2027 price)": (1.50, 7.50, 1.0),
 "gemini-helium": (1.50, 7.50, 1.0),
 "deepseek-flash(peak)": (0.30, 1.20, 1.0),
 "solar-mini-4.5": (0.10, 0.40, 1.0),
 "solar-pro-4": (0.30, 1.20, 1.0),
}
# per target, per call: (input, output) tokens -- ASSUMED
A = (4000, 800)          # claim writer
B = (5300, 1500)         # one text writer (x2)
B_fix = (7300, 1500)     # text writer on repair (prev draft + critique added)
C = (8300, 500)          # editor
D = (8300, 500)          # second judge, late passes only
T = 4                    # targets per business day (upper bound: only days with an "interpret" item call models)
def cost(m, tok):
    i, o, k = P[m]; return (tok[0]*i + tok[1]*o) * k / 1e6
def day(wA, wB, wC, rounds=0, wD=None, reason=0):
    r = lambda t: (t[0], t[1] + reason)
    per = cost(wA, r(A)) + 2*cost(wB, r(B)) + cost(wC, r(C))
    per += rounds * (2*cost(wB, r(B_fix)) + cost(wC, r(C)))
    if wD: per += cost(wD, r(D))
    return per * T
print("single-model, $/business day: clean | 2 repairs | 2 repairs + 1000 reasoning tok/call")
for m in P:
    print(f"{m:30s} {day(m,m,m):.4f} | {day(m,m,m,2):.4f} | {day(m,m,m,2,reason=1000):.4f}")
opts = {
 "O1 all gpt-6-luna; D=claude-haiku-5-5": ("gpt-6-luna","gpt-6-luna","gpt-6-luna","claude-haiku-5-5"),
 "O2 writers luna; C=claude-haiku-5-5; D=gemini-3.5-flash-lite": ("gpt-6-luna","gpt-6-luna","claude-haiku-5-5","gemini-3.5-flash-lite"),
 "O3 writers luna; C=claude-sonnet-5-6; D=gpt-6.1-terra": ("gpt-6-luna","gpt-6-luna","claude-sonnet-5-6","gpt-6.1-terra"),
 "O4 A=gpt-6.1-terra, B=luna, C=claude-sonnet-5-6, D=gemini-helium": ("gpt-6.1-terra","gpt-6-luna","claude-sonnet-5-6","gemini-helium"),
 "O5 all claude-haiku-5-5; D=gpt-6-luna": ("claude-haiku-5-5","claude-haiku-5-5","claude-haiku-5-5","gpt-6-luna"),
 "O6 writers gemini-3.5-flash-lite; C=claude-haiku-5-5; D=gpt-6-luna": ("gemini-3.5-flash-lite","gemini-3.5-flash-lite","claude-haiku-5-5","gpt-6-luna"),
}
print("\nplacements, $/business day: clean | 2 repairs + D once | month(21d) worst")
for k,(a,b,c,d) in opts.items():
    w = day(a,b,c,2,d)
    print(f"{k:62s} {day(a,b,c):.4f} | {w:.4f} | {w*21:.2f}")
