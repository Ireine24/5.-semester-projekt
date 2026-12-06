from bibli import *


def show_message_box(
    parent: QWidget,
    icon: QMessageBox.Icon,
    title: str,
    message: str,
):
    dialog = QMessageBox(
        icon,
        title,
        message,
        QMessageBox.StandardButton.Ok,
        parent,
    )
    dialog.setStyleSheet("""
        QPushButton {
            background-color: white;
            border: 1px solid #777777;
            padding: 5px 16px;
        }
        QPushButton:hover {
            background-color: #f0f0f0;
        }
    """)
    dialog.exec()


class BorderedFeatureCheckBox(QCheckBox):
    def paintEvent(self, event):
        super().paintEvent(event)

        option = QStyleOptionButton()
        self.initStyleOption(option)
        indicator = self.style().subElementRect(
            QStyle.SubElement.SE_CheckBoxIndicator, option, self
        )
        painter = QPainter(self)
        painter.setPen(QColor("gray"))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(indicator.adjusted(0, 0, -1, -1))