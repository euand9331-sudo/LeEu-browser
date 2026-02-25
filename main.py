import sys
import os
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtWidgets import (QApplication, QMainWindow, QToolBar, QLineEdit,
                             QTabBar, QStackedWidget, QWidget, QVBoxLayout,
                             QHBoxLayout, QToolButton, QSizePolicy, QDialog,
                             QLabel, QPushButton)
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineProfile


class AdvancedBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("LeEu Browser")
        self.setGeometry(100, 100, 1200, 800)

        # --- Enable Persistent Local Storage ---
        self.profile = QWebEngineProfile.defaultProfile()
        storage_path = os.path.join(os.getcwd(), "LeEu_Data")
        self.profile.setPersistentStoragePath(storage_path)
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)

        # --- Apply Professional Styling (QSS) ---
        # Note: We removed the broken QTabBar::close-button styling here!
        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFFFFF;
            }
            #tab_container {
                background-color: #DEE1E6;
            }
            QTabBar {
                background-color: transparent;
            }
            QTabBar::tab {
                background: #DEE1E6;
                color: #4A4A4A;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                padding: 8px 10px 8px 15px; /* Adjusted padding to fit our new close button */
                min-width: 120px;
                max-width: 220px;
                border: none;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #FFFFFF;
                color: #333333;
            }
            QTabBar::tab:hover:!selected {
                background: #D1D4D8;
            }
            #add_tab_btn {
                background: transparent;
                border-radius: 14px;
                font-size: 18px;
                font-weight: bold;
                color: #5F6368;
                padding: 4px;
                margin-top: 2px;
                margin-left: 2px;
            }
            #add_tab_btn:hover {
                background: #C4C7CB;
            }
            QToolBar {
                background: #FFFFFF;
                border-bottom: 1px solid #D1D1D1;
                padding: 4px 8px;
                spacing: 8px;
            }
            QToolButton {
                border: none;
                border-radius: 16px;
                padding: 6px;
                font-size: 16px;
                color: #5F6368;
            }
            QToolButton:hover {
                background-color: #F1F3F4;
            }
            QLineEdit {
                border: 1px solid #DFE1E5;
                border-radius: 16px;
                padding: 6px 16px;
                background: #F1F3F4;
                font-size: 14px;
                selection-background-color: #A0C8F0;
            }
            QLineEdit:focus {
                background: #FFFFFF;
                border: 1px solid #A0C8F0;
            }
            QDialog {
                background-color: #FFFFFF;
            }
            QPushButton {
                background-color: #1A73E8;
                color: white;
                border-radius: 4px;
                padding: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1557B0;
            }
        """)

        # --- Main Layout Engine ---
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # --- 1. Tab Bar System ---
        self.tab_container = QWidget()
        self.tab_container.setObjectName("tab_container")
        self.tab_layout = QHBoxLayout(self.tab_container)
        self.tab_layout.setContentsMargins(8, 8, 8, 0)
        self.tab_layout.setSpacing(0)

        self.tab_bar = QTabBar()
        self.tab_bar.setTabsClosable(True)  # Required to create the space for our custom button
        self.tab_bar.setDrawBase(False)
        self.tab_bar.setExpanding(False)
        self.tab_bar.setMovable(True)
        self.tab_bar.currentChanged.connect(self.current_tab_changed)
        self.tab_bar.tabMoved.connect(self.tab_moved_handler)

        self.add_tab_btn = QToolButton()
        self.add_tab_btn.setObjectName("add_tab_btn")
        self.add_tab_btn.setText("＋")
        self.add_tab_btn.setFixedSize(28, 28)
        self.add_tab_btn.clicked.connect(self.add_new_tab_action)

        self.tab_layout.addWidget(self.tab_bar)
        self.tab_layout.addWidget(self.add_tab_btn)
        self.tab_layout.addStretch()

        self.main_layout.addWidget(self.tab_container)

        # --- 2. Minimalist Navigation Bar ---
        self.navbar = QToolBar("Navigation")
        self.navbar.setMovable(False)
        self.main_layout.addWidget(self.navbar)

        back_btn = QAction("⟵", self)
        back_btn.setShortcut(QKeySequence("Alt+Left"))
        back_btn.triggered.connect(self.go_back)
        self.navbar.addAction(back_btn)

        forward_btn = QAction("⟶", self)
        forward_btn.setShortcut(QKeySequence("Alt+Right"))
        forward_btn.triggered.connect(self.go_forward)
        self.navbar.addAction(forward_btn)

        reload_btn = QAction("⟳", self)
        reload_btn.setShortcut(QKeySequence("Ctrl+R"))
        reload_btn.triggered.connect(self.reload_page)
        self.navbar.addAction(reload_btn)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Search the web or type a URL")
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.navbar.addWidget(self.url_bar)

        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.navbar.addWidget(spacer)

        account_btn = QAction("👤", self)
        account_btn.triggered.connect(self.show_leeu_account)
        self.navbar.addAction(account_btn)

        # --- 3. Browser Stack ---
        self.stack = QStackedWidget()
        self.main_layout.addWidget(self.stack)

        shortcut_new_tab = QAction(self)
        shortcut_new_tab.setShortcut(QKeySequence("Ctrl+T"))
        shortcut_new_tab.triggered.connect(self.add_new_tab_action)
        self.addAction(shortcut_new_tab)

        shortcut_close_tab = QAction(self)
        shortcut_close_tab.setShortcut(QKeySequence("Ctrl+W"))
        shortcut_close_tab.triggered.connect(self.close_current_tab)
        self.addAction(shortcut_close_tab)

        self.add_new_tab()

    # --- Feature Logic ---

    def create_custom_close_button(self):
        """Creates a beautiful, Firefox-style close button for our tabs."""
        btn = QToolButton()
        btn.setText("✕")
        btn.setFixedSize(18, 18)
        # Style it to look exactly like a modern browser close button
        btn.setStyleSheet("""
            QToolButton {
                background: transparent;
                border-radius: 9px;
                color: #5F6368;
                font-weight: bold;
                font-size: 10px;
                margin-top: 2px;
            }
            QToolButton:hover {
                background: #C4C7CB;
                color: #111111;
            }
        """)
        # Connect the click to our custom handler
        btn.clicked.connect(lambda _, b=btn: self.handle_custom_close_clicked(b))
        return btn

    def handle_custom_close_clicked(self, btn):
        """Finds out which tab the clicked close button belongs to and closes it."""
        for i in range(self.tab_bar.count()):
            # If this is the button we clicked, close this tab index
            if self.tab_bar.tabButton(i, QTabBar.ButtonPosition.RightSide) == btn:
                self.close_tab(i)
                break

    def get_current_browser(self):
        return self.stack.currentWidget()

    def go_back(self):
        if self.get_current_browser(): self.get_current_browser().back()

    def go_forward(self):
        if self.get_current_browser(): self.get_current_browser().forward()

    def reload_page(self):
        if self.get_current_browser(): self.get_current_browser().reload()

    def add_new_tab_action(self):
        self.add_new_tab()

    def add_new_tab(self, url=None, label="New Tab"):
        browser = QWebEngineView()

        if url:
            browser.setUrl(QUrl(url))
        else:
            custom_new_tab_html = """
            <html>
            <body style="margin:0; padding:0; background: url('https://images.unsplash.com/photo-1472214103451-9374bd1c798e?q=80&w=1600&auto=format&fit=crop') no-repeat center center fixed; background-size: cover; display: flex; flex-direction: column; justify-content: center; align-items: center; height: 100vh; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
                <h1 style="color: white; font-size: 84px; font-weight: bold; text-shadow: 0px 4px 12px rgba(0,0,0,0.6); margin-bottom: 5px; letter-spacing: 2px;">LeEu</h1>
                <h3 style="color: white; font-weight: 400; font-size: 20px; text-shadow: 0px 2px 8px rgba(0,0,0,0.6);">Where will you go today?</h3>
            </body>
            </html>
            """
            browser.setHtml(custom_new_tab_html)

        i = self.stack.addWidget(browser)
        self.tab_bar.addTab(label)

        # INJECT OUR CUSTOM CLOSE BUTTON HERE
        self.tab_bar.setTabButton(i, QTabBar.ButtonPosition.RightSide, self.create_custom_close_button())

        self.tab_bar.setCurrentIndex(i)

        browser.urlChanged.connect(lambda qurl, b=browser: self.update_url_bar(qurl, b))
        browser.loadFinished.connect(lambda _, b=browser: self.update_tab_title(b))

        self.url_bar.setFocus()

    def close_tab(self, index):
        if self.tab_bar.count() < 2:
            return

        widget = self.stack.widget(index)
        self.stack.removeWidget(widget)
        widget.deleteLater()

        self.tab_bar.removeTab(index)

    def close_current_tab(self):
        self.close_tab(self.tab_bar.currentIndex())

    def tab_moved_handler(self, from_index, to_index):
        widget = self.stack.widget(from_index)
        self.stack.removeWidget(widget)
        self.stack.insertWidget(to_index, widget)

    def navigate_to_url(self):
        text = self.url_bar.text().strip()
        if not text:
            return

        if "." in text and " " not in text:
            if not text.startswith("http"):
                text = "https://" + text
            self.get_current_browser().setUrl(QUrl(text))
        else:
            url = f"https://www.google.com/search?q={text}"
            self.get_current_browser().setUrl(QUrl(url))

    def update_url_bar(self, q, browser=None):
        if browser == self.get_current_browser():
            url_str = q.toString()
            if url_str.startswith("data:") or url_str == "about:blank":
                self.url_bar.clear()
            else:
                self.url_bar.setText(url_str)

    def update_tab_title(self, browser):
        index = self.stack.indexOf(browser)
        if index != -1:
            title = browser.page().title()
            if not title:
                title = "New Tab"
            elif len(title) > 20:
                title = title[:20] + "..."
            self.tab_bar.setTabText(index, title)

    def current_tab_changed(self, i):
        self.stack.setCurrentIndex(i)
        if self.get_current_browser():
            qurl = self.get_current_browser().url()
            self.update_url_bar(qurl, self.get_current_browser())

    def show_leeu_account(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("LeEu Account")
        dialog.setFixedSize(300, 250)

        layout = QVBoxLayout()

        title = QLabel("<h2>Sign in to LeEu</h2>")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Sync your bookmarks and passwords securely.")
        subtitle.setWordWrap(True)
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        user_input = QLineEdit()
        user_input.setPlaceholderText("LeEu Username")
        layout.addWidget(user_input)

        pass_input = QLineEdit()
        pass_input.setPlaceholderText("Password")
        pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(pass_input)

        login_btn = QPushButton("Sign In")
        login_btn.clicked.connect(dialog.accept)
        layout.addWidget(login_btn)

        dialog.setLayout(layout)
        dialog.exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AdvancedBrowser()
    window.show()
    sys.exit(app.exec())
