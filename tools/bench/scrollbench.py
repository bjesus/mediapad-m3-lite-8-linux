#!/usr/bin/env python3
"""Automated scrolling benchmark: a 5000-row libadwaita-style list that scrolls itself
(fast flicks + slow drags) for DURATION seconds; prints frame timing and CPU usage."""
import gi, os, sys, time, resource, math
gi.require_version("Gtk", "4.0"); gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, GLib, Gio, Gdk

DURATION = float(os.environ.get("BENCH_SECONDS", "20"))
ROWS = 5000
label = os.environ.get("BENCH_LABEL", os.environ.get("GSK_RENDERER", "default"))

class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.cpn.ScrollBench")
        self.frames = []        # presentation timestamps (us)
        self.t_start = None
        self.phoc_pid = next((int(p) for p in os.listdir("/proc") if p.isdigit() and
                              open(f"/proc/{p}/comm").read().strip() == "phoc"), None)

    def phoc_cpu(self):
        if not self.phoc_pid: return 0
        f = open(f"/proc/{self.phoc_pid}/stat").read().split()
        return (int(f[13]) + int(f[14])) / os.sysconf("SC_CLK_TCK")

    def do_activate(self):
        win = Adw.ApplicationWindow(application=self, title="ScrollBench")
        store = Gtk.StringList.new([f"Row {i}: the quick brown fox jumps over the lazy dog {i*7919 % 10007}" for i in range(ROWS)])
        factory = Gtk.SignalListItemFactory()
        heavy = os.environ.get("BENCH_ROW", "adw") == "adw"
        def setup(_f, item):
            if heavy:
                row = Adw.ActionRow(); row.add_prefix(Gtk.Image.new_from_icon_name("folder-symbolic"))
                row.add_suffix(Gtk.Switch(valign=Gtk.Align.CENTER))
            else:
                row = Gtk.Box(spacing=12, margin_top=10, margin_bottom=10, margin_start=12)
                row.append(Gtk.Image.new_from_icon_name("folder-symbolic")); row.append(Gtk.Label(xalign=0))
            item.set_child(row)
        def bind(_f, item):
            c = item.get_child()
            if heavy:
                c.set_title(item.get_item().get_string()); c.set_subtitle("subtitle text with some detail")
            else:
                c.get_last_child().set_label(item.get_item().get_string())
        factory.connect("setup", setup); factory.connect("bind", bind)
        lv = Gtk.ListView(model=Gtk.NoSelection(model=store), factory=factory)
        lv.add_css_class("boxed-list")
        self.sw = Gtk.ScrolledWindow(child=lv, vexpand=True)
        tv = Adw.ToolbarView(); tv.add_top_bar(Adw.HeaderBar()); tv.set_content(self.sw)
        win.set_content(tv); win.maximize(); win.present()
        win.add_tick_callback(self.tick)
        self.adj = self.sw.get_vadjustment()
        self.cpu0 = resource.getrusage(resource.RUSAGE_SELF); self.pc0 = self.phoc_cpu()

    def tick(self, widget, clock):
        now = clock.get_frame_time()
        if self.t_start is None: self.t_start = now
        t = (now - self.t_start) / 1e6
        if t > DURATION: self.finish(); return False
        self.frames.append(now)
        # scrolling profile: alternating 2 s fast flicks (3000 px/s) and 2 s slow drags (300 px/s)
        phase = int(t // 2) % 4
        speed = 3000 if phase in (0, 2) else 300
        direction = 1 if phase in (0, 1) else -1
        dt = 1 / 60
        v = self.adj.get_value() + direction * speed * dt
        upper = self.adj.get_upper() - self.adj.get_page_size()
        self.adj.set_value(max(0, min(upper, v)))
        return True

    def finish(self):
        cpu1 = resource.getrusage(resource.RUSAGE_SELF); pc1 = self.phoc_cpu()
        d = [(b - a) / 1000 for a, b in zip(self.frames, self.frames[1:])]
        d.sort(); n = len(d)
        avg = sum(d) / n; p95 = d[int(n * 0.95)]; mx = d[-1]
        jank = sum(1 for x in d if x > 33)
        app = (cpu1.ru_utime - self.cpu0.ru_utime) + (cpu1.ru_stime - self.cpu0.ru_stime)
        print(f"{label:22s} frames={n:4d} avg={avg:5.1f}ms ({1000/avg:4.0f} fps) p95={p95:5.1f}ms max={mx:5.0f}ms "
              f"janks>33ms={jank:3d} app_cpu={100*app/DURATION:3.0f}% phoc_cpu={100*(pc1-self.pc0)/DURATION:3.0f}%", flush=True)
        self.quit()

App().run([])
