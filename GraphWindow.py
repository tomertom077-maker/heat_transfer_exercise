from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QComboBox,
    QPushButton,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class GraphWindow(QWidget):                             # מחלקה שבונה את חלון הגרפים של הסימולציה

    def __init__(self, main_window=None):               # מקבלת גישה לחלון הראשי כדי שנוכל למשוך ממנו נתונים בהמשך
        super().__init__()
        self.main_window = main_window                  # שמירת הפניה לחלון הראשי בתוך משתנה של המחלקה
        self.setupUI()                                  # קריאה לפונקציה שבונה את כל הממשק הגרפי של החלון

    def setupUI(self):                                  # בניית התצורה הויזואלית של חלון הגרפים
        self.setWindowTitle('Graph Window')             # כותרת החלון כדי שלא יופיע השם python
        self.resize(650, 450)                           # הגדרת גודל התחלתי נוח לחלון הגרפים

        # עיצוב כללי של החלון, הרשימה הנפתחת והכפתורים באמצעות CSS
        self.setStyleSheet("""
            QWidget {
                background-color: #f4f6f9;
                font-family: Arial;
                font-size: 14px;
            }
            QComboBox {
                background-color: white;
                border: 1px solid #999999;
                border-radius: 4px;
                padding: 6px;
                min-height: 28px;
            }
            QPushButton {
                background-color: #d9dce0;
                border: 1px solid #888888;
                border-radius: 4px;
                padding: 10px;
                min-width: 140px;
            }
            QPushButton:hover {
                background-color: #c8ccd2;
            }
        """)

        main_layout = QHBoxLayout()                     # פריסה אופקית: בצד שמאל הגרף ובצד ימין הפקדים והכפתורים
        main_layout.setContentsMargins(15, 15, 15, 15)  # שוליים מסודרים מסביב לתוכן החלון
        main_layout.setSpacing(15)                      # מרווח בין אזור הגרף לבין עמודת הכפתורים

        # יצירת אזור השרטוט של matplotlib וחיבור שלו כפקד בתוך PySide6
        self.figure = Figure(facecolor='#f4f6f9')       # יצירת אובייקט הגרף עם רקע תואם לחלון
        self.canvas = FigureCanvas(self.figure)         # הפיכת הגרף לווידג'ט שאפשר לשים בחלון
        self.axes = self.figure.add_subplot(111)        # יצירת מערכת הצירים בתוך הגרף

        self.axes.set_facecolor('white')                # צבע רקע לבן בתוך אזור הגרף עצמו
        self.axes.set_xlabel('Time (s)')                # כותרת לציר האופקי (זמן בשניות)
        self.axes.set_ylabel('Temperature (°C)')        # כותרת לציר האנכי (טמפרטורה במעלות צלזיוס)
        self.axes.set_xlim(0, 1)                        # טווח התחלתי לציר X לפני שיש נתונים
        self.axes.set_ylim(0, 1)                        # טווח התחלתי לציר Y לפני שיש נתונים
        self.axes.spines['top'].set_visible(False)      # הסתרת המסגרת העליונה של הגרף למראה נקי כמו בדוגמה
        self.axes.spines['right'].set_visible(False)    # הסתרת המסגרת הימנית של הגרף למראה נקי כמו בדוגמה
        self.figure.tight_layout()                      # התאמת שולי הגרף כדי שכותרות הצירים לא ייחתכו

        main_layout.addWidget(self.canvas, stretch=3)   # הוספת הגרף לצד שמאל עם יחס רוחב גדול יותר

        # יצירת פריסה אנכית בצד ימין עבור רשימת הבחירה והכפתורים
        controls_layout = QVBoxLayout()                 # סידור הפקדים אחד מתחת לשני
        controls_layout.setSpacing(12)                  # מרווח אחיד בין הרשימה לכפתורים

        self.body_selector = QComboBox(self)            # רשימה נפתחת לבחירת הגוף שאותו נרצה לשרטט
        self.body_selector.addItems(['Body 1', 'Body 2'])  # הוספת שתי האפשרויות לבחירה: גוף 1 וגוף 2
        controls_layout.addWidget(self.body_selector)   # הוספת הרשימה הנפתחת לעמודת הפקדים

        self.draw_button = QPushButton('Draw', self)    # כפתור שרטוט הגרף (הלוגיקה שלו תתווסף בשלב 4)
        controls_layout.addWidget(self.draw_button)     # הוספת כפתור השרטוט לעמודה

        self.clear_button = QPushButton('Clear', self)  # כפתור ניקוי הגרף (הלוגיקה שלו תתווסף בשלב 4)
        controls_layout.addWidget(self.clear_button)    # הוספת כפתור הניקוי לעמודה

        self.export_csv_button = QPushButton('Export to CSV', self)  # כפתור ייצוא הנתונים לאקסל (יתחבר בשלב 4)
        controls_layout.addWidget(self.export_csv_button)            # הוספת כפתור הייצוא לעמודה

        controls_layout.addStretch()                    # דוחף את כל הכפתורים כלפי מעלה כמו בצילום המסך במטלה

        main_layout.addLayout(controls_layout, stretch=1)  # הוספת עמודת הכפתורים לצד ימין של החלון
        self.setLayout(main_layout)                     # החלת הפריסה הראשית על החלון


if __name__ == '__main__':                              # קוד הרצה לבדיקה ויזואלית של החלון לבדו
    app = QApplication()                                # יצירת האפליקציה
    window = GraphWindow()                              # יצירת חלון הגרפים בלי חלון ראשי לצורך בדיקה
    window.show()                                       # הצגת החלון על המסך
    app.exec()                                          # הרצת לולאת האירועים עד לסגירת החלון