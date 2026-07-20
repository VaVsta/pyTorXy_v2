#!/usr/bin/env python3
"""
Theme definitions for pyTorXy
"""

DARK_THEME = """
QMainWindow, QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
}

#sidebar {
    background-color: #181825;
    border-right: 1px solid #313244;
}

#logo {
    color: #cba6f7;
    font-size: 24px;
    font-weight: bold;
}

#version {
    color: #6c7086;
    font-size: 12px;
}

QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
}

QPushButton:hover {
    background-color: #45475a;
}

QPushButton:pressed {
    background-color: #585b70;
}

QPushButton:disabled {
    background-color: #1e1e2e;
    color: #585b70;
}

#sidebar_btn {
    background-color: transparent;
    text-align: left;
    padding: 10px 15px;
    border-radius: 8px;
}

#sidebar_btn:hover {
    background-color: #313244;
}

#start_btn {
    background-color: #a6e3a1;
    color: #1e1e2e;
    font-weight: bold;
}

#start_btn:hover {
    background-color: #94e2d5;
}

#stop_btn {
    background-color: #f38ba8;
    color: #1e1e2e;
    font-weight: bold;
}

#stop_btn:hover {
    background-color: #eba0ac;
}

#theme_btn {
    background-color: #45475a;
}

#exit_btn {
    background-color: #f38ba8;
    color: #1e1e2e;
}

QGroupBox {
    border: 1px solid #313244;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 15px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 15px;
    padding: 0 5px;
}

QTextEdit, QLineEdit, QSpinBox, QComboBox {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 8px;
    font-size: 13px;
}

QTextEdit:focus, QLineEdit:focus, QSpinBox:focus {
    border: 1px solid #cba6f7;
}

QComboBox::drop-down {
    border: none;
}

QComboBox::down-arrow {
    image: none;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #45475a;
}

QCheckBox::indicator:checked {
    background-color: #cba6f7;
    border: 2px solid #cba6f7;
}

QTabWidget::pane {
    border: none;
}

QTabBar::tab {
    background-color: #313244;
    color: #cdd6f4;
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}

QTabBar::tab:selected {
    background-color: #45475a;
}

#status_label {
    font-size: 14px;
    font-weight: bold;
}

#log_output {
    font-family: 'Fira Code', 'Consolas', monospace;
    font-size: 12px;
    background-color: #11111b;
}

QScrollBar:vertical {
    background-color: #181825;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #45475a;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #585b70;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""

LIGHT_THEME = """
QMainWindow, QWidget {
    background-color: #eff1f5;
    color: #4c4f69;
}

#sidebar {
    background-color: #e6e9ef;
    border-right: 1px solid #ccd0da;
}

#logo {
    color: #8839ef;
    font-size: 24px;
    font-weight: bold;
}

#version {
    color: #9ca0b0;
    font-size: 12px;
}

QPushButton {
    background-color: #ccd0da;
    color: #4c4f69;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
}

QPushButton:hover {
    background-color: #bcc0cc;
}

QPushButton:pressed {
    background-color: #acb0be;
}

QPushButton:disabled {
    background-color: #eff1f5;
    color: #9ca0b0;
}

#sidebar_btn {
    background-color: transparent;
    text-align: left;
    padding: 10px 15px;
    border-radius: 8px;
}

#sidebar_btn:hover {
    background-color: #ccd0da;
}

#start_btn {
    background-color: #40a02b;
    color: #ffffff;
    font-weight: bold;
}

#start_btn:hover {
    background-color: #179299;
}

#stop_btn {
    background-color: #d20f39;
    color: #ffffff;
    font-weight: bold;
}

#stop_btn:hover {
    background-color: #e64553;
}

#theme_btn {
    background-color: #acb0be;
}

#exit_btn {
    background-color: #d20f39;
    color: #ffffff;
}

QGroupBox {
    border: 1px solid #ccd0da;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 15px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 15px;
    padding: 0 5px;
}

QTextEdit, QLineEdit, QSpinBox, QComboBox {
    background-color: #ffffff;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 6px;
    padding: 8px;
    font-size: 13px;
}

QTextEdit:focus, QLineEdit:focus, QSpinBox:focus {
    border: 1px solid #8839ef;
}

QComboBox::drop-down {
    border: none;
}

QComboBox::down-arrow {
    image: none;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #ccd0da;
}

QCheckBox::indicator:checked {
    background-color: #8839ef;
    border: 2px solid #8839ef;
}

QTabWidget::pane {
    border: none;
}

QTabBar::tab {
    background-color: #ccd0da;
    color: #4c4f69;
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}

QTabBar::tab:selected {
    background-color: #acb0be;
}

#status_label {
    font-size: 14px;
    font-weight: bold;
}

#log_output {
    font-family: 'Fira Code', 'Consolas', monospace;
    font-size: 12px;
    background-color: #ffffff;
}

QScrollBar:vertical {
    background-color: #e6e9ef;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #acb0be;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9ca0b0;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""

THEMES = {
    "dark": DARK_THEME,
    "light": LIGHT_THEME,
}


def get_theme(name: str = "dark") -> str:
    return THEMES.get(name, DARK_THEME)
