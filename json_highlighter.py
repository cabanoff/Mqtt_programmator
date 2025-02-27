
from PyQt6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QTextDocument
from PyQt6.QtCore import QRegularExpression  # <-- Fixed import

class JsonHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.highlighting_rules = []

        # Basic JSON syntax rules
        self.add_basic_rules()
        
        # Special rules for values in key:value pairs
        self.add_value_rules()

    def add_basic_rules(self):
        # Braces/Brackets - Light Gray
        format_braces = self.create_format("#AAAAAA")
        self.highlighting_rules.append((
            QRegularExpression(r"[\[\]{}]"),
            format_braces,
            0
        ))

        # All Strings - Green (keys and default strings)
        format_string = self.create_format("#00FF00")
        self.highlighting_rules.append((
            QRegularExpression(r'"[^"\\]*(\\.[^"\\]*)*"'),
            format_string,
            0
        ))


        """ # Colons - White
        format_colon = self.create_format("#FFFFFF")
        self.highlighting_rules.append((
            QRegularExpression(r":"),
            format_colon,
            0
        )) """

        # All Numbers - Light Brown (default numbers)
        format_number = self.create_format("#CDA869")
        self.highlighting_rules.append((
            QRegularExpression(r"\b\d+(?:\.\d+)?\b"),
            format_number,
            0
        ))

    def add_value_rules(self):
        # String Values - Light Brown
        format_value_string = self.create_format("#D2B48C")  # Light brown
        self.highlighting_rules.append((
            QRegularExpression(r'(:\s*)("[^"\\]*(\\.[^"\\]*)*")'),
            format_value_string,
            2  # Apply to captured string (group 2)
        ))

        # Number Values - Violet
        format_value_number = self.create_format("#EE82EE")  # Violet
        self.highlighting_rules.append((
            QRegularExpression(r'(:\s*)(-?\b\d+(?:\.\d+)?\b)'),
            format_value_number,
            2  # Apply to captured number (group 2)
        ))

    def create_format(self, color):
        format = QTextCharFormat()
        format.setForeground(QColor(color))
        return format

    def highlightBlock(self, text):
        for pattern, fmt, group in self.highlighting_rules:
            iterator = pattern.globalMatch(text)
            while iterator.hasNext():
                match = iterator.next()
                start = match.capturedStart(group)
                length = match.capturedLength(group)
                if start >= 0:
                    self.setFormat(start, length, fmt)

    def highlight(self):
        self.rehighlight()