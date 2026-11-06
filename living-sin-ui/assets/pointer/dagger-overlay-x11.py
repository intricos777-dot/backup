#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Living Sin - Global Animated Dagger Cursor (X11 overlay daemon)

A transparent, always-on-top, click-through window that follows the real
pointer and plays a "stab" whenever you click anywhere on X11. Runs in the
background. This is the only way to get a click-reactive cursor on Linux
(native cursor themes cannot animate on click).

On Wayland + XWayland it attaches to $DISPLAY (XWayland). On pure Wayland
the OS cursor is the static dagger theme (assets/pointer/); the animated
stab still works inside Void/supercode (platform/cursor.html) and the web UI.

Requires: python-xlib, Pillow   (pip install python-xlib Pillow)
Run:      python3 dagger-overlay-x11.py &
Quit:     pkill -f dagger-overlay-x11
"""
import os
import sys
import time
from Xlib import X, display
from Xlib.ext import shape
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IDLE = os.path.join(HERE, "dagger-idle.png")
STAB = os.path.join(HERE, "dagger-stab.png")
HOT_X, HOT_Y = 8, 8          # blade tip = cursor hotspot
WIN_W, WIN_H = 64, 64


def main():
    disp = display.Display()
    screen = disp.screen()
    root = screen.root
    root.change_attributes(event_mask=X.PointerMotionMask | X.ButtonPressMask | X.ButtonReleaseMask)

    # ARGB window for true alpha transparency
    argb_visual = None
    for dep in screen.allowed_depths:
        if dep.depth == 32:
            for v in dep.visuals:
                if v.visual_id != screen.root_visual:
                    argb_visual = v.visual_id
                    break
        if argb_visual:
            break

    visual = argb_visual or screen.root_visual
    depth = 32 if argb_visual else screen.root_depth

    win = root.create_window(
        0, 0, WIN_W, WIN_H, 0, depth,
        X.InputOutput, visual,
        event_mask=X.ExposureMask | X.StructureNotifyMask,
        background_pixmap=X.NONE,
        override_redirect=True,
        colormap=X.AllocNone,
    )
    win.set_wm_class("living-sin-dagger", "LivingSinDagger")
    net_wm_state = disp.intern_atom("_NET_WM_STATE")
    atom = disp.intern_atom("ATOM")
    above = disp.intern_atom("_NET_WM_STATE_ABOVE")
    win.change_property(net_wm_state, atom, 32, [above])
    win.change_property(disp.intern_atom("_NET_WM_WINDOW_TYPE"),
                        atom, 32, [disp.intern_atom("_NET_WM_WINDOW_TYPE_DOCK")])
    win.map()
    disp.sync()

    # dagger PNGs drawn into a pixmap at the WINDOW depth, then copy_area'd
    # onto the window. For ARGB we upload BGRA so premultiplied alpha is correct.
    def load_png(path):
        img = Image.open(path)
        w, h = img.size
        if depth == 32 and img.mode in ("RGBA", "P"):
            img = img.convert("RGBA")
            r, g, b, a = img.split()
            data = bytearray()
            for y in range(h):
                for x in range(w):
                    data.extend([b.getpixel((x, y)), g.getpixel((x, y)),
                                 r.getpixel((x, y)), a.getpixel((x, y))])
            pm = root.create_pixmap(w, h, 32)
            gc = pm.create_gc()
            pm.put_image(gc, 0, 0, w, h, X.ZPixmap, 32, 0, bytes(data))
            gc.free()
        else:
            img = img.convert("RGB")
            data = img.tobytes("raw", "BGR")
            pm = root.create_pixmap(w, h, depth)
            gc = pm.create_gc()
            pm.put_image(gc, 0, 0, w, h, X.ZPixmap, depth, 0, data)
            gc.free()
        return pm, w, h

    idle_pm, iw, ih = load_png(IDLE)
    stab_pm, sw, sh = load_png(STAB)

    def draw(pm, w, h):
        try:
            gc = win.create_gc()
            win.copy_area(gc, pm, 0, 0, w, h, 0, 0)
            gc.free()
        except Exception as e:
            print("draw warn:", e, file=sys.stderr)

    # click-through: shape the window (bounding + input) to the dagger mask
    def set_shape(path):
        img = Image.open(path).convert("RGBA")
        w, h = img.size
        alpha = img.split()[3]
        mask = root.create_pixmap(w, h, 1)
        mgc = mask.create_gc()
        mgc.change(foreground=0)
        mask.fill_rectangle(mgc, 0, 0, w, h)
        mgc.change(foreground=1)
        bw = (w + 7) // 8
        bits = bytearray(h * bw)
        px = alpha.load()
        for y in range(h):
            for x in range(w):
                if px[x, y] > 16:
                    bits[y * bw + (x >> 3)] |= (0x80 >> (x & 7))
        mask.put_image(mgc, 0, 0, w, h, X.XYBitmap, 1, 0, bytes(bits))
        mgc.free()
        try:
            win.shape_mask(0, 0, 0, 0, mask)   # 0 = Bounding (clips+shapes window)
            win.shape_mask(0, 2, 0, 0, mask)   # 2 = Input (click-through)
        except Exception as e:
            print("shape warn:", e, file=sys.stderr)

    set_shape(IDLE)

    last = [0, 0]
    stabbing = False
    stab_until = 0.0
    draw(idle_pm, iw, ih)
    disp.sync()

    while True:
        if disp.pending_events():
            ev = disp.next_event()
            t = ev.type
            if t == X.MotionNotify:
                last = [ev.event_x, ev.event_y]
            elif t == X.ButtonPress:
                stabbing = True
                stab_until = time.time() + 0.22
                last = [ev.event_x, ev.event_y]
            elif t == X.ButtonRelease:
                stabbing = False
        else:
            time.sleep(0.004)

        if stabbing and time.time() > stab_until:
            stabbing = False

        pm, w, h = (stab_pm, sw, sh) if stabbing else (idle_pm, iw, ih)
        win.configure(x=last[0] - HOT_X, y=last[1] - HOT_Y)
        draw(pm, w, h)
        disp.sync()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("dagger overlay stopped")
