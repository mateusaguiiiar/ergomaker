
APP_STYLE = """
* {
    font-family: "Segoe UI";
}

QMainWindow {
    background-color: #111827;
}

QWidget {
    color: #F9FAFB;
}

QFrame#Sidebar {
    background-color: #1F2937;
    border-right: 1px solid #374151;
}

QLabel#Logo {
    font-size: 25px;
    font-weight: bold;
    color: #5EEAD4;
}

QLabel#Subtitle {
    color: #9CA3AF;
    font-size: 12px;
}

QPushButton#NavButton {
    background-color: transparent;
    color: #D1D5DB;
    text-align: left;
    padding: 13px;
    border: none;
    border-radius: 8px;
    font-size: 14px;
}

QPushButton#NavButton:hover {
    background-color: #374151;
}

QPushButton#NavButton:checked {
    background-color: #0F766E;
    color: white;
    font-weight: bold;
}

QLabel#PageTitle {
    font-size: 28px;
    font-weight: bold;
    color: #F9FAFB;
}

QLabel#PageDescription {
    font-size: 14px;
    color: #9CA3AF;
}

QFrame#ContentCard {
    background-color: #1F2937;
    border: 1px solid #374151;
    border-radius: 12px;
}

QLabel#CardTitle {
    font-size: 16px;
    font-weight: bold;
}

QPushButton#PrimaryButton {
    background-color: #0F766E;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 12px 20px;
    font-weight: bold;
}

QPushButton#PrimaryButton:hover {
    background-color: #115E59;
}

QPushButton {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 10px 16px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #334155;
}
QPushButton:disabled {
    background-color: #172033;
    color: #64748b;
    border-color: #1e293b;
}
QPushButton#PrimaryButton:disabled {
    background-color: #134e4a;
    color: #5eead4;
}
QPushButton#NavButton {
    background-color: transparent;
    border: none;
    text-align: left;
    padding: 12px 16px;
    color: #cbd5e1;
}
QPushButton#NavButton:hover {
    background-color: #1e293b;
    color: #ffffff;
}

QTableWidget {
    background-color: #1e293b;
    alternate-background-color: #243247;
    color: #e2e8f0;
    border: none;
    gridline-color: #334155;
    selection-background-color: #0f766e;
    selection-color: #ffffff;
}
QTableWidget::item {
    padding: 8px;
}
QHeaderView::section {
    background-color: #0f172a;
    color: #94a3b8;
    border: none;
    border-bottom: 1px solid #334155;
    padding: 10px 8px;
    font-weight: 600;
}
QTableCornerButton::section {
    background-color: #0f172a;
    border: none;
}
QScrollBar:vertical {
    background: #1e293b;
    width: 10px;
}
QScrollBar::handle:vertical {
    background: #475569;
    border-radius: 5px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
"""
