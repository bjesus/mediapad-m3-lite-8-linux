# Performance notes (2026-12-01)

Measured on the tablet (Phosh, scale 1.75, 1200×1920) with `tools/bench/`.

## App launch — tap to window (`bench-launch.sh`, via `wlrctl toplevel list`)

| App | cold | warm |
|---|---|---|
| Console | 2.0 s | 1.7–2.1 s |
| Files | 3.3 s | 2.1–2.5 s |
| Text Editor | 2.6 s | 2.0 s |
| Calculator | 6.7 s | 2.4–2.7 s |
| Settings | 5.5 s | 3.3 s |

`perf` says it is CPU-bound (no major page faults): ~27 % musl dynamic loader (eager relocation of
~100 libraries), ~20 % kernel page-fault handling, ~16 % Mesa/EGL initialisation, rest GTK/GLib/fontconfig.
`--help` (link + GApplication init, no window) costs 0.36–0.49 s. Renderer choice, `GDK_DEBUG=gl-disable`
and bypassing the uim input module change nothing measurable. Nothing cheap is left here.

## Scrolling (`scrollbench.py`: self-driven 5000-row list, 16–20 s, flicks + slow drags)

| rows | scale | renderer | fps | p95 frame | app CPU | phoc CPU |
|---|---|---|---|---|---|---|
| simple | 1.75 | cairo | 32 | 47 ms | 71 % | 14 % |
| simple | 1.75 | **gl** | **37** | 50 ms | **28 %** | 4 % |
| adw rows | 1.75 | cairo | 27 | 100 ms | 60 % | 3 % |
| adw rows | 1.75 | **gl** | **29** | 100 ms | **37 %** | 2 % |
| simple | 2 | cairo | 31 | 48 ms | 70 % | 15 % |
| simple | 2 | gl | 39 | 50 ms | 39 % | 7 % |

GL halves the app's CPU and lets phoc import GPU buffers instead of copying pixels. Integer vs fractional
output scale does not matter. Animations (`gtk4-demo` fishbowl): ~55 fps under either renderer.

## GL renderer stability

pmOS forces `GSK_RENDERER=cairo` on Adreno 505 (`/etc/profile.d/adreno-quirks.sh`, package
`soc-qcom-msm89x7-gpu`). Soak: 24/24 Settings panels and 40/40 GTK demos launch fine under GL, and any
single in-process panel switch works — but navigating ~8 panels inside one Settings process reliably ends
in `gdk_gl_context_make_current() failed` → SEGV in `gsk_renderer_render`. cairo survives 28 switches.
Root cause still open (GTK 4.24 + Mesa 26.3.1 freedreno a5xx); until it is understood, cairo stays the default.

## Other

- Boot: the greeter's compositor is up at ~30 s; ~14 s of that is before the kernel prints its first line
  (bootloader/lk2nd). The 7.7 s `msm-modem-uim-selection` only delays ModemManager, not the UI.
- Animations are already disabled (`org.gnome.desktop.interface enable-animations false`).
- Autologin (`[initial_session]` in `/etc/phrog/greetd-config.toml`) removes the greeter→session
  compositor restart at boot.
- `uim` cannot be removed (the OSK package `stevia` links `libuim`).
