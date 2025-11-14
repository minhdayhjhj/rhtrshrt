# khangdevx_gui.py
import sys
import requests
from time import sleep
from datetime import datetime
from PyQt5 import QtCore, QtGui, QtWidgets

# ========== UI THEME ==========
DARK_BG = "#0B0F14"
DARK_PANEL = "#12171F"
ACCENT = "#00FFC6"
ACCENT_2 = "#7C4DFF"
TEXT = "#E6F1FF"
DANGER = "#FF3B3B"
WARN = "#FFC107"
OK = "#24E39D"

KHANG_BANNER = r"""
██╗  ██╗██╗  ██╗ █████╗ ███╗   ██╗ ████╗ ██╗   ██╗██████╗ ███████╗██╗  ██╗
██║ ██╔╝██║ ██╔╝██╔══██╗████╗  ██║██╔══╝ ██║   ██║██╔══██╗██╔════╝██║ ██╔╝
█████╔╝ █████╔╝ ███████║██╔██╗ ██║█████╗ █║ █╗ █║██████╔╝█████╗  █████╔╝ 
██╔═██╗ ██╔═██╗ ██╔══██║██║╚██╗██║██╔══╝ ██║███╗██║██╔══██╗██╔══╝  ██╔═██╗ 
██║  ██╗██║  ██╗██║  ██║██║ ╚████║██████╗╚███╔███╔╝██║  ██║███████╗██║  ██╗
╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═════╝ ╚══╝╚══╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
                           KHANGDEVX ULTRA GUI
"""

# ========== API LAYERS ==========
class APIClient:
    BASE = "https://traodoisub.com/api/"

    def __init__(self, token_tds: str):
        self.token = token_tds.strip()

    def get_profile(self):
        return requests.get(f"{self.BASE}?fields=profile&access_token={self.token}", timeout=20).json()

    def get_instagram_config(self, ig_id: str):
        return requests.get(f"{self.BASE}?fields=instagram_run&id={ig_id}&access_token={self.token}", timeout=20).json()

    def get_jobs_like(self):
        return requests.get(f"{self.BASE}?fields=instagram_like&access_token={self.token}", timeout=20).json()

    def get_jobs_follow(self):
        return requests.get(f"{self.BASE}?fields=instagram_follow&access_token={self.token}", timeout=20).json()

    def get_jobs_likecmt(self):
        return requests.get(f"{self.BASE}?fields=instagram_likecmt&access_token={self.token}", timeout=20).json()

    def approve_like(self, job_id: str):
        return requests.get(f"{self.BASE}coin/?type=INS_LIKE_CACHE&id={job_id}&access_token={self.token}", timeout=20).json()

    def approve_follow(self, job_id: str):
        return requests.get(f"{self.BASE}coin/?type=INS_FOLLOW_CACHE&id={job_id}&access_token={self.token}", timeout=20).json()

    def approve_likecmt(self, job_id: str):
        return requests.get(f"{self.BASE}coin/?type=INS_LIKECMT_CACHE&id={job_id}&access_token={self.token}", timeout=20).json()


class InstagramClient:
    def __init__(self, cookie: str):
        self.cookie = cookie.strip()
        self.csrf = None
        self.app_id = None
        self.ajax_rev = None
        self.viewer_id = None
        self.session_headers = None

    def bootstrap(self):
        headers_get = {
            'authority': 'www.instagram.com',
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
            'accept-language': 'vi-VN,vi;q=0.9,en-US;q=0.6,en;q=0.5',
            'cache-control': 'max-age=0',
            'referer': 'https://www.instagram.com/accounts/onetap/?next=%2F',
            'sec-ch-ua': '".Not/A)Brand";v="99", "Google Chrome";v="118", "Chromium";v="118"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'upgrade-insecure-requests': '1',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0 Safari/537.36',
            'cookie': self.cookie,
        }
        html = requests.get('https://www.instagram.com/', headers=headers_get, timeout=20).text
        try:
            self.csrf = html.split('csrf_token":"')[1].split('",')[0]
            self.app_id = html.split('"X-IG-App-ID":"')[1].split('",')[0]
            self.ajax_rev = html.split('"rev":')[1].split('},"')[0]
        except Exception:
            raise ValueError("Không thể tách token IG, kiểm tra cookie.")

        # get viewer id
        html2 = requests.get('https://www.instagram.com/', headers=headers_get, timeout=20).text
        try:
            self.viewer_id = html2.split('viewerId":"')[1].split('"}')[0]
        except Exception:
            self.viewer_id = None

        # base headers reused for jobs
        self.session_headers = {
            'authority': 'www.instagram.com',
            'accept': '*/*',
            'accept-language': 'vi-VN,vi;q=0.9,en-US;q=0.6,en;q=0.5',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.instagram.com',
            'sec-ch-ua': '".Not/A)Brand";v="99", "Google Chrome";v="118", "Chromium";v="118"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0 Safari/537.36',
            'x-asbd-id': '198387',
            'x-csrftoken': self.csrf,
            'x-ig-app-id': self.app_id,
            'x-instagram-ajax': self.ajax_rev,
            'x-requested-with': 'XMLHttpRequest',
            'cookie': self.cookie,
        }

    def like(self, media_id):
        url = f'https://www.instagram.com/web/likes/{media_id}/like/'
        return requests.post(url, headers=self.session_headers, timeout=20).text

    def follow(self, user_id):
        url = f'https://www.instagram.com/web/friendships/{user_id}/follow/'
        return requests.post(url, headers=self.session_headers, timeout=20).text

    def like_comment(self, comment_id):
        url = f'https://www.instagram.com/web/comments/like/{comment_id}'
        return requests.post(url, headers=self.session_headers, timeout=20).text


# ========== WORKER THREAD ==========
class Worker(QtCore.QThread):
    log_signal = QtCore.pyqtSignal(str, str)   # (level, message)
    info_signal = QtCore.pyqtSignal(dict)      # profile/config updates
    done_signal = QtCore.pyqtSignal()          # when stopped

    def __init__(self, token_tds: str, cookie_ig: str, mode: str, delay: int, parent=None):
        super().__init__(parent)
        self.api = APIClient(token_tds)
        self.ig = InstagramClient(cookie_ig)
        self.mode = mode  # 'like', 'follow', 'likecmt'
        self.delay = max(1, delay)
        self.running = True

    def stop(self):
        self.running = False

    def emit_log(self, level, msg):
        self.log_signal.emit(level, msg)

    def run(self):
        try:
            # Login TDS
            profile = self.api.get_profile()
            if 'success' not in profile:
                self.emit_log("error", "Đăng nhập TĐS thất bại.")
                self.done_signal.emit()
                return
            user = profile['data'].get('user', '')
            xu = profile['data'].get('xu', 0)
            xudie = profile['data'].get('xudie', 0)
            self.info_signal.emit({'user': user, 'xu': xu, 'xudie': xudie})

            # Bootstrap IG
            self.emit_log("info", "Đang khởi tạo Instagram...")
            self.ig.bootstrap()
            if not self.ig.viewer_id:
                self.emit_log("warn", "Không đọc được viewerId từ IG (vẫn tiếp tục).")

            # Instagram run config on TDS
            cfg = self.api.get_instagram_config(self.ig.viewer_id or "")
            if 'success' not in cfg:
                self.emit_log("error", "Cấu hình IG trên TĐS thất bại. Thêm tài khoản IG vào TĐS.")
                self.done_signal.emit()
                return
            unique_id = cfg['data'].get('uniqueID', '')
            self.info_signal.emit({'uniqueID': unique_id, 'ig_id': self.ig.viewer_id})

            self.emit_log("ok", f"Khởi động thành công: {user} | Xu: {xu} | IG: {unique_id}")

            # Main loop
            count = 0
            while self.running:
                now = datetime.now().strftime("%H:%M:%S")

                try:
                    if self.mode == 'like':
                        jobs = self.api.get_jobs_like()
                        dataset = jobs.get('data', [])
                        if not dataset:
                            self._searching_effect()
                            continue
                        job_id = dataset[0]['id']
                        link = dataset[0]['link']
                        media_id = job_id.split('_')[0]

                        self.emit_log("info", f"[{now}] LIKE -> {media_id} | {link}")
                        res = self.ig.like(media_id)
                        sleep(1)
                        approve = self.api.approve_like(job_id)
                        pending = approve.get('data', {}).get('pending', 0)
                        msg = approve.get('data', {}).get('msg', '')

                        count += 1
                        if 'ok' in res:
                            self.emit_log("ok", f"[{count}] {now} | TYM | {media_id} | +{msg} | Tổng duyệt: {pending} Xu")
                        else:
                            self.emit_log("error", f"[{count}] {now} | TYM THẤT BẠI | {media_id}")

                    elif self.mode == 'follow':
                        jobs = self.api.get_jobs_follow()
                        dataset = jobs.get('data', [])
                        if not dataset:
                            self._searching_effect()
                            continue
                        job_id = dataset[0]['id']
                        link = dataset[0]['link']
                        user_id = job_id.split('_')[0]

                        self.emit_log("info", f"[{now}] FOLLOW -> {user_id} | {link}")
                        res = self.ig.follow(user_id)
                        sleep(1)
                        approve = self.api.approve_follow(job_id)
                        pending = approve.get('data', {}).get('pending', 0)
                        msg = approve.get('data', {}).get('msg', '')

                        count += 1
                        if 'ok' in res:
                            self.emit_log("ok", f"[{count}] {now} | FOLLOW | {user_id} | +{msg} | Tổng duyệt: {pending} Xu")
                        else:
                            self.emit_log("error", f"[{count}] {now} | FOLLOW THẤT BẠI | {user_id}")

                    elif self.mode == 'likecmt':
                        jobs = self.api.get_jobs_likecmt()
                        dataset = jobs.get('data', [])
                        if not dataset:
                            self._searching_effect()
                            continue
                        job_id = dataset[0]['id']
                        link_web = dataset[0].get('link_web', '')
                        comment_id = job_id.split('_')[0]

                        self.emit_log("info", f"[{now}] LIKE CMT -> {comment_id} | {link_web}")
                        res = self.ig.like_comment(comment_id)
                        sleep(1)
                        approve = self.api.approve_likecmt(job_id)
                        pending = approve.get('data', {}).get('pending', 0)
                        msg = approve.get('data', {}).get('msg', '')

                        count += 1
                        if 'ok' in res:
                            self.emit_log("ok", f"[{count}] {now} | TYM CMT | {comment_id} | +{msg} | Tổng duyệt: {pending} Xu")
                        else:
                            self.emit_log("error", f"[{count}] {now} | TYM CMT THẤT BẠI | {comment_id}")

                    else:
                        self.emit_log("error", "Chế độ không hợp lệ.")
                        break

                    self._delay_effect(self.delay)

                except requests.RequestException as e:
                    self.emit_log("error", f"Lỗi mạng: {e}")
                    self._delay_effect(3)

        finally:
            self.done_signal.emit()

    def _searching_effect(self):
        for i in range(8):
            if not self.running:
                break
            dots = "." * ((i % 4) + 1)
            self.emit_log("warn", f"Đang tìm nhiệm vụ{dots}")
            sleep(0.4)

    def _delay_effect(self, seconds: int):
        for i in range(seconds, 0, -1):
            if not self.running:
                break
            self.emit_log("info", f"Chờ {i}s • KhangDevx Ultra")
            sleep(1)


# =========== MAIN WINDOW ===========
class KhangDevxWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KhangDevx Ultra GUI")
        self.setMinimumSize(980, 640)
        self.setStyleSheet(f"""
            QMainWindow {{ background: {DARK_BG}; }}
            QWidget {{ color: {TEXT}; font-family: 'Segoe UI', Arial; }}
            QLineEdit, QSpinBox {{
                background: {DARK_PANEL}; border: 1px solid #1E2633; padding: 8px; border-radius: 6px;
                color: {TEXT};
            }}
            QPushButton {{
                background: {ACCENT}; color: #001015; padding: 10px 16px; border-radius: 6px;
                font-weight: 600;
            }}
            QPushButton#stop {{
                background: {DANGER};
                color: #000;
            }}
            QGroupBox {{
                border: 1px solid #1E2633; border-radius: 8px; margin-top: 16px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin; left: 10px; padding: 0 6px; color: {ACCENT_2};
            }}
            QTextEdit {{
                background: {DARK_PANEL}; border: 1px solid #1E2633; border-radius: 6px;
            }}
            QRadioButton::indicator::checked {{ background: {ACCENT}; }}
        """)
        self.worker = None
        self._build_ui()

    def _build_ui(self):
        central = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(central)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        banner = QtWidgets.QTextEdit()
        banner.setReadOnly(True)
        banner.setMaximumHeight(160)
        banner.setTextColor(QtGui.QColor(ACCENT))
        banner.setFont(QtGui.QFont("Consolas", 9))
        banner.setText(KHANG_BANNER)
        banner.setStyleSheet(f"background:{DARK_PANEL}; border:1px solid #1E2633; border-radius:8px;")
        layout.addWidget(banner)

        form_group = QtWidgets.QGroupBox("Cấu hình")
        form_layout = QtWidgets.QGridLayout(form_group)

        self.token_input = QtWidgets.QLineEdit()
        self.token_input.setPlaceholderText("Nhập Token TĐS")
        self.cookie_input = QtWidgets.QLineEdit()
        self.cookie_input.setPlaceholderText("Nhập Cookie Instagram")
        self.delay_spin = QtWidgets.QSpinBox()
        self.delay_spin.setRange(1, 600)
        self.delay_spin.setValue(5)

        mode_layout = QtWidgets.QHBoxLayout()
        self.rb_like = QtWidgets.QRadioButton("Like bài viết")
        self.rb_follow = QtWidgets.QRadioButton("Follow tài khoản")
        self.rb_likecmt = QtWidgets.QRadioButton("Like comment")
        self.rb_like.setChecked(True)
        mode_layout.addWidget(self.rb_like)
        mode_layout.addWidget(self.rb_follow)
        mode_layout.addWidget(self.rb_likecmt)

        self.start_btn = QtWidgets.QPushButton("Bắt đầu")
        self.stop_btn = QtWidgets.QPushButton("Dừng lại")
        self.stop_btn.setObjectName("stop")

        self.start_btn.clicked.connect(self.start_worker)
        self.stop_btn.clicked.connect(self.stop_worker)

        form_layout.addWidget(QtWidgets.QLabel("Token TĐS:"), 0, 0)
        form_layout.addWidget(self.token_input, 0, 1, 1, 3)
        form_layout.addWidget(QtWidgets.QLabel("Cookie IG:"), 1, 0)
        form_layout.addWidget(self.cookie_input, 1, 1, 1, 3)
        form_layout.addWidget(QtWidgets.QLabel("Delay (giây):"), 2, 0)
        form_layout.addWidget(self.delay_spin, 2, 1)
        form_layout.addLayout(mode_layout, 3, 0, 1, 4)
        form_layout.addWidget(self.start_btn, 4, 2)
        form_layout.addWidget(self.stop_btn, 4, 3)

        layout.addWidget(form_group)

        info_group = QtWidgets.QGroupBox("Thông tin tài khoản")
        info_layout = QtWidgets.QGridLayout(info_group)
        self.lbl_user = QtWidgets.QLabel("User: —")
        self.lbl_xu = QtWidgets.QLabel("Xu: —")
        self.lbl_xudie = QtWidgets.QLabel("Xu bị trừ: —")
        self.lbl_unique = QtWidgets.QLabel("IG cấu hình: —")
        self.lbl_igid = QtWidgets.QLabel("IG ID: —")
        info_layout.addWidget(self.lbl_user, 0, 0)
        info_layout.addWidget(self.lbl_xu, 0, 1)
        info_layout.addWidget(self.lbl_xudie, 0, 2)
        info_layout.addWidget(self.lbl_unique, 1, 0)
        info_layout.addWidget(self.lbl_igid, 1, 1)
        layout.addWidget(info_group)

        log_group = QtWidgets.QGroupBox("Nhật ký hoạt động")
        log_layout = QtWidgets.QVBoxLayout(log_group)
        self.log = QtWidgets.QTextEdit()
        self.log.setReadOnly(True)
        log_layout.addWidget(self.log)
        layout.addWidget(log_group)

        self.setCentralWidget(central)
        self.statusBar().showMessage("KhangDevx Ultra sẵn sàng.")

    def append_log(self, level: str, message: str):
        color = {
            "info": TEXT,
            "warn": WARN,
            "error": DANGER,
            "ok": OK
        }.get(level, TEXT)
        self.log.setTextColor(QtGui.QColor(color))
        self.log.append(message)
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())

    def update_info(self, data: dict):
        if 'user' in data:
            self.lbl_user.setText(f"User: {data['user']}")
        if 'xu' in data:
            self.lbl_xu.setText(f"Xu: {data['xu']}")
        if 'xudie' in data:
            self.lbl_xudie.setText(f"Xu bị trừ: {data['xudie']}")
        if 'uniqueID' in data:
            self.lbl_unique.setText(f"IG cấu hình: {data['uniqueID']}")
        if 'ig_id' in data:
            self.lbl_igid.setText(f"IG ID: {data['ig_id']}")

    def start_worker(self):
        token = self.token_input.text().strip()
        cookie = self.cookie_input.text().strip()
        delay = self.delay_spin.value()
        if not token or not cookie:
            self.append_log("error", "Vui lòng nhập đầy đủ Token TĐS và Cookie IG.")
            return

        if self.rb_like.isChecked():
            mode = 'like'
        elif self.rb_follow.isChecked():
            mode = 'follow'
        else:
            mode = 'likecmt'

        if self.worker and self.worker.isRunning():
            self.append_log("warn", "Đang chạy. Dừng lại trước khi bắt đầu phiên mới.")
            return

        self.worker = Worker(token, cookie, mode, delay)
        self.worker.log_signal.connect(self.append_log)
        self.worker.info_signal.connect(self.update_info)
        self.worker.done_signal.connect(self.on_done)
        self.append_log("info", "Khởi động Worker...")
        self.worker.start()
        self.statusBar().showMessage("Đang chạy...")

    def stop_worker(self):
        if self.worker and self.worker.isRunning():
            self.append_log("warn", "Đang dừng...")
            self.worker.stop()
        else:
            self.append_log("warn", "Không có tiến trình đang chạy.")

    def on_done(self):
        self.append_log("info", "Worker đã kết thúc.")
        self.statusBar().showMessage("Đã dừng.")

def main():
    app = QtWidgets.QApplication(sys.argv)
    win = KhangDevxWindow()
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
