from PyQt6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor
from PyQt6.QtCore import QRegularExpression

class JsonHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.highlighting_rules = []
        self.add_basic_rules()
        self.add_value_rules()

    def add_basic_rules(self):
        # Braces/Brackets - Light Gray
        format_braces = self.create_format("#AAAAAA")
        self.highlighting_rules.append((
            QRegularExpression(r"[\[\]{}]"),
            format_braces,
            0
        ))

        # Strings - Green
        format_string = self.create_format("#00FF00")
        self.highlighting_rules.append((
            QRegularExpression(r'"[^"\\]*(\\.[^"\\]*)*"'),
            format_string,
            0
        ))

        # Numbers - Light Brown
        format_number = self.create_format("#CDA869")
        self.highlighting_rules.append((
            QRegularExpression(r"\b\d+(?:\.\d+)?\b"),
            format_number,
            0
        ))

    def add_value_rules(self):
        # String Values - Light Brown
        format_value_string = self.create_format("#D2B48C")
        self.highlighting_rules.append((
            QRegularExpression(r'(:\s*)("[^"\\]*(\\.[^"\\]*)*")'),
            format_value_string,
            2
        ))

        # Number Values - Violet
        format_value_number = self.create_format("#EE82EE")
        self.highlighting_rules.append((
            QRegularExpression(r'(:\s*)(-?\b\d+(?:\.\d+)?\b)'),
            format_value_number,
            2
        ))

    def create_format(self, color):
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        return fmt

    def highlightBlock(self, text):
        self.apply_rules(text)

    def apply_rules(self, text, offset=0):
        for pattern, fmt, group in self.highlighting_rules:
            iterator = pattern.globalMatch(text)
            while iterator.hasNext():
                match = iterator.next()
                start = match.capturedStart(group)
                length = match.capturedLength(group)
                if start >= 0:
                    self.setFormat(offset + start, length, fmt)

class TimestampJsonHighlighter(JsonHighlighter):
    def highlightBlock(self, text):
        # Match timestamp prefix (e.g., "hh:mm:ss:")
        timestamp_re = QRegularExpression(r"^(\d{2}:\d{2}:\d{2}):")
        match = timestamp_re.match(text)
        start_pos = match.capturedLength() if match.hasMatch() else 0

        # Apply rules only to the JSON part (after timestamp)
        json_part = text[start_pos:]
        super().apply_rules(json_part, start_pos)  # Key change: Use apply_rules with offset