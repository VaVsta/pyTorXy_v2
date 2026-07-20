#!/usr/bin/env python3
"""
pyTorXy v2 - Modern Tor Proxy Manager
Built with PyQt6, supports obfs4/snowflake/webtunnel bridges
"""

import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QComboBox, QLineEdit, QSpinBox,
    QGroupBox, QTabWidget, QCheckBox, QMessageBox, QSystemTrayIcon,
    QMenu, QStyle, QFrame, QSplitter
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon, QColor, QPalette

from tor_manager import TorManager
from privoxy_manager import PrivoxyManager
from themes import get_theme, THEMES


class TorOutputThread(QThread):
    """Thread for reading Tor/Privoxy output in batches"""
    output = pyqtSignal(list)

    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self._running = True

    def run(self):
        while self._running:
            batch = []
            line = self.manager.read_output()
            if line:
                batch.append(line.rstrip())
                self.manager.non_blocking_drain(batch)
                if batch:
                    self.output.emit(batch)
            else:
                self.msleep(50)

    def stop(self):
        self._running = False


class IpCheckThread(QThread):
    """Thread for checking Tor IP without blocking GUI"""
    ip_found = pyqtSignal(str)
    ip_failed = pyqtSignal()

    def __init__(self, tor_manager, socks_port):
        super().__init__()
        self.tor_manager = tor_manager
        self.socks_port = socks_port

    def run(self):
        ip = self.tor_manager.get_ip(self.socks_port)
        if ip:
            self.ip_found.emit(ip)
        else:
            self.ip_failed.emit()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.tor_manager = TorManager()
        self.privoxy_manager = PrivoxyManager()
        self.output_thread = None
        self.privoxy_output_thread = None
        self.ip_check_thread = None
        self.current_theme = "dark"

        self.setWindowTitle("pyTorXy v2 — Tor Менеджер")
        self.setMinimumSize(900, 650)

        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tor-icon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        else:
            self.setWindowIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))

        self.init_tray()
        self.init_ui()
        self.load_theme()
        self.update_status()

    def init_tray(self):
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tor-icon.png")
        if os.path.exists(icon_path):
            tray_icon = QIcon(icon_path)
        else:
            tray_icon = self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.tray = QSystemTrayIcon(tray_icon, self)
        self.tray.setToolTip("pyTorXy v2")

        tray_menu = QMenu()
        show_action = tray_menu.addAction("Показать")
        show_action.triggered.connect(self.show_restore)
        tray_menu.addSeparator()
        quit_action = tray_menu.addAction("Выход")
        quit_action.triggered.connect(self.quit_app)

        self.tray.setContextMenu(tray_menu)
        self.tray.activated.connect(self.on_tray_activated)
        self.tray.show()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_restore()

    def show_restore(self):
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def quit_app(self):
        self.stop_tor()
        self.tray.hide()
        QApplication.quit()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        sidebar = self.create_sidebar()
        content = self.create_content()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content, 1)

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setFixedWidth(200)
        sidebar.setObjectName("sidebar")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(10, 20, 10, 20)

        logo = QLabel("pyTorXy")
        logo.setObjectName("logo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo)

        version = QLabel("v2.0.0")
        version.setObjectName("version")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)

        layout.addSpacing(30)

        buttons = [
            ("Панель", self.show_dashboard),
            ("Настройки Tor", self.show_tor_config),
            ("Мосты", self.show_bridges),
            ("Настройки", self.show_settings),
            ("О программе", self.show_about),
        ]

        self.sidebar_buttons = []
        for text, callback in buttons:
            btn = QPushButton(text)
            btn.setObjectName("sidebar_btn")
            btn.clicked.connect(lambda checked, c=callback: c())
            layout.addWidget(btn)
            self.sidebar_buttons.append(btn)

        layout.addStretch()

        theme_btn = QPushButton("Сменить тему")
        theme_btn.setObjectName("theme_btn")
        theme_btn.clicked.connect(self.toggle_theme)
        layout.addWidget(theme_btn)

        exit_btn = QPushButton("Выход")
        exit_btn.setObjectName("exit_btn")
        exit_btn.clicked.connect(self.close)
        layout.addWidget(exit_btn)

        return sidebar

    def create_content(self):
        content = QWidget()
        content.setObjectName("content")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(20, 20, 20, 20)

        self.stack = QTabWidget()
        self.stack.setTabPosition(QTabWidget.TabPosition.North)
        self.stack.tabBar().hide()

        self.dashboard = self.create_dashboard()
        self.tor_config_tab = self.create_tor_config()
        self.bridges_tab = self.create_bridges()
        self.settings_tab = self.create_settings()
        self.about_tab = self.create_about()

        self.stack.addTab(self.dashboard, "Панель")
        self.stack.addTab(self.tor_config_tab, "Настройки Tor")
        self.stack.addTab(self.bridges_tab, "Мосты")
        self.stack.addTab(self.settings_tab, "Настройки")
        self.stack.addTab(self.about_tab, "О программе")

        layout.addWidget(self.stack)
        self.stack.setCurrentIndex(0)

        return content

    def create_dashboard(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        status_group = QGroupBox("Статус")
        status_layout = QVBoxLayout()

        self.status_label = QLabel("Статус: Остановлен")
        self.status_label.setObjectName("status_label")
        status_layout.addWidget(self.status_label)

        self.socks_port_label = QLabel("SOCKS порт: 9050")
        status_layout.addWidget(self.socks_port_label)

        self.ip_label = QLabel("IP: -")
        status_layout.addWidget(self.ip_label)

        status_group.setLayout(status_layout)
        layout.addWidget(status_group)

        control_group = QGroupBox("Управление")
        control_layout = QHBoxLayout()

        self.start_btn = QPushButton("Запустить Tor")
        self.start_btn.setObjectName("start_btn")
        self.start_btn.clicked.connect(self.start_tor)
        control_layout.addWidget(self.start_btn)

        self.stop_btn = QPushButton("Остановить Tor")
        self.stop_btn.setObjectName("stop_btn")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_tor)
        control_layout.addWidget(self.stop_btn)

        self.restart_btn = QPushButton("Перезапуск")
        self.restart_btn.setEnabled(False)
        self.restart_btn.clicked.connect(self.restart_tor)
        control_layout.addWidget(self.restart_btn)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        log_group = QGroupBox("Лог Tor")
        log_layout = QVBoxLayout()

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setObjectName("log_output")
        log_layout.addWidget(self.log_output)

        log_group.setLayout(log_layout)
        layout.addWidget(log_group, 1)

        return widget

    def create_tor_config(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        proxy_type_group = QGroupBox("Тип прокси")
        proxy_type_layout = QHBoxLayout()

        proxy_type_layout.addWidget(QLabel("Тип:"))
        self.proxy_type = QComboBox()
        self.proxy_type.addItems(["socks5", "socks4", "http", "https"])
        self.proxy_type.currentTextChanged.connect(self.on_proxy_type_changed)
        proxy_type_layout.addWidget(self.proxy_type)

        proxy_type_group.setLayout(proxy_type_layout)
        layout.addWidget(proxy_type_group)

        socks_group = QGroupBox("SOCKS прокси")
        socks_layout = QHBoxLayout()

        socks_layout.addWidget(QLabel("Порт:"))
        self.socks_port = QSpinBox()
        self.socks_port.setRange(1024, 65535)
        self.socks_port.setValue(9050)
        socks_layout.addWidget(self.socks_port)

        self.socks_local = QCheckBox("Только локально")
        self.socks_local.setChecked(True)
        socks_layout.addWidget(self.socks_local)

        socks_group.setLayout(socks_layout)
        layout.addWidget(socks_group)

        http_group = QGroupBox("HTTP/HTTPS прокси (через Privoxy)")
        http_layout = QVBoxLayout()

        self.http_proxy_group = http_group

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("HTTP порт:"))
        self.http_port = QSpinBox()
        self.http_port.setRange(1024, 65535)
        self.http_port.setValue(8118)
        row1.addWidget(self.http_port)

        self.http_listen_all = QCheckBox("Слушать на всех интерфейсах")
        row1.addWidget(self.http_listen_all)
        http_layout.addLayout(row1)

        self.http_proxy_info = QLabel("Privoxy перенаправляет HTTP/HTTPS трафик через SOCKS прокси Tor")
        self.http_proxy_info.setStyleSheet("color: #6c7086; font-size: 11px;")
        http_layout.addWidget(self.http_proxy_info)

        http_group.setLayout(http_layout)
        layout.addWidget(http_group)

        self.on_proxy_type_changed("socks5")

        exit_group = QGroupBox("Выходные узлы")
        exit_layout = QVBoxLayout()

        exit_layout.addWidget(QLabel("Коды стран (через запятую):"))
        self.exit_nodes = QLineEdit()
        self.exit_nodes.setPlaceholderText("напр., us,de,nl (пусто = любые)")
        exit_layout.addWidget(self.exit_nodes)

        exit_group.setLayout(exit_layout)
        layout.addWidget(exit_group)

        circuit_group = QGroupBox("Опции цепочки")
        circuit_layout = QVBoxLayout()

        self.isolate_dest = QCheckBox("Изоляция адреса назначения")
        self.isolate_dest.setChecked(True)
        circuit_layout.addWidget(self.isolate_dest)

        self.isolate_port = QCheckBox("Изоляция порта назначения")
        self.isolate_port.setChecked(True)
        circuit_layout.addWidget(self.isolate_port)

        circuit_group.setLayout(circuit_layout)
        layout.addWidget(circuit_group)

        save_btn = QPushButton("Сохранить конфигурацию")
        save_btn.clicked.connect(self.save_tor_config)
        layout.addWidget(save_btn)

        layout.addStretch()
        return widget

    def on_proxy_type_changed(self, proxy_type):
        is_http = proxy_type in ("http", "https")
        self.http_proxy_group.setVisible(is_http)

    def create_bridges(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        bridge_type_group = QGroupBox("Тип моста")
        bridge_layout = QVBoxLayout()

        self.bridge_type = QComboBox()
        self.bridge_type.addItems(["obfs4", "snowflake", "webtunnel", "meek-azure"])
        self.bridge_type.currentTextChanged.connect(self.on_bridge_type_changed)
        bridge_layout.addWidget(self.bridge_type)

        bridge_type_group.setLayout(bridge_layout)
        layout.addWidget(bridge_type_group)

        bridge_input_group = QGroupBox("Добавить мост")
        bridge_input_layout = QVBoxLayout()

        bridge_input_layout.addWidget(QLabel("Строка моста:"))
        self.bridge_input = QTextEdit()
        self.bridge_input.setPlaceholderText("Вставьте строку моста сюда...")
        self.bridge_input.setMaximumHeight(80)
        bridge_input_layout.addWidget(self.bridge_input)

        add_btn = QPushButton("Добавить мост")
        add_btn.clicked.connect(self.add_bridge)
        bridge_input_layout.addWidget(add_btn)

        bridge_input_group.setLayout(bridge_input_layout)
        layout.addWidget(bridge_input_group)

        bridge_list_group = QGroupBox("Настроенные мосты")
        bridge_list_layout = QVBoxLayout()

        self.bridge_list = QTextEdit()
        self.bridge_list.setReadOnly(True)
        bridge_list_layout.addWidget(self.bridge_list)

        btn_layout = QHBoxLayout()
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.refresh_bridges)
        btn_layout.addWidget(refresh_btn)

        clear_btn = QPushButton("Очистить все")
        clear_btn.clicked.connect(self.clear_bridges)
        btn_layout.addWidget(clear_btn)

        bridge_list_layout.addLayout(btn_layout)
        bridge_list_group.setLayout(bridge_list_layout)
        layout.addWidget(bridge_list_group, 1)

        self.refresh_bridges()
        return widget

    def create_settings(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        theme_group = QGroupBox("Внешний вид")
        theme_layout = QVBoxLayout()

        theme_layout.addWidget(QLabel("Тема:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(THEMES.keys())
        self.theme_combo.currentTextChanged.connect(self.change_theme)
        theme_layout.addWidget(self.theme_combo)

        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)

        tor_group = QGroupBox("Бинарник Tor")
        tor_layout = QVBoxLayout()

        tor_layout.addWidget(QLabel("Путь к Tor:"))
        self.tor_path = QLineEdit("/usr/bin/tor")
        tor_layout.addWidget(self.tor_path)

        tor_group.setLayout(tor_layout)
        layout.addWidget(tor_group)

        save_btn = QPushButton("Сохранить настройки")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        layout.addStretch()
        return widget

    def create_about(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tor-icon-256.png")
        if os.path.exists(icon_path):
            icon_label = QLabel()
            icon_label.setPixmap(QIcon(icon_path).pixmap(128, 128))
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(icon_label)

        title = QLabel("pyTorXy v2")
        title.setObjectName("logo")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(10)

        desc = QLabel("Tor Proxy Manager — GUI для управления Tor\n SOCKS4/5, HTTP/HTTPS прокси, мосты")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("font-size: 13px;")
        layout.addWidget(desc)

        layout.addSpacing(20)

        info = QLabel(
            '<p style="text-align:center;">'
            'Форк оригинального pyTorXy<br><br>'
            'Автор форка: VaVsta<br>'
            'Лицензия: MIT<br><br>'
            '<a href="https://github.com/VaVsta/pyTorXy_v2">GitHub</a> | '
            '<a href="https://t.me/vavsta">Telegram</a>'
            '</p>'
        )
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setTextFormat(Qt.TextFormat.RichText)
        info.setStyleSheet("font-size: 12px; color: #6c7086;")
        info.setOpenExternalLinks(True)
        layout.addWidget(info)

        layout.addStretch()
        return widget

    def show_dashboard(self):
        self.stack.setCurrentIndex(0)

    def show_tor_config(self):
        self.stack.setCurrentIndex(1)

    def show_bridges(self):
        self.stack.setCurrentIndex(2)

    def show_settings(self):
        self.stack.setCurrentIndex(3)

    def show_about(self):
        self.stack.setCurrentIndex(4)

    def start_tor(self):
        proxy_type = self.proxy_type.currentText()
        config = {
            "proxy_type": proxy_type,
            "socks_port": self.socks_port.value(),
            "socks_local": self.socks_local.isChecked(),
            "exit_nodes": self.exit_nodes.text(),
            "isolate_dest": self.isolate_dest.isChecked(),
            "isolate_port": self.isolate_port.isChecked(),
            "tor_path": self.tor_path.text(),
        }

        if self.tor_manager.start(config):
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.restart_btn.setEnabled(True)
            self.status_label.setText("Статус: Запуск...")
            self.status_label.setStyleSheet("color: orange;")

            self.output_thread = TorOutputThread(self.tor_manager)
            self.output_thread.output.connect(self.on_tor_output_batch)
            self.output_thread.start()

            if proxy_type in ("http", "https"):
                if self.privoxy_manager.start(
                    http_port=self.http_port.value(),
                    socks_port=self.socks_port.value(),
                    listen_all=self.http_listen_all.isChecked()
                ):
                    self.privoxy_output_thread = TorOutputThread(self.privoxy_manager)
                    self.privoxy_output_thread.output.connect(self.on_tor_output_batch)
                    self.privoxy_output_thread.start()
                    self.log_output.append(f"[Privoxy] Запущен на порту {self.http_port.value()}")
                else:
                    self.log_output.append("[Privoxy] Не удалось запустить (privoxy установлен?)")

            self.status_timer = QTimer()
            self.status_timer.timeout.connect(self.update_status)
            self.status_timer.start(10000)
        else:
            QMessageBox.critical(self, "Ошибка", "Не удалось запустить Tor")

    def stop_tor(self):
        if self.output_thread:
            self.output_thread.stop()
            self.output_thread.wait()

        if self.privoxy_output_thread:
            self.privoxy_output_thread.stop()
            self.privoxy_output_thread.wait()
            self.privoxy_output_thread = None

        if self.ip_check_thread and self.ip_check_thread.isRunning():
            self.ip_check_thread.terminate()
            self.ip_check_thread.wait()
            self.ip_check_thread = None

        if hasattr(self, 'status_timer'):
            self.status_timer.stop()

        self.privoxy_manager.stop()
        self.tor_manager.stop()
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.restart_btn.setEnabled(False)
        self.status_label.setText("Статус: Остановлен")
        self.status_label.setStyleSheet("")
        self.ip_label.setText("IP: -")

    def restart_tor(self):
        self.stop_tor()
        QTimer.singleShot(1000, self.start_tor)

    def update_status(self):
        if self.tor_manager.is_running:
            self.status_label.setText("Статус: Работает")
            self.status_label.setStyleSheet("color: green;")

            if self.ip_check_thread is None or not self.ip_check_thread.isRunning():
                self.ip_check_thread = IpCheckThread(self.tor_manager, self.socks_port.value())
                self.ip_check_thread.ip_found.connect(self.on_ip_found)
                self.ip_check_thread.start()

            proxy_type = self.proxy_type.currentText()
            if proxy_type in ("http", "https") and self.privoxy_manager.is_running:
                self.socks_port_label.setText(f"SOCKS: 127.0.0.1:{self.socks_port.value()} | HTTP: 127.0.0.1:{self.http_port.value()}")
            else:
                self.socks_port_label.setText(f"{proxy_type.upper()} порт: {self.socks_port.value()}")

    def on_ip_found(self, ip):
        self.ip_label.setText(f"IP: {ip}")

    def on_tor_output_batch(self, lines):
        self.log_output.append("\n".join(lines))
        for line in lines:
            if "Bootstrapped 100%" in line:
                self.status_label.setText("Статус: Подключено")
                self.status_label.setStyleSheet("color: green;")

    def on_bridge_type_changed(self, bridge_type):
        placeholders = {
            "obfs4": "obfs4 IP:PORT FINGERPRINT cert=... iat-mode=...",
            "snowflake": "snowflake IP:PORT FINGERPRINT url=... front=...",
            "webtunnel": "webtunnel IP:PORT FINGERPRINT url=...",
            "meek-azure": "meek-azure IP:PORT FINGERPRINT url=...",
        }
        self.bridge_input.setPlaceholderText(placeholders.get(bridge_type, ""))

    def add_bridge(self):
        bridge_line = self.bridge_input.toPlainText().strip()
        if bridge_line:
            bridge_type = self.bridge_type.currentText()
            self.tor_manager.add_bridge(bridge_type, bridge_line)
            self.bridge_input.clear()
            self.refresh_bridges()

    def refresh_bridges(self):
        bridges = self.tor_manager.get_bridges()
        self.bridge_list.setPlainText("\n".join(bridges) if bridges else "Мосты не настроены")

    def clear_bridges(self):
        reply = QMessageBox.question(
            self, "Очистить мосты",
            "Удалить все настроенные мосты?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.tor_manager.clear_bridges()
            self.refresh_bridges()

    def save_tor_config(self):
        self.tor_manager.save_config({
            "proxy_type": self.proxy_type.currentText(),
            "SocksPort": self.socks_port.value(),
            "ExitNodes": self.exit_nodes.text(),
            "IsolateDestAddr": self.isolate_dest.isChecked(),
            "IsolateDestPort": self.isolate_port.isChecked(),
        })
        QMessageBox.information(self, "Сохранено", "Конфигурация успешно сохранена")

    def save_settings(self):
        self.tor_manager.tor_path = self.tor_path.text()
        QMessageBox.information(self, "Сохранено", "Настройки успешно сохранены")

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.load_theme()

    def change_theme(self, theme_name):
        self.current_theme = theme_name
        self.load_theme()

    def load_theme(self):
        self.setStyleSheet(get_theme(self.current_theme))

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray.showMessage("pyTorXy v2", "Работает в фоновом режиме", QSystemTrayIcon.MessageIcon.Information, 2000)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("pyTorXy")
    app.setApplicationVersion("2.0.0")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
