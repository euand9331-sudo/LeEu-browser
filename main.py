"""
LeEu Browser - Ultimate Open Source Edition
License: MIT (Publicly allowed for use, modification, and distribution)
Features: Privacy Shield, Incognito, Snapshots, Panel, Unified Header
"""

import sys
import os
import json
import datetime

from PyQt6.QtCore import QUrl, Qt, QSize, QPropertyAnimation, QEasingCurve, QPoint, QTimer, QRect
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import (QWebEngineProfile, QWebEngineDownloadRequest,
                                   QWebEngineUrlRequestInterceptor, QWebEngineSettings)
from PyQt6.QtGui import QAction, QIcon, QFont, QCursor, QPixmap, QColor
from PyQt6.QtWidgets import (QApplication, QMainWindow, QToolBar, QLineEdit,
                             QTabBar, QStackedWidget, QWidget, QVBoxLayout,
                             QHBoxLayout, QToolButton, QDialog, QLabel,
                             QPushButton, QScrollArea, QProgressBar, QFileDialog,
                             QGridLayout, QInputDialog, QMenu, QComboBox,
                             QGraphicsOpacityEffect, QTextEdit, QListWidget, QFrame,
                             QColorDialog, QCheckBox, QTabWidget)

# --- STORAGE ---
SESSION_FILE = "leeu_session.json"
SHORTCUTS_FILE = "leeu_shortcuts.json"
HISTORY_FILE = "leeu_history.json"
BOOKMARKS_FILE = "leeu_bookmarks.json"


class PrivacyShield(QWebEngineUrlRequestInterceptor):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.blocked_domains = ["doubleclick.net", "googlesyndication.com", "googleadservices.com", "adnxs.com"]

    def interceptRequest(self, info):
        url = info.requestUrl().toString()
        for domain in self.blocked_domains:
            if domain in url:
                info.block(True)
                self.parent.blocked_count += 1
                return


class NewTabPage(QWidget):
    def __init__(self, parent_browser):
        super().__init__()
        self.parent_browser = parent_browser
        self.shortcuts = []
        self.load_shortcuts()
        self.init_ui()

    def init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.update_background("#f0f2f5", "#c9d6ff")

        title = QLabel("LeEu")
        title.setStyleSheet(
            "font-size: 80px; font-weight: bold; color: #4285F4; background: transparent; font-family: 'Segoe UI';")
        self.main_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(25)
        self.main_layout.addWidget(self.grid_widget, alignment=Qt.AlignmentFlag.AlignCenter)
        self.refresh_shortcuts()

    def update_background(self, col1, col2):
        self.setStyleSheet(
            f"NewTabPage {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {col1}, stop:1 {col2}); }}")

    def refresh_shortcuts(self):
        for i in reversed(range(self.grid_layout.count())):
            if self.grid_layout.itemAt(i).widget(): self.grid_layout.itemAt(i).widget().setParent(None)
        for i, (name, url) in enumerate(self.shortcuts):
            btn = QPushButton(name)
            btn.setFixedSize(110, 110)
            btn.setStyleSheet(
                "QPushButton { background: white; border-radius: 20px; border: 1px solid #ddd; font-size: 14px; color: #444; } QPushButton:hover { border: 1.5px solid #4285F4; }")
            btn.clicked.connect(lambda checked, u=url: self.parent_browser.load_url_in_current(u))
            self.grid_layout.addWidget(btn, 0, i)

        add_btn = QPushButton("+")
        add_btn.setFixedSize(110, 110)
        add_btn.setStyleSheet(
            "QPushButton { background: rgba(0,0,0,0.03); border: 2px dashed #ccc; border-radius: 20px; font-size: 24px; color: #888; } QPushButton:hover { border-color: #4285F4; color: #4285F4; }")
        add_btn.clicked.connect(self.add_custom_shortcut)
        self.grid_layout.addWidget(add_btn, 0, len(self.shortcuts))

    def add_custom_shortcut(self):
        name, ok1 = QInputDialog.getText(self, "Add", "Name:")
        if ok1 and name:
            url, ok2 = QInputDialog.getText(self, "Add", "URL:")
            if ok2 and url:
                if not url.startswith("http"): url = "https://" + url
                self.shortcuts.append((name, url))
                with open(SHORTCUTS_FILE, "w") as f:
                    json.dump(self.shortcuts, f)
                self.refresh_shortcuts()

    def load_shortcuts(self):
        if os.path.exists(SHORTCUTS_FILE):
            try:
                with open(SHORTCUTS_FILE, "r") as f:
                    self.shortcuts = json.load(f)
            except:
                self.shortcuts = []


class AdvancedBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("LeEu Browser")
        self.setGeometry(100, 100, 1200, 800)
        self.history_list = []
        self.bookmarks = []
        self.blocked_count = 0
        self.is_dark_mode = False
        self.incognito = False

        self.privacy_shield = PrivacyShield(self)
        QWebEngineProfile.defaultProfile().setUrlRequestInterceptor(self.privacy_shield)

        self.load_data()
        self.init_ui()
        self.load_session()

    def init_ui(self):
        self.update_style()
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # Unified Header (Tabs connected to Navbar)
        self.tab_container = QWidget()
        self.tab_container.setObjectName("tab_container")
        self.tab_layout = QHBoxLayout(self.tab_container)
        self.tab_layout.setContentsMargins(5, 5, 5, 0)

        self.tab_bar = QTabBar()
        self.tab_bar.setTabsClosable(True)
        self.tab_bar.setMovable(True)
        self.tab_bar.tabCloseRequested.connect(self.close_tab)
        self.tab_bar.tabMoved.connect(self.move_tab_content)
        self.tab_bar.currentChanged.connect(self.current_tab_changed)

        self.add_btn = QToolButton()
        self.add_btn.setText("+")
        self.add_btn.setStyleSheet("border: none; font-size: 18px;")
        self.add_btn.clicked.connect(lambda: self.add_new_tab())

        self.tab_layout.addWidget(self.tab_bar)
        self.tab_layout.addWidget(self.add_btn)
        self.tab_layout.addStretch()
        self.main_layout.addWidget(self.tab_container)

        # Navbar (Chrome Style)
        self.navbar = QToolBar()
        self.navbar.setMovable(False)
        self.main_layout.addWidget(self.navbar)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Search securely...")
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.navbar.addWidget(self.url_bar)

        self.incog_act = QAction("🕵️", self)
        self.incog_act.triggered.connect(self.toggle_incognito)
        self.navbar.addAction(self.incog_act)

        self.snap_act = QAction("📸", self)
        self.snap_act.triggered.connect(self.take_snapshot)
        self.navbar.addAction(self.snap_act)

        self.panel_act = QAction("Panel", self)
        self.panel_act.triggered.connect(self.toggle_side_panel)
        self.navbar.addAction(self.panel_act)

        # Content Layout
        self.content_layout = QHBoxLayout()
        self.main_layout.addLayout(self.content_layout)
        self.stack = QStackedWidget()
        self.content_layout.addWidget(self.stack)

        # Side Panel
        self.side_panel = QFrame()
        self.side_panel.setFixedWidth(280)
        self.side_panel.setVisible(False)
        self.panel_layout = QVBoxLayout(self.side_panel)
        self.panel_tabs = QTabWidget()

        self.hist_list = QListWidget()
        self.book_list = QListWidget()
        self.sec_pane = QWidget()

        self.panel_tabs.addTab(self.hist_list, "History")
        self.panel_tabs.addTab(self.book_list, "Saved")
        self.panel_tabs.addTab(self.sec_pane, "Shield")

        sec_layout = QVBoxLayout(self.sec_pane)
        self.shield_lbl = QLabel("Shield Status")
        sec_layout.addWidget(self.shield_lbl)

        self.dev_check = QCheckBox("Dev Tools (F12)")
        self.dev_check.stateChanged.connect(self.toggle_dev)
        sec_layout.addWidget(self.dev_check)

        color_btn = QPushButton("Change Colors")
        color_btn.clicked.connect(self.change_theme)
        sec_layout.addWidget(color_btn)
        sec_layout.addStretch()

        self.panel_layout.addWidget(self.panel_tabs)
        self.content_layout.addWidget(self.side_panel)

        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def update_style(self):
        bg = "#202124" if self.is_dark_mode else "#FFFFFF"
        fg = "#FFFFFF" if self.is_dark_mode else "#495057"
        self.setStyleSheet(f"""
            QMainWindow {{ background-color: {bg}; }}
            #tab_container {{ background-color: #e9ecef; border-bottom: 1px solid #dee2e6; }}
            QTabBar::tab {{ background: #dee2e6; padding: 8px 15px; border-top-left-radius: 10px; border-top-right-radius: 10px; margin-right: 2px; min-width: 140px; border: none; }}
            QTabBar::tab:selected {{ background: {bg}; color: #1A73E8; font-weight: bold; border-bottom: 2px solid {bg}; }}
            QLineEdit {{ border-radius: 12px; padding: 6px; background: #f1f3f4; border: 1px solid transparent; }}
            QToolBar {{ background: {bg}; border: none; padding-top: 0px; }}
            QMenu {{ background-color: {bg}; color: {fg}; border: 1px solid #dcdcdc; }}
        """)

    def toggle_incognito(self):
        self.incognito = not self.incognito
        self.show_notification(f"LeEu Private: {'ON' if self.incognito else 'OFF'}")
        self.add_new_tab()

    def take_snapshot(self):
        pixmap = self.stack.currentWidget().grab()
        path, _ = QFileDialog.getSaveFileName(self, "Save Snapshot", "LeEu_Snap.png", "Images (*.png)")
        if path: pixmap.save(path)

    def toggle_dev(self, state):
        QWebEngineProfile.defaultProfile().settings().setAttribute(
            QWebEngineSettings.WebAttribute.DeveloperExtrasEnabled, state == 2)

    def toggle_side_panel(self):
        self.side_panel.setVisible(not self.side_panel.isVisible())
        self.shield_lbl.setText(f"LeEu Shield:\nBlocked {self.blocked_count} Items")
        self.hist_list.clear()
        for h in self.history_list[::-1][:50]: self.hist_list.addItem(h)

    def show_context_menu(self, pos):
        menu = QMenu(self)
        menu.addAction("New LeEu Tab", self.add_new_tab)
        menu.addAction("Reload", lambda: self.get_current_browser().reload())
        menu.addSeparator()
        menu.addAction("Snapshot", self.take_snapshot)
        menu.exec(QCursor.pos())

    def add_new_tab(self, url=None, label="New Tab"):
        browser = QWebEngineView() if url and url != "about:blank" else NewTabPage(self)
        if hasattr(browser, 'page'):
            browser.titleChanged.connect(lambda t, b=browser: self.tab_bar.setTabText(self.stack.indexOf(b), t[:15]))
            browser.urlChanged.connect(lambda u, b=browser: self.update_ui(u, b))
            if url: browser.setUrl(QUrl(url))

        i = self.stack.addWidget(browser)
        self.tab_bar.addTab(label)
        self.tab_bar.setCurrentIndex(i)

        fade = QGraphicsOpacityEffect(browser)
        browser.setGraphicsEffect(fade)
        anim = QPropertyAnimation(fade, b"opacity")
        anim.setDuration(400);
        anim.setStartValue(0);
        anim.setEndValue(1);
        anim.start()
        setattr(browser, "anim_ref", anim)  # Prevent garbage collection

    def update_ui(self, qurl, browser):
        if browser == self.get_current_browser(): self.url_bar.setText(qurl.toString())
        if not self.incognito: self.history_list.append(qurl.toString())

    def navigate_to_url(self):
        t = self.url_bar.text().strip()
        url = f"https://google.com/search?q={t}" if "." not in t else (t if t.startswith("http") else "https://" + t)
        curr = self.get_current_browser()
        if isinstance(curr, NewTabPage):
            self.load_url_in_current(url)
        else:
            curr.setUrl(QUrl(url))

    def load_url_in_current(self, url):
        nb = QWebEngineView();
        nb.setUrl(QUrl(url))
        idx = self.stack.currentIndex()
        self.stack.removeWidget(self.stack.widget(idx))
        self.stack.insertWidget(idx, nb)
        self.stack.setCurrentIndex(idx)
        nb.titleChanged.connect(lambda t: self.tab_bar.setTabText(idx, t[:15]))
        nb.urlChanged.connect(lambda u: self.update_ui(u, nb))

    def move_tab_content(self, f, t):
        w = self.stack.widget(f)
        self.stack.removeWidget(w);
        self.stack.insertWidget(t, w);
        self.stack.setCurrentIndex(t)

    def close_tab(self, i):
        if self.tab_bar.count() > 1:
            self.tab_bar.removeTab(i); self.stack.removeWidget(self.stack.widget(i))
        else:
            self.close()

    def current_tab_changed(self, i):
        self.stack.setCurrentIndex(i)
        if hasattr(self.get_current_browser(), 'url'): self.url_bar.setText(self.get_current_browser().url().toString())

    def get_current_browser(self):
        return self.stack.currentWidget()

    def change_theme(self):
        c1 = QColorDialog.getColor();
        c2 = QColorDialog.getColor()
        if c1.isValid() and c2.isValid():
            for i in range(self.stack.count()):
                if isinstance(self.stack.widget(i), NewTabPage):
                    self.stack.widget(i).update_background(c1.name(), c2.name())

    def toggle_dark_mode(self):
        self.is_dark_mode = not self.is_dark_mode;
        self.update_style()

    def show_notification(self, m):
        n = QLabel(m, self);
        n.setStyleSheet("background: #1a73e8; color: white; padding: 12px; border-radius: 20px;")
        n.adjustSize();
        n.move(self.width() - n.width() - 20, self.height() - n.height() - 30);
        n.show()
        QTimer.singleShot(3000, n.close)

    def load_data(self):
        if os.path.exists(HISTORY_FILE):
            try:
                self.history_list = json.load(open(HISTORY_FILE))
            except:
                pass

    def load_session(self):
        if os.path.exists(SESSION_FILE):
            try:
                for u in json.load(open(SESSION_FILE)): self.add_new_tab(u)
            except:
                pass
        if self.tab_bar.count() == 0: self.add_new_tab()

    def closeEvent(self, e):
        if not self.incognito:
            json.dump([self.stack.widget(i).url().toString() for i in range(self.stack.count()) if
                       hasattr(self.stack.widget(i), 'url')], open(SESSION_FILE, "w"))
            json.dump(self.history_list[-200:], open(HISTORY_FILE, "w"))
        e.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AdvancedBrowser()
    window.show()
    sys.exit(app.exec())
