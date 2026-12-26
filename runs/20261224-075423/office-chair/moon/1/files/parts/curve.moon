moon: "1.0"
doc: |
    Smooth curve through a table of knots. Every column is interpolated together; the
    first `chord` columns set the spacing. Returns a [rows, columns] tensor.
params:
    knots:
        default: [[0, 0], [1, 0], [1, 1]]
        doc: One knot per row, any number of columns.
    per:
        default: 5
        doc: Samples per knot span.
    chord:
        default: 2
        doc: Leading columns that measure the distance between knots.
    closed:
        default: false
        doc: Join the last knot back to the first.
render:
    expression: |
        const P = params.knots.map(r => [...r])
        const n = P.length, m = P[0].length, per = params.per, closed = params.closed
        const at = i => closed ? P[(i + n) % n] : P[Math.max(0, Math.min(n - 1, i))]
        const h = i => {
            const a = at(i), b = at(i + 1)
            let s = 0
            for (let k = 0; k < params.chord; k++) s += (b[k] - a[k]) ** 2
            return Math.max(Math.sqrt(s), 1e-6)
        }
        const slope = i => {
            if (!closed && i === 0) return at(0).map((v, k) => (at(1)[k] - v) / h(0))
            if (!closed && i === n - 1) return at(n - 1).map((v, k) => (v - at(n - 2)[k]) / h(n - 2))
            const h0 = h(i - 1), h1 = h(i)
            return at(i).map((v, k) => ((at(i + 1)[k] - v) / h1 * h0 + (v - at(i - 1)[k]) / h0 * h1) / (h0 + h1))
        }
        const out = []
        const spans = closed ? n : n - 1
        for (let i = 0; i < spans; i++) {
            const a = at(i), b = at(i + 1), ma = slope(i), mb = slope(closed ? (i + 1) % n : i + 1), hi = h(i)
            for (let j = 0; j < per; j++) {
                const t = j / per, t2 = t * t, t3 = t2 * t
                out.push(a.map((v, k) => (2 * t3 - 3 * t2 + 1) * v + (t3 - 2 * t2 + t) * hi * ma[k]
                    + (3 * t2 - 2 * t3) * b[k] + (t3 - t2) * hi * mb[k]))
            }
        }
        if (!closed) out.push([...P[n - 1]])
        return Data(out)
