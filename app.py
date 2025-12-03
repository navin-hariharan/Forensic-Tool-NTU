import os
import sys
import time
import queue
from pathlib import Path
import traceback
import pygame
from pygame import Rect
from multiprocessing import Process, Queue, set_start_method

# ------------------------------------------------
# Hide console (Windows) / blank output (others)
# ------------------------------------------------
if sys.platform.startswith("win"):
    try:
        import ctypes
        ctypes.windll.kernel32.FreeConsole()
    except Exception:
        pass
else:
    try:
        devnull = open(os.devnull, "w")
        sys.stdout = devnull
        sys.stderr = devnull
    except Exception:
        pass

# ------------------------------------------------
# Try Pillow for preview
# ------------------------------------------------
try:
    from PIL import Image
    PIL_AVAILABLE = True
except:
    PIL_AVAILABLE = False

# ------------------------------------------------
# Multiprocessing init
# ------------------------------------------------
try:
    set_start_method("spawn")
except RuntimeError:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

# ------------------------------------------------
# Globals for process + logs
# ------------------------------------------------
log_q = None
worker_proc = None
scan_running = False
found_info = {"path": None}

# ------------------------------------------------
# Worker function (child process)
# ------------------------------------------------
def worker_entry(target_path: str, out_q: Queue):
    try:
        import builtins
        def patched_print(*args, **kwargs):
            msg = " ".join(str(a) for a in args)
            out_q.put(("LOG", msg))
        builtins.print = patched_print

        out_q.put(("LOG", f"[child] Loading scanner…"))

        import main as scanner

        out_q.put(("LOG", f"[child] Reading file: {target_path}"))
        data = scanner.read_bytes(target_path)

        try:
            scanner.analyze_bytes(data, label=os.path.basename(target_path))
            out_q.put(("DONE", "No verified image found."))
        except scanner.ImageFound as e:
            img = e.path
            if img and not os.path.isabs(img):
                img = os.path.abspath(img)
            out_q.put(("FOUND", img))
            out_q.put(("DONE", "Image found."))

    except Exception as e:
        out_q.put(("ERROR", traceback.format_exc()))

    finally:
        try:
            out_q.put(("LOG", "[child] Worker exiting"))
        except:
            pass


# ------------------------------------------------
# MAIN UI
# ------------------------------------------------
def run_ui():
    global log_q, worker_proc, scan_running, found_info

    pygame.init()

    # Start windowed; user can toggle fullscreen with F11
    initial_size = (1100, 760)
    screen = pygame.display.set_mode(initial_size, pygame.RESIZABLE)
    pygame.display.set_caption("Navin's Forensic Tool")

    clock = pygame.time.Clock()

    # Fonts
    f_mono = pygame.font.SysFont("Consolas", 16)
    f_small = pygame.font.SysFont("Arial", 14)
    f_btn = pygame.font.SysFont("Segoe UI", 18, bold=True)

    logs = []
    log_scroll = 0
    selected_file = None
    image_surface = None
    status = "Idle"
    fullscreen = False

    def compute_layout(surf_w, surf_h):
        # Responsive layout: margins adapt
        margin = 20
        control_h = 68
        btn_h = 38

        # controls on top: we'll leave fixed heights but adapt widths
        control_area = Rect(margin, margin, surf_w - 2 * margin, control_h)

        # panels - split remaining space
        panel_y = margin + control_h + 10
        panel_h = surf_h - panel_y - margin

        # Use 60/40 split for logs / preview
        log_w = int((surf_w - 3 * margin) * 0.58)
        preview_w = (surf_w - 3 * margin) - log_w

        log_panel = Rect(margin, panel_y, log_w, panel_h)
        preview_panel = Rect(margin + log_w + margin, panel_y, preview_w, panel_h)

        # Buttons: placed within control_area
        btn_select = Rect(control_area.x + 0, control_area.y + 10, 180, btn_h)
        btn_start = Rect(btn_select.right + 10, control_area.y + 10, 140, btn_h)
        btn_stop = Rect(btn_start.right + 10, control_area.y + 10, 140, btn_h)
        btn_clear = Rect(btn_stop.right + 10, control_area.y + 10, 160, btn_h)

        return {
            "control_area": control_area,
            "btn_select": btn_select,
            "btn_start": btn_start,
            "btn_stop": btn_stop,
            "btn_clear": btn_clear,
            "log_panel": log_panel,
            "preview_panel": preview_panel
        }

    layout = compute_layout(*initial_size)

    def push_log(msg):
        nonlocal logs
        t = time.strftime("%H:%M:%S")
        logs.append(f"{t}  {msg}")
        if len(logs) > 5000:
            logs = logs[-4000:]

    def clear_logs():
        nonlocal logs, log_scroll
        logs = []
        log_scroll = 0

    def start_scan():
        nonlocal selected_file, status, image_surface

        global log_q, worker_proc, scan_running, found_info
        if scan_running:
            push_log("[ui] Scan already running.")
            return
        if not selected_file:
            push_log("[ui] No file selected.")
            return

        clear_logs()
        found_info = {"path": None}
        image_surface = None

        log_q = Queue()
        worker_proc = Process(target=worker_entry, args=(selected_file, log_q), daemon=True)

        worker_proc.start()
        scan_running = True
        status = "Scanning…"

        push_log(f"[ui] Started worker PID {worker_proc.pid}")

    def stop_scan():
        nonlocal status
        global scan_running, worker_proc

        if not scan_running:
            push_log("[ui] No active scan.")
            return

        try:
            worker_proc.terminate()
            worker_proc.join(timeout=3)
            push_log("[ui] Worker terminated.")
        except Exception as e:
            push_log(f"[ui] Termination error: {e}")

        scan_running = False
        status = "Stopped"

    def load_preview(path):
        nonlocal image_surface
        if not path or not os.path.isfile(path):
            return
        if not PIL_AVAILABLE:
            push_log("[ui] Pillow missing; cannot preview.")
            return
        try:
            im = Image.open(path)
            if im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGBA")
            data = im.tobytes()
            image_surface = pygame.image.fromstring(data, im.size, im.mode)
            push_log("[ui] Preview loaded.")
        except Exception as e:
            push_log(f"[ui] Preview load failed: {e}")

    running = True
    while running:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                if scan_running:
                    stop_scan()
                running = False

            elif ev.type == pygame.VIDEORESIZE:
                # Adjust layout for new window size
                w, h = ev.w, ev.h
                if not fullscreen:
                    screen = pygame.display.set_mode((w, h), pygame.RESIZABLE)
                layout = compute_layout(w, h)

            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F11:
                    # toggle fullscreen
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode(initial_size, pygame.RESIZABLE)
                    layout = compute_layout(*screen.get_size())

                elif ev.key == pygame.K_PAGEUP:
                    log_scroll = max(0, log_scroll - 1)
                elif ev.key == pygame.K_PAGEDOWN:
                    log_scroll += 1

            elif ev.type == pygame.MOUSEBUTTONDOWN:
                mx,my = ev.pos

                if layout["btn_select"].collidepoint((mx,my)):
                    import tkinter as tk
                    from tkinter import filedialog
                    root = tk.Tk(); root.withdraw()
                    p = filedialog.askopenfilename()
                    root.destroy()
                    if p:
                        selected_file = p
                        push_log(f"[ui] Selected: {p}")

                elif layout["btn_start"].collidepoint((mx,my)):
                    start_scan()

                elif layout["btn_stop"].collidepoint((mx,my)):
                    stop_scan()

                elif layout["btn_clear"].collidepoint((mx,my)):
                    clear_logs()
                    push_log("[ui] Logs cleared.")

        # Read from child process
        if log_q:
            try:
                while True:
                    typ, msg = log_q.get_nowait()

                    if typ == "LOG":
                        push_log(msg)

                    elif typ == "FOUND":
                        found_info["path"] = msg
                        push_log(f"[FOUND] {msg}")
                        load_preview(msg)

                    elif typ == "DONE":
                        push_log(f"[DONE] {msg}")
                        scan_running = False
                        status = "Idle"

                    elif typ == "ERROR":
                        push_log("[ERROR] " + msg)
                        scan_running = False
                        status = "Error"

            except queue.Empty:
                pass

        # If process died
        if scan_running and worker_proc is not None:
            if not worker_proc.is_alive():
                scan_running = False
                status = "Idle"
                push_log("[ui] Worker exited unexpectedly.")

        # DRAW UI ----------------------------------------------------
        screen.fill((15, 17, 23))

        # Buttons
        def draw_button(r, txt, col=(45, 49, 55)):
            pygame.draw.rect(screen, col, r, border_radius=6)
            t = f_btn.render(txt, True, (230, 230, 230))
            screen.blit(t, (r.x + 10, r.y + 8))

        draw_button(layout["btn_select"], "Select File")
        draw_button(layout["btn_start"], "Start Scan", (50,130,90) if not scan_running else (80,80,80))
        draw_button(layout["btn_stop"], "Stop", (150,40,40) if scan_running else (80,80,80))
        draw_button(layout["btn_clear"], "Clear Logs")

        # Log panel background
        pygame.draw.rect(screen, (25, 28, 34), layout["log_panel"], border_radius=8)
        lp = layout["log_panel"].inflate(-10, -10)

        # Clip drawing to the log inner rect so nothing can draw outside it.
        screen.set_clip(lp)

        # Calculate visible lines
        max_lines = (lp.h // 18)
        start = max(0, len(logs) - max_lines - log_scroll)
        visible = logs[start:start+max_lines]

        y = lp.y
        for line in visible:
            col = (200,200,200)
            if "FOUND" in line:
                col = (90,255,130)
            elif "ERROR" in line:
                col = (255,90,90)
            surf = f_mono.render(line, True, col)
            # horizontal clipping will be handled by the clip region.
            screen.blit(surf, (lp.x, y))
            y += 18

        # Reset clip so other UI can draw normally
        screen.set_clip(None)

        # Optionally draw a subtle inner border for the log inner rect
        pygame.draw.rect(screen, (30, 34, 42), lp, 1, border_radius=4)

        # Preview panel
        pygame.draw.rect(screen, (20, 22, 28), layout["preview_panel"], border_radius=8)
        px = layout["preview_panel"].x + 10
        py = layout["preview_panel"].y + 10

        info = f_small.render(f"Selected: {selected_file or '—'}", True, (210,210,210))
        screen.blit(info, (px, py))
        py += 25

        if found_info["path"]:
            p = f_small.render("Verified image path:", True, (130,200,130))
            screen.blit(p, (px, py)); py+=20

            p2 = f_mono.render(found_info["path"], True, (230,230,230))
            # Make sure the path text doesn't overflow the preview area visually:
            # We'll clip this line too by setting a temporary clip for the remainder of the preview panel.
            preview_inner = layout["preview_panel"].inflate(-10, -10)
            screen.set_clip(preview_inner)
            screen.blit(p2, (px, py)); py+=30
            screen.set_clip(None)

            if image_surface:
                iw, ih = image_surface.get_size()
                maxw = layout["preview_panel"].w - 20
                maxh = layout["preview_panel"].h - (py - layout["preview_panel"].y) - 20

                scale = min(maxw/iw, maxh/ih, 1.0)
                tw, th = int(iw*scale), int(ih*scale)
                surf = pygame.transform.smoothscale(image_surface, (tw, th))
                screen.blit(surf, (px, py))
        else:
            hint = f_small.render("No image found yet. (Press F11 for fullscreen)", True, (150,150,150))
            screen.blit(hint, (px, py))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()

if __name__ == "__main__":
    try:
        from multiprocessing import freeze_support
        freeze_support()
    except Exception:
        pass
    run_ui()
