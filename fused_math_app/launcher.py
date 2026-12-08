# -*- coding: utf-8 -*-
"""
launcher.py — Column math · 零依赖原生桌面端启动器 (v4.3)

功能：
  1. 仅使用 Python 标准库在 127.0.0.1 本地起轻量 HTTP 服务（优先端口 18765，支持单实例复用）。
  2. 提供 /api/ping、/api/backup、/api/theme 及 v4.3 推演/记忆接口（tutor_service）：
       - 自动将前端进度、个人笔记与笔记附图/演草图原子写入 fused_math_app/user_data/progress_backup.json
       - 自动在 fused_math_app/user_data/history/ 滚动保留最近 5 份历史快照，彻底杜绝清缓存丢进度。
       - 实时同步 Windows 原生顶栏色彩与图标（与暖白/深色纸张界面完全融为一体）。
       - 提供 /api/ai/* 与 /api/memory* 演草推敲流式代理与 Trace Forest 错因档案持久化。
  3. 自动调用本机 Edge / Chrome / Chromium 的 --app 模式启动无地址栏原生桌面窗口，使用独立 profile 目录。
  4. 当桌面窗口关闭后自动退出本地服务，不在后台残留僵尸进程。
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import shutil
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from pathlib import Path

import tutor_service

APP_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = APP_DIR.parent
USER_DATA_DIR = APP_DIR / "user_data"
BACKUP_FILE = USER_DATA_DIR / "progress_backup.json"
HISTORY_DIR = USER_DATA_DIR / "history"
BROWSER_PROFILE_DIR = USER_DATA_DIR / "browser_profile"
ACTIVE_PORT_FILE = USER_DATA_DIR / ".active_port"
APP_ICON_ICO = APP_DIR / "assets" / "column_math_234.ico"

DEFAULT_PORT = 18765
MAX_HISTORY_SNAPSHOTS = 5
SNAPSHOT_MIN_INTERVAL_SEC = 300  # 5 分钟内不重复刷掉 5 份历史槽位

_backup_lock = threading.Lock()
_last_snapshot_ts = 0.0
_active_theme = "light"
_launched_browser_pid = 0


_cached_win32_icons: tuple[int, int] | None = None


def _apply_win32_window_appearance(theme: str = "light", target_pid: int = 0) -> int:
    """在 Windows 上同步原生长窗口标题栏颜色（DWM）及应用图标（column_math_234.ico）。"""
    global _cached_win32_icons
    if sys.platform != "win32":
        return 0
    try:
        import ctypes
        import ctypes.wintypes

        user32 = ctypes.windll.user32
        dwmapi = ctypes.windll.dwmapi

        is_dark = str(theme).lower() == "dark"
        # Win32 COLORREF 格式为 0x00BBGGRR：暖白 #faf9f6 -> 0x00F6F9FA；深色 #141413 -> 0x00131414
        caption_color = ctypes.c_int(0x00131414 if is_dark else 0x00F6F9FA)
        text_color = ctypes.c_int(0x00E3E7E8 if is_dark else 0x00191A1A)
        dark_flag = ctypes.c_int(1 if is_dark else 0)

        hicon_sm = 0
        hicon_lg = 0
        if APP_ICON_ICO.is_file():
            if _cached_win32_icons is None:
                ico_str = str(APP_ICON_ICO)
                _cached_win32_icons = (
                    user32.LoadImageW(0, ico_str, 1, 16, 16, 0x0010),
                    user32.LoadImageW(0, ico_str, 1, 48, 48, 0x0010),
                )
            hicon_sm, hicon_lg = _cached_win32_icons

        matched_hwnds: list[int] = []
        enum_proc_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)

        def _enum_cb(hwnd: int, _lparam: int) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            buf = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, buf, 256)
            title = buf.value or ""
            pid_val = ctypes.wintypes.DWORD(0)
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid_val))
            if "Column math" in title or (target_pid and pid_val.value == target_pid):
                matched_hwnds.append(hwnd)
            return True

        user32.EnumWindows(enum_proc_type(_enum_cb), 0)

        for hwnd in matched_hwnds:
            try:
                dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark_flag), ctypes.sizeof(dark_flag))
                dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(caption_color), ctypes.sizeof(caption_color))
                dwmapi.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(text_color), ctypes.sizeof(text_color))
            except Exception:
                pass
            if hicon_sm:
                user32.SendMessageW(hwnd, 0x0080, 0, hicon_sm)
            if hicon_lg:
                user32.SendMessageW(hwnd, 0x0080, 1, hicon_lg)
        return len(matched_hwnds)
    except Exception:
        return 0


def _watch_and_style_window(pid: int) -> None:
    """窗口创建后轮询最多 8 秒并应用暖白顶栏配色与壁纸图标。"""
    for _ in range(32):
        cnt = _apply_win32_window_appearance(_active_theme, pid)
        if cnt > 0:
            time.sleep(0.35)
            _apply_win32_window_appearance(_active_theme, pid)
            break
        time.sleep(0.25)


def _ensure_dirs() -> None:
    USER_DATA_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    BROWSER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)


def _find_chromium_browser() -> str | None:
    if sys.platform == "win32":
        candidates = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        ]
    elif sys.platform == "darwin":
        candidates = [
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
    else:
        candidates = []
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    for name in ("msedge", "microsoft-edge", "chrome", "google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def _probe_instance_port(port: int, timeout: float = 0.15) -> int | None:
    try:
        url = f"http://127.0.0.1:{port}/api/ping"
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                if (
                    data.get("ok")
                    and data.get("mode") == "desktop"
                    and str(data.get("workspace", "")).lower() == str(WORKSPACE_ROOT).lower()
                ):
                    return port
    except Exception:
        return None
    return None


def _find_existing_instance_port(preferred_port: int) -> int | None:
    candidates: list[int] = []
    if ACTIVE_PORT_FILE.is_file():
        try:
            saved = int(ACTIVE_PORT_FILE.read_text(encoding="utf-8").strip())
            if 1024 <= saved <= 65535:
                candidates.append(saved)
        except Exception:
            pass
    if preferred_port not in candidates:
        candidates.append(preferred_port)

    if len(candidates) == 1:
        found = _probe_instance_port(candidates[0])
    else:
        results: list[int] = []
        threads: list[threading.Thread] = []

        def _worker(p: int) -> None:
            hit = _probe_instance_port(p)
            if hit is not None:
                results.append(hit)

        for p in candidates:
            t = threading.Thread(target=_worker, args=(p,), daemon=True)
            t.start()
            threads.append(t)
        for t in threads:
            t.join(timeout=0.22)
        found = results[0] if results else None

    if found is None and ACTIVE_PORT_FILE.is_file():
        try:
            ACTIVE_PORT_FILE.unlink()
        except OSError:
            pass
    return found


def _pick_free_port(preferred: int) -> int:
    for port in [preferred] + list(range(preferred + 1, preferred + 20)):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _save_backup_payload(raw_bytes: bytes) -> dict:
    global _last_snapshot_ts
    parsed = json.loads(raw_bytes.decode("utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError("Backup payload must be a JSON object")

    _ensure_dirs()
    # 含大量笔记附图时改用紧凑 JSON，显著降低长期使用时的磁盘占用与序列化耗时
    if len(raw_bytes) > 512 * 1024:
        formatted = json.dumps(parsed, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    else:
        formatted = json.dumps(parsed, ensure_ascii=False, indent=2).encode("utf-8")

    with _backup_lock:
        _last_snapshot_ts = tutor_service.write_atomic_with_history(
            BACKUP_FILE,
            formatted,
            HISTORY_DIR,
            "progress",
            _last_snapshot_ts,
            MAX_HISTORY_SNAPSHOTS,
            SNAPSHOT_MIN_INTERVAL_SEC,
        )

    return {"ok": True, "bytes": len(formatted), "path": str(BACKUP_FILE)}


def _clean_browser_profile_bloat() -> tuple[int, float]:
    """安全清理 Edge 独立 profile 中的非用户后台组件、遥测与 GPU 着色器缓存，绝不触碰 IndexedDB/localStorage。"""
    if not BROWSER_PROFILE_DIR.is_dir():
        return 0, 0.0
    bloat_dirs = [
        "component_crx_cache",
        "ProvenanceData",
        "Edge Entity Extraction",
        "Edge Wallet",
        "Edge Shopping",
        "Subresource Filter",
        "EdgeLanguageDetectionModel",
        "Speech Recognition",
        "Safe Browsing",
        "ZxcvbnData",
        "hyphen-data",
        "BrowserMetrics",
        "DeferredBrowserMetrics",
        "Crashpad",
        "Edge Sidebar",
        "GPUCache",
        "GrShaderCache",
        "GraphiteDawnCache",
        "ShaderCache",
        "GPUPersistentCache",
        "Default/GPUCache",
        "Default/DawnGraphiteCache",
        "Default/DawnWebGPUCache",
    ]
    removed_dirs = 0
    freed_bytes = 0
    for rel in bloat_dirs:
        target = BROWSER_PROFILE_DIR / rel
        if target.is_dir():
            try:
                size = sum(f.stat().st_size for f in target.rglob("*") if f.is_file())
                shutil.rmtree(target, ignore_errors=True)
                removed_dirs += 1
                freed_bytes += size
            except OSError:
                pass
    return removed_dirs, round(freed_bytes / (1024 * 1024), 2)


class WorkbenchHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".webmanifest": "application/manifest+json; charset=utf-8",
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".woff2": "font/woff2",
        ".woff": "font/woff",
        ".ttf": "font/ttf",
        ".pdf": "application/pdf",
        ".ico": "image/x-icon",
    }

    _STATIC_CACHE_EXTS = (".woff2", ".woff", ".ttf", ".webp", ".png", ".jpg", ".jpeg", ".mp3", ".wav", ".ico")

    def log_message(self, format: str, *args) -> None:
        # 桌面无控制台静默运行，仅在显式开启 --verbose 时打印日志
        if getattr(self.server, "verbose", False):
            super().log_message(format, *args)

    def end_headers(self) -> None:
        path_only = getattr(self, "path", "").split("?", 1)[0].lower()
        if not path_only.startswith("/api/") and path_only not in ("/", "/index.html", "/favicon.ico"):
            if path_only.endswith(self._STATIC_CACHE_EXTS):
                self.send_header("Cache-Control", "public, max-age=86400")
            else:
                self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _send_json(self, status: int, obj: dict) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _verify_api_request(self, is_post: bool = False) -> bool:
        port = self.server.server_port
        allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}", "127.0.0.1", "localhost"}
        host = (self.headers.get("Host") or "").strip().lower()
        if host and host not in allowed_hosts:
            self._send_json(403, {"ok": False, "error": "Forbidden host"})
            return False
        if is_post:
            origin = (self.headers.get("Origin") or "").strip().lower()
            if origin and origin not in {f"http://127.0.0.1:{port}", f"http://localhost:{port}"}:
                self._send_json(403, {"ok": False, "error": "Forbidden origin"})
                return False
            ctype = (self.headers.get("Content-Type") or "").strip().lower()
            if not ctype.startswith("application/json"):
                self._send_json(415, {"ok": False, "error": "Content-Type must be application/json"})
                return False
        return True

    def _is_allowed_static_path(self, path_only: str) -> bool:
        try:
            fs_path = Path(self.translate_path(path_only)).resolve()
            ws_root = WORKSPACE_ROOT.resolve()
            rel = fs_path.relative_to(ws_root)
        except Exception:
            return False
        parts = rel.parts
        if not parts:
            return False
        if any(p.startswith(".") for p in parts):
            return False
        if fs_path.suffix.lower() in {".py", ".pyc", ".pyo", ".env"}:
            return False
        try:
            fs_path.relative_to(USER_DATA_DIR.resolve())
            return False
        except ValueError:
            pass
        return parts[0] in {"fused_math_app", "原书PDF资料"}

    def list_directory(self, path):  # noqa: A003
        self.send_error(403, "Directory listing forbidden")
        return None

    def do_GET(self) -> None:
        path_only = self.path.split("?", 1)[0]

        if path_only == "/" or path_only == "/index.html":
            self.send_response(302)
            self.send_header("Location", "/fused_math_app/index.html")
            self.end_headers()
            return

        if path_only == "/favicon.ico" and APP_ICON_ICO.is_file():
            raw_ico = APP_ICON_ICO.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/x-icon")
            self.send_header("Content-Length", str(len(raw_ico)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw_ico)
            return

        if path_only.startswith("/api/"):
            if not self._verify_api_request(is_post=False):
                return

        if path_only == "/api/ping":
            self._send_json(200, {
                "ok": True,
                "mode": "desktop",
                "workspace": str(WORKSPACE_ROOT),
                "port": self.server.server_port,
            })
            return

        if path_only == "/api/backup":
            with _backup_lock:
                if BACKUP_FILE.is_file():
                    try:
                        raw_bytes = BACKUP_FILE.read_bytes()
                        self.send_response(200)
                        self.send_header("Content-Type", "application/json; charset=utf-8")
                        self.send_header("Content-Length", str(len(raw_bytes)))
                        self.send_header("Cache-Control", "no-store")
                        self.end_headers()
                        self.wfile.write(raw_bytes)
                        return
                    except Exception as exc:
                        self._send_json(500, {"ok": False, "error": str(exc)})
                        return
            self._send_json(200, {"ok": True, "userProgress": None})
            return

        if tutor_service.handle_get(self, path_only):
            return

        if not self._is_allowed_static_path(path_only):
            self.send_error(403, "Forbidden")
            return

        super().do_GET()

    def do_POST(self) -> None:
        global _active_theme
        path_only = self.path.split("?", 1)[0]
        if path_only.startswith("/api/"):
            if not self._verify_api_request(is_post=True):
                return
        if path_only == "/api/theme":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if 0 < length <= 4096:
                    body = json.loads(self.rfile.read(length).decode("utf-8"))
                    t = str(body.get("theme", "light")).lower()
                    _active_theme = "dark" if t == "dark" else "light"
                    _apply_win32_window_appearance(_active_theme, _launched_browser_pid)
                self._send_json(200, {"ok": True, "theme": _active_theme})
            except Exception as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
            return

        if path_only == "/api/backup":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 64 * 1024 * 1024:
                    self._send_json(400, {"ok": False, "error": "Invalid payload size"})
                    return
                raw = self.rfile.read(length)
                res = _save_backup_payload(raw)
                self._send_json(200, res)
            except Exception as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
            return

        if tutor_service.handle_post(self, path_only):
            return

        self._send_json(404, {"ok": False, "error": "Not found"})


class ReusableThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def _launch_app_window(url: str) -> subprocess.Popen | None:
    browser = _find_chromium_browser()
    if browser:
        args = [
            browser,
            f"--app={url}",
            f"--user-data-dir={BROWSER_PROFILE_DIR}",
            "--window-size=1420,920",
            "--no-first-run",
            "--no-default-browser-check",
            "--autoplay-policy=no-user-gesture-required",
            # 阻止 Edge/Chrome 在独立 profile 中后台下载组件/购物/钱包/遥测造成数百 MB 膨胀及后台残留
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-extensions",
            "--disable-default-apps",
            "--disable-background-mode",
            "--no-service-autorun",
            "--disable-breakpad",
            "--disable-features=msEdgeShoppingAssist,msWallet,msEdgeSidebarV2,msHubApps,msUndersideButton,msEdgeEntityExtraction",
        ]
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        return subprocess.Popen(args, creationflags=creationflags)

    # 极少见兜底：无 Edge/Chrome 时用系统默认浏览器打开
    if hasattr(os, "startfile"):
        os.startfile(url)
    else:
        webbrowser.open(url)
    return None


def main() -> int:
    global _launched_browser_pid
    parser = argparse.ArgumentParser(description="Column math 桌面启动器")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="首选本地监听端口")
    parser.add_argument("--no-browser", action="store_true", help="仅启动本地服务，不拉起浏览器窗口（测试用）")
    parser.add_argument("--verbose", action="store_true", help="打印 HTTP 访问日志")
    parser.add_argument("--clean-profile-cache", action="store_true", help="清理独立浏览器 profile 冗余组件缓存并退出")
    args = parser.parse_args()

    _ensure_dirs()
    if args.clean_profile_cache:
        cnt, freed_mb = _clean_browser_profile_bloat()
        print(f"CLEANED_PROFILE_CACHE dirs={cnt} freed_mb={freed_mb}", flush=True)
        return 0

    # 若同一工作区实例已运行，直接拉起窗口复用已有服务，避免重复驻留
    if not args.no_browser:
        existing_port = _find_existing_instance_port(args.port)
        if existing_port is not None:
            url = f"http://127.0.0.1:{existing_port}/fused_math_app/index.html"
            _launch_app_window(url)
            return 0

    # 仅在没有已有实例运行时，静默清理非用户遥测/组件更新缓存，防止长期膨胀
    if not args.no_browser:
        _clean_browser_profile_bloat()

    port = _pick_free_port(args.port)
    try:
        ACTIVE_PORT_FILE.write_text(str(port), encoding="utf-8")
    except OSError:
        pass
    handler_cls = functools.partial(WorkbenchHandler, directory=str(WORKSPACE_ROOT))
    server = ReusableThreadingHTTPServer(("127.0.0.1", port), handler_cls)
    server.verbose = bool(args.verbose)

    app_url = f"http://127.0.0.1:{port}/fused_math_app/index.html"

    def _cleanup_active_port() -> None:
        try:
            if ACTIVE_PORT_FILE.is_file() and ACTIVE_PORT_FILE.read_text(encoding="utf-8").strip() == str(port):
                ACTIVE_PORT_FILE.unlink()
        except OSError:
            pass

    if args.no_browser:
        print(f"WORKBENCH_READY http://127.0.0.1:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
            _cleanup_active_port()
        return 0

    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()

    try:
        proc = _launch_app_window(app_url)
        if proc is not None:
            _launched_browser_pid = proc.pid
            threading.Thread(target=_watch_and_style_window, args=(proc.pid,), daemon=True).start()
            proc.wait()
            # 略等 1.5 秒以便页面关闭前可能发出的最后一次备份请求落盘
            time.sleep(1.5)
        else:
            # 兜底默认浏览器模式下保持运行直至被关闭
            while True:
                time.sleep(60)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        _cleanup_active_port()

    return 0


if __name__ == "__main__":
    sys.exit(main())
