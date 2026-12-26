moon: "1.0"
doc: |
    Catmull-Rom interpolation of a table of stations: every column runs smoothly
    through the given rows. Returns the refined table.
params:
    rows:
        default: [[0, 0], [1, 1]]
        doc: Table of stations, one row per station.
    steps:
        default: 8
        doc: Samples per span between two stations.
render:
    expression: |
        const P = Array.from(params.rows, r => Array.from(r))
        const n = P.length, m = params.steps, out = []
        const at = i => P[Math.max(0, Math.min(n - 1, i))]
        for (let i = 0; i < n - 1; i++) {
            const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2)
            for (let j = 0; j < m; j++) {
                const t = j / m, t2 = t * t, t3 = t2 * t
                out.push(b.map((_, k) => 0.5 * (2 * b[k] + (c[k] - a[k]) * t
                    + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t2
                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t3)))
            }
        }
        out.push(P[n - 1].slice())
        return Data(out)
