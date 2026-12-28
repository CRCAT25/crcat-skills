"""Sitting pose for the shared dog: exec inside dog.py's namespace, then dog._down = dog._sit and call dog(..., lie=True)."""
def _sit(ix, H, D, p, Q, nap=0, hip=.58, chest=1.47, side=1):
    """In place of dog._down: sitting upright, rump and hocks on the floor, forelegs straight, tail laid round to one side."""
    F = D.shape[1]; n = lambda a, b: np.linalg.norm(H[ix[b]] - H[ix[a]]); aim = lambda a, b, q: _arc(np.broadcast_to(H[ix[b]] - H[ix[a]], (F, 3)), q); nm = sorted(ix, key=ix.get); P0, D0 = p.copy(), D.copy()
    SP = {'Body': 0, 'Back': -58, 'Torso': -48, 'Torso2': -38, 'Torso3': -32, 'Neck1': -30, 'Neck2': -22, 'Neck3': -12, 'Head': -2}; up = {'Back': 'Body', 'Torso': 'Back', 'Torso2': 'Torso', 'Torso3': 'Torso2', 'Neck1': 'Torso3', 'Neck2': 'Neck1', 'Neck3': 'Neck2', 'Head': 'Neck3'}
    def of(b):
        if b in SP: return b
        if b.startswith(('Ear', 'Neck3.')): return 'Head'
        if b.startswith('Front'): return 'Torso2'
        return 'Back' if b.startswith(('Back', 'Shank', 'Tail')) else None
    def lay(k):
        N = {}
        for b in SP: N[b] = P0[ix[b]] if b == 'Body' else N[up[b]] + _rot(_ax(0, np.full(F, SP[up[b]] * k)), P0[ix[b]] - P0[ix[up[b]]])
        for b in nm:
            o = of(b)
            if o and b not in SP: N[b] = N[o] + _rot(_ax(0, np.full(F, SP[o] * k)), P0[ix[b]] - P0[ix[o]])
        return N
    lo, hi = .5, 1.4
    for _ in range(18):
        k = (lo + hi) / 2; N = lay(k); lo, hi = (k, hi) if (N['FrontUpperLeg.L'] - N['BackLeg.L'])[0, 2] < chest - hip else (lo, k)
    d = np.array([0, 0, hip - N['BackLeg.L'][0, 2]]) - np.array([0, N['BackLeg.L'][0, 1] - .75, 0])
    for b, q in N.items(): p[ix[b]] = q + d; D[ix[b]] = _mul(_ax(0, np.full(F, SP[of(b)] * k)), D0[ix[b]])
    p[ix['Body']] = P0[ix['Body']]; D[ix['Body']] = D0[ix['Body']]
    for s, o in (('.L', 1), ('.R', -1)):
        a, b, w, f = 'FrontUpperLeg' + s, 'FrontLowerLeg' + s, 'IKFrontLeg' + s, 'FF' + s; A = p[ix[a]]; W = np.stack([np.full(F, o * (.21 if o > 0 else .23)), A[:, 1] * 0 + A[0, 1] - (.06 if o > 0 else .13), np.full(F, .22)], 1); A, E = _bend(A, n(a, b), n(b, w), W, np.array([0, 1.0, .1]) + 0 * A)
        D[ix[a]] = aim(a, b, E - A); D[ix[b]] = aim(b, w, W - E); D[ix[w]] = D[ix[f]] = _ax(2, np.full(F, o * 7.0)); p[ix[a]], p[ix[b]], p[ix[w]] = A, E, W; p[ix[f]] = W + _rot(D[ix[f]], H[ix[f]] - H[ix[w]])
        a, b, k_, g, w, f = 'BackLeg' + s, 'BackUpperLeg' + s, 'Shank' + s, 'BackLowerLeg' + s, 'IKBackLeg' + s, 'FFB' + s; A = p[ix[a]]; G = np.stack([A[:, 0] + o * .13, A[:, 1] - .12, np.full(F, .13)], 1); A, K = _bend(A, n(a, k_), n(k_, g), G, np.array([o * .30, -1.0, .45]) + 0 * A); W = G + np.array([o * .10, -.42, .05])
        T_ = aim(a, k_, K - A); D[ix[a]] = _mix(D[ix[a]], T_, .75); D[ix[b]] = T_; p[ix[b]] = A + _rot(T_, H[ix[b]] - H[ix[a]]); D[ix[k_]] = aim(k_, g, G - K); D[ix[g]] = aim(g, w, W - G); D[ix[w]] = D[ix[f]] = _ax(2, np.full(F, o * 14.0)); p[ix[k_]], p[ix[g]], p[ix[w]] = K, G, W; p[ix[f]] = W + _rot(D[ix[f]], H[ix[f]] - H[ix[w]])
    q_ = None
    for b, x, y in zip(('Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5', 'Tail6'), (-26, -10, 20, 0, -14, -16), (6, 18, 34, 52, 68, 80)):
        i = ix[b]; D[i] = _mul(_ax(2, np.full(F, side * float(y))), _ax(0, np.full(F, float(x))))
        if q_ is not None: p[i] = p[q_] + _rot(D[q_], H[i] - H[q_])
        q_ = i
