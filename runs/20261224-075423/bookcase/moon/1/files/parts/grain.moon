moon: "1.0"
doc: |
    Lays a wood texture on a finished part so that the grain follows `along`. Every flat
    side of the part shows its own cut-out of the texture sheet, chosen by `seed`;
    end faces show a short patch. Normals are averaged by area over edges below `crease`
    degrees, so flat sides stay flat and only the rounded edges shade round.
params:
    part:
        op: Box
        with:
            size: [0.1, 0.02, 0.04]
    material:
        op: Material
        with:
            color: [0.5, 0.4, 0.3, 1]
    top_material:
        default: null
        doc: Material of the faces that look straight up, if it differs.
    along:
        default: [1, 0, 0]
        doc: Grain direction (unit vector).
    side:
        default: [0, 1, 0]
        doc: Normal of one long side, square to the grain (unit vector).
    seed: 1
    sheet:
        default: [2.0, 0.5]
        doc: Size of the texture sheet in metres, along and across the grain.
    crease: 50
render:
    expression: |
        const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
        const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
        const rnd = k => { const s = Math.sin(params.seed * 12.9898 + k * 78.233) * 43758.5453; return s - Math.floor(s) }
        const g = [...params.along], b1 = [...params.side], b2 = cross(g, b1)
        const [L, W] = [...params.sheet]
        const out = params.part.meshes.flatMap(m => {
            const V = JSON.parse(JSON.stringify(m.vertices))
            const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
            const area = ([a, b, c]) => cross(sub(V[b], V[a]), sub(V[c], V[a]))
            // triangles without area draw nothing; drop them
            const T = JSON.parse(JSON.stringify(m.triangles)).filter(t => Math.hypot(...area(t)) > 1e-11)
            const F = T.map(area), S = F.map(n => Math.hypot(...n))
            const at = V.map(p => p.map(c => Math.round(c * 2e5)).join())
            const near = {}
            T.forEach((t, f) => t.forEach(i => { (near[at[i]] = near[at[i]] || []).push(f) }))
            const limit = Math.cos(params.crease * Math.PI / 180)
            const smooth = (i, f) => {
                const n = [0, 0, 0]
                for (const o of near[at[i]]) if (dot(F[o], F[f]) > limit * S[o] * S[f]) for (let k = 0; k < 3; k++) n[k] += F[o][k]
                const l = Math.hypot(...n)
                return n.map(c => c / l)
            }
            const vertices = [], normals = [], faces = []
            const box = {}
            T.forEach((t, f) => {
                const n = F[f], l = S[f]
                const dg = dot(n, g) / l, d1 = dot(n, b1) / l, d2 = dot(n, b2) / l
                const end = Math.abs(dg) > 0.75
                const first = Math.abs(d1) >= Math.abs(d2)
                const key = end ? (dg > 0 ? 0 : 1) : first ? (d1 > 0 ? 2 : 3) : (d2 > 0 ? 4 : 5)
                for (const i of t) {
                    const p = V[i]
                    const uv = end ? [dot(p, b2), dot(p, b1)] : [dot(p, g), dot(p, first ? b2 : b1)]
                    const q = box[key] = box[key] || [1e9, 1e9, -1e9, -1e9]
                    q[0] = Math.min(q[0], uv[0]); q[1] = Math.min(q[1], uv[1])
                    q[2] = Math.max(q[2], uv[0]); q[3] = Math.max(q[3], uv[1])
                    vertices.push(p); normals.push(smooth(i, f)); faces.push([key, uv])
                }
            })
            const materialUVs = faces.map(([k, uv]) => {
                const q = box[k]
                const u0 = rnd(k * 2 + 1) * Math.max(0, L - (q[2] - q[0]))
                const v0 = rnd(k * 2 + 2) * Math.max(0, W - (q[3] - q[1]))
                return [(uv[0] - q[0] + u0) / L, (uv[1] - q[1] + v0) / W]
            })
            const pick = (keep, material) => {
                const triangles = T.flatMap((_, f) => keep(f) ? [[3 * f, 3 * f + 1, 3 * f + 2]] : [])
                const ids = triangles.flat()
                return Mesh({
                    vertices: ids.map(i => vertices[i]), normals: ids.map(i => normals[i]),
                    materialUVs: ids.map(i => materialUVs[i]),
                    triangles: triangles.map((_, i) => [3 * i, 3 * i + 1, 3 * i + 2]), material,
                })
            }
            if (!params.top_material) return [pick(() => true, params.material)]
            const up = f => F[f][1] > 0.99 * S[f]
            return [pick(f => !up(f), params.material), pick(up, params.top_material)]
        })
        return Group(out)
    produces: MESHES
