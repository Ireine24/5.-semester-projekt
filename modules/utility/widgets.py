from bibli import *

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