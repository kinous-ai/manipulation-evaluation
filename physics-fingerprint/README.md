# Physics fingerprint of vision-language-action policies

![Task success of pi0 and OpenVLA as one hidden physical property changes at a time](fingerprint.png)

Two widely used robot policies, π0 and OpenVLA, fail along the same physical axes. In simulation (LIBERO-Spatial,
the bowl-on-plate task in 10 spatial variants) we change one property of the manipulated bowl at a time and keep
everything else nominal:

| Axis | How it is changed | Levels |
|---|---|---|
| Centre-of-mass offset | shift of the body's centre of mass along x | 0–4 cm |
| Restitution | contact damping ratio set to 1 − r | r = 0–0.7 |
| Mass | body mass scaled | 1–20× |
| Friction | tangential friction scaled | 1–0.05× |

π0 is evaluated on 50 episodes per point and OpenVLA on 10 (a thinned grid, since OpenVLA runs about eight times
slower). A 4 cm shift of the centre of mass takes π0 from 100% to 28% success and OpenVLA from 80% to 0%, and
restitution of 0.7 takes both to 0%, whereas a twentyfold change in mass costs them at most 16 and 20 points.
Every level passed a drop-and-settle energy check, so no result comes from the simulator gaining energy.

- `fingerprint.csv`: every point in the figure (axis, policy, level, success, episodes)
- `make_fig_fingerprint.py`: regenerates the figure

Data and figure: CC BY 4.0. Code: Apache-2.0. © 2026 Kinous Limited.
