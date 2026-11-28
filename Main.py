from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QSlider,
    QDoubleSpinBox,
    QAbstractSpinBox,
    QFrame,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
)
from PySide6.QtCore import Qt
from About import AboutWindow                           # ייבוא חלון ה-About שבנינו קודם
from GraphWindow import GraphWindow                     # ייבוא חלון הגרפים שבנינו קודם


class HeatTransfer(QWidget):                            # המחלקה הראשית של חלון סימולציית מעבר החום

    def __init__(self):
        super().__init__()
        # יצירת משתנים עבור החלונות הנוספים של התוכנה
        self.about_window = AboutWindow()               # יצירת אובייקט חלון ה-About
        self.graph_window = GraphWindow(self)           # יצירת חלון הגרפים והעברת גישה לחלון הראשי

        self.setupUI()                                  # קריאה למתודה שבונה את כל הרכיבים הגרפיים בחלון

    def setupUI(self):                                  # בניית התצורה הויזואלית של החלון הראשי
        self.setWindowTitle('Heat Transfer')            # כותרת החלון כדי שלא יופיע השם python
        self.resize(640, 460)                           # הגדרת גודל התחלתי נוח ומסודר לחלון

        # עיצוב כללי של החלון, הפקדים והסליידרים עם צבע טקסט כהה במפורש כדי שיראה טוב גם במצב כהה ב-Windows
        self.setStyleSheet("""
            QWidget {
                background-color: #f4f6f9;
                color: #1f2937;
                font-family: Arial;
                font-size: 13px;
            }
            QLabel {
                color: #1f2937;
                font-weight: bold;
                background-color: transparent;
            }
            QDoubleSpinBox {
                background-color: #ffffff;
                color: #111827;
                border: 1px solid #9ca3af;
                border-radius: 5px;
                padding: 5px 8px;
                min-width: 105px;
                min-height: 24px;
                font-size: 13px;
            }
            QDoubleSpinBox:focus {
                border: 2px solid #2563eb;
            }
            QDoubleSpinBox#tempDisplay {
                background-color: #e2e8f0;
                color: #111827;
                border: 1px solid #94a3b8;
                font-weight: bold;
            }
            QPushButton {
                background-color: #e2e8f0;
                color: #1f2937;
                border: 1px solid #94a3b8;
                border-radius: 5px;
                padding: 8px 16px;
                min-width: 120px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #cbd5e1;
            }
            QPushButton#startButton {
                color: #15803d;
                font-size: 15px;
            }
            QPushButton#startButton:checked {
                background-color: #fee2e2;
                color: #b91c1c;
                border: 1px solid #dc2626;
            }
            QSlider::groove:vertical {
                background: #cbd5e1;
                width: 6px;
                border-radius: 3px;
            }
            QSlider::add-page:vertical {
                background: #3b82f6;
                border-radius: 3px;
            }
            QSlider::sub-page:vertical {
                background: #cbd5e1;
                border-radius: 3px;
            }
            QSlider::handle:vertical {
                background: #ffffff;
                border: 2px solid #2563eb;
                height: 14px;
                width: 14px;
                margin: 0 -6px;
                border-radius: 9px;
            }
        """)

        main_layout = QVBoxLayout()                     # פריסה אנכית ראשית: למעלה הגופים ולמטה הנתונים והכפתורים
        main_layout.setContentsMargins(28, 25, 28, 25)  # שוליים נקיים מסביב לכל התוכן בחלון
        main_layout.setSpacing(22)                      # מרווח בין החלק העליון לחלק התחתון

        # ==================== חלק עליון: סליידרים, שני הגופים והגשר המוליך ====================
        top_layout = QHBoxLayout()                      # פריסה אופקית שמסדרת את הסליידרים והגופים משמאל לימין
        top_layout.setSpacing(0)                        # ביטול מרווחים אוטומטיים כדי שהגשר האפור יתחבר לגופים

        # סליידר שמאלי לשליטה בטמפרטורה של גוף 1
        self.left_slider = QSlider(Qt.Vertical, self)   # סליידר אנכי בצד שמאל
        self.left_slider.setRange(0, 200)               # הגבלת הטמפרטורה לטווח של 0 עד 200 מעלות
        self.left_slider.setValue(200)                  # ערך התחלתי של 200 מעלות כמו בדוגמה במטלה
        self.left_slider.setFixedHeight(200)            # גובה זהה לגובה של הגוף השמאלי
        top_layout.addWidget(self.left_slider)          # הוספת הסליידר השמאלי לשורה העליונה
        top_layout.addSpacing(20)                       # רווח קטן בין הסליידר לבין הגוף עצמו

        # המלבן שמייצג ויזואלית את גוף 1 (מתחיל באדום מלא כי הטמפרטורה 200)
        self.left_body_box = QFrame(self)               # מסגרת מלבנית שמייצגת את הגוף השמאלי
        self.left_body_box.setFixedSize(115, 200)       # גודל קבוע וברור לגוף השמאלי
        self.left_body_box.setStyleSheet('background-color: rgb(255, 0, 0); border-radius: 6px;')
        top_layout.addWidget(self.left_body_box)        # הוספת הגוף השמאלי לשורה העליונה

        # עמודה מרכזית: שדה מוליכות החום והגשר האפור שמחבר בין שני הגופים
        middle_connector_layout = QVBoxLayout()         # פריסה אנכית לשדה המוליכות ולגשר מתחתיו
        middle_connector_layout.setContentsMargins(0, 0, 0, 0)
        middle_connector_layout.setSpacing(8)           # מרווח קטן בין התווית, התיבה והגשר

        middle_connector_layout.addStretch(1)           # דוחף את החלק האמצעי למרכז הגובה

        self.conductivity_label = QLabel('Conductivity', self)  # כיתוב נלווה מעל תיבת המוליכות
        self.conductivity_label.setAlignment(Qt.AlignCenter)    # מרכוז הכיתוב מעל התיבה
        middle_connector_layout.addWidget(self.conductivity_label)

        # תיבה להזנת מוליכות החום בין הגופים
        self.conductivity_input = QDoubleSpinBox(self)  # פקד מספרי עשרוני עבור מוליכות החום
        self.conductivity_input.setButtonSymbols(QAbstractSpinBox.NoButtons)  # הסתרת חיצים למראה נקי כמו בדוגמה
        self.conductivity_input.setAlignment(Qt.AlignCenter)    # מרכוז המספר והיחידות בתוך התיבה
        self.conductivity_input.setFixedWidth(130)      # רוחב קבוע ונקי כדי שלא יימתח על כל האמצע
        self.conductivity_input.setRange(0.01, 1000.0)  # חסימת ערך של 0 או שלילי כדי למנוע נתון לא הגיוני
        self.conductivity_input.setDecimals(2)          # הצגת שתי ספרות אחרי הנקודה
        self.conductivity_input.setSingleStep(0.1)      # צעד שינוי נוח
        self.conductivity_input.setValue(1.00)          # ערך ברירת מחדל של 1.00 כמו במטלה
        self.conductivity_input.setSuffix(' J/s°C')     # הוספת יחידות המידה בתוך הפקד

        # מרכוז תיבת המוליכות מעל הגשר האפור
        cond_box_layout = QHBoxLayout()
        cond_box_layout.addStretch()
        cond_box_layout.addWidget(self.conductivity_input)
        cond_box_layout.addStretch()
        middle_connector_layout.addLayout(cond_box_layout)

        middle_connector_layout.addSpacing(8)           # מרווח קטן בין תיבת המוליכות לגשר האפור

        # הגשר האפור שמחבר פיזית בין שני הגופים
        self.connector_bar = QFrame(self)               # פס אפור שמייצג את החיבור התרמי בין הגופים
        self.connector_bar.setFixedHeight(30)           # עובי הפס המחבר
        self.connector_bar.setMinimumWidth(160)         # רוחב מינימלי בין שני הגופים
        self.connector_bar.setStyleSheet('background-color: #9ca3af;')
        middle_connector_layout.addWidget(self.connector_bar)

        middle_connector_layout.addStretch(2)           # יישור הגשר לאמצע הגופים כמו בדוגמה
        top_layout.addLayout(middle_connector_layout)   # הוספת העמודה האמצעית לשורה העליונה

        # המלבן שמייצג ויזואלית את גוף 2 (מתחיל בשחור כי הטמפרטורה 0)
        self.right_body_box = QFrame(self)              # מסגרת מלבנית שמייצגת את הגוף הימני
        self.right_body_box.setFixedSize(115, 200)      # גודל זהה לגוף השמאלי
        self.right_body_box.setStyleSheet('background-color: rgb(0, 0, 0); border-radius: 6px;')
        top_layout.addWidget(self.right_body_box)       # הוספת הגוף הימני לשורה העליונה
        top_layout.addSpacing(20)                       # רווח קטן בין הגוף הימני לסליידר הימני

        # סליידר ימני לשליטה בטמפרטורה של גוף 2
        self.right_slider = QSlider(Qt.Vertical, self)  # סליידר אנכי בצד ימין
        self.right_slider.setRange(0, 200)              # הגבלת הטמפרטורה לטווח 0 עד 200 מעלות
        self.right_slider.setValue(0)                   # ערך התחלתי של 0 מעלות כמו בדוגמה במטלה
        self.right_slider.setFixedHeight(200)           # גובה זהה לגוף הימני
        top_layout.addWidget(self.right_slider)         # הוספת הסליידר הימני לשורה העליונה

        main_layout.addLayout(top_layout)               # הוספת כל החלק העליון לחלון הראשי

        # ==================== חלק תחתון: נתוני גוף 1, כפתורי שליטה ונתוני גוף 2 ====================
        bottom_layout = QHBoxLayout()                   # פריסה אופקית ל-3 אזורים: גוף 1, כפתורים, גוף 2
        bottom_layout.setSpacing(22)                    # מרווח אחיד בין שלושת האזורים

        # ----- אזור הזנת נתונים עבור גוף 1 (שמאל) -----
        left_inputs_layout = QGridLayout()              # טבלה מסודרת של כיתובים ופקדים לגוף השמאלי
        left_inputs_layout.setVerticalSpacing(10)       # רווח אנכי בין השורות
        left_inputs_layout.setHorizontalSpacing(10)     # רווח בין הכיתוב לתיבה

        self.left_temp_label = QLabel('Temp.', self)    # כיתוב נלווה לטמפרטורה של גוף 1
        self.left_temp_display = QDoubleSpinBox(self)   # תצוגת הטמפרטורה של גוף 1 במצב קריאה בלבד
        self.left_temp_display.setObjectName('tempDisplay')   # חיבור לעיצוב האפור הכהה והברור ב-CSS
        self.left_temp_display.setReadOnly(True)        # חסימת עריכה ידנית כדי שהשינוי יתבצע רק מהסליידר
        self.left_temp_display.setButtonSymbols(QAbstractSpinBox.NoButtons)  # הסתרת חיצי מעלה/מטה
        self.left_temp_display.setRange(0.0, 200.0)     # טווח תקין של 0 עד 200 מעלות
        self.left_temp_display.setDecimals(1)           # ספרה אחת אחרי הנקודה כמו בצילום המסך
        self.left_temp_display.setValue(200.0)          # ערך התחלתי תואם לסליידר השמאלי
        self.left_temp_display.setSuffix(' °C')         # הוספת יחידות מעלות צלזיוס בתוך הפקד

        self.left_mass_label = QLabel('Mass', self)     # כיתוב נלווה למסה של גוף 1
        self.left_mass_input = QDoubleSpinBox(self)     # פקד הזנת המסה של גוף 1
        self.left_mass_input.setButtonSymbols(QAbstractSpinBox.NoButtons)  # הסתרת חיצים למראה נקי
        self.left_mass_input.setRange(0.01, 10000.0)    # חסימת 0 או ערך שלילי למסה
        self.left_mass_input.setDecimals(2)             # שתי ספרות אחרי הנקודה
        self.left_mass_input.setValue(10.00)            # ערך ברירת מחדל של 10 ק"ג
        self.left_mass_input.setSuffix(' kg')           # הוספת יחידות קילוגרם בתוך הפקד

        self.left_heat_cap_label = QLabel('H. Cap.', self)  # כיתוב נלווה לקיבול החום של גוף 1
        self.left_heat_cap_input = QDoubleSpinBox(self)     # פקד הזנת קיבול החום של גוף 1
        self.left_heat_cap_input.setButtonSymbols(QAbstractSpinBox.NoButtons)  # הסתרת חיצים למראה נקי
        self.left_heat_cap_input.setRange(0.01, 10000.0)    # חסימת 0 או ערך שלילי לקיבול חום
        self.left_heat_cap_input.setDecimals(2)             # שתי ספרות אחרי הנקודה
        self.left_heat_cap_input.setSingleStep(0.1)         # צעד שינוי נוח
        self.left_heat_cap_input.setValue(0.40)             # ערך ברירת מחדל של 0.40
        self.left_heat_cap_input.setSuffix(' J/kg°C')       # הוספת יחידות קיבול חום בתוך הפקד

        # מיקום הכיתובים והפקדים של גוף 1 בטבלה השמאלית
        left_inputs_layout.addWidget(self.left_temp_label, 0, 0)
        left_inputs_layout.addWidget(self.left_temp_display, 0, 1)
        left_inputs_layout.addWidget(self.left_mass_label, 1, 0)
        left_inputs_layout.addWidget(self.left_mass_input, 1, 1)
        left_inputs_layout.addWidget(self.left_heat_cap_label, 2, 0)
        left_inputs_layout.addWidget(self.left_heat_cap_input, 2, 1)
        bottom_layout.addLayout(left_inputs_layout)

        # ----- אזור כפתורי השליטה במרכז -----
        center_buttons_layout = QVBoxLayout()           # סידור הכפתורים אחד מתחת לשני באמצע
        center_buttons_layout.setSpacing(10)            # מרווח אחיד בין הכפתורים

        self.start_stop_button = QPushButton('Start', self)  # כפתור הפעלה ועצירה של הסימולציה
        self.start_stop_button.setObjectName('startButton')  # חיבור לעיצוב המיוחד של כפתור ההפעלה ב-CSS
        self.start_stop_button.setCheckable(True)       # הגדרת הכפתור כדו-מצבי (Toggle) לפי דרישות המטלה
        center_buttons_layout.addWidget(self.start_stop_button)

        self.graphs_button = QPushButton('Graphs', self)     # כפתור לפתיחת חלון הגרפים
        self.graphs_button.clicked.connect(self.open_graph_window)  # חיבור הלחיצה לפתיחת חלון הגרפים
        center_buttons_layout.addWidget(self.graphs_button)

        self.about_button = QPushButton('About', self)       # כפתור לפתיחת חלון ה-About
        self.about_button.clicked.connect(self.open_about_window)   # חיבור הלחיצה לפתיחת חלון ה-About
        center_buttons_layout.addWidget(self.about_button)

        bottom_layout.addLayout(center_buttons_layout)

        # ----- אזור הזנת נתונים עבור גוף 2 (ימין) -----
        right_inputs_layout = QGridLayout()             # טבלה מסודרת של פקדים וכיתובים לגוף הימני
        right_inputs_layout.setVerticalSpacing(10)      # רווח אנכי בין השורות
        right_inputs_layout.setHorizontalSpacing(10)    # רווח בין התיבה לכיתוב

        self.right_temp_display = QDoubleSpinBox(self)  # תצוגת הטמפרטורה של גוף 2 במצב קריאה בלבד
        self.right_temp_display.setObjectName('tempDisplay')  # חיבור לעיצוב האפור הכהה והברור ב-CSS
        self.right_temp_display.setReadOnly(True)       # חסימת עריכה ידנית כדי שהשינוי יתבצע רק מהסליידר
        self.right_temp_display.setButtonSymbols(QAbstractSpinBox.NoButtons)  # הסתרת חיצי מעלה/מטה
        self.right_temp_display.setRange(0.0, 200.0)    # טווח תקין של 0 עד 200 מעלות
        self.right_temp_display.setDecimals(1)          # ספרה אחת אחרי הנקודה
        self.right_temp_display.setValue(0.0)           # ערך התחלתי תואם לסליידר הימני
        self.right_temp_display.setSuffix(' °C')        # הוספת יחידות מעלות צלזיוס בתוך הפקד
        self.right_temp_label = QLabel('Temp.', self)   # כיתוב נלווה לטמפרטורה של גוף 2

        self.right_mass_input = QDoubleSpinBox(self)    # פקד הזנת המסה של גוף 2
        self.right_mass_input.setButtonSymbols(QAbstractSpinBox.NoButtons)  # הסתרת חיצים למראה נקי
        self.right_mass_input.setRange(0.01, 10000.0)   # חסימת 0 או ערך שלילי למסה
        self.right_mass_input.setDecimals(2)            # שתי ספרות אחרי הנקודה
        self.right_mass_input.setValue(10.00)           # ערך ברירת מחדל של 10 ק"ג
        self.right_mass_input.setSuffix(' kg')          # הוספת יחידות קילוגרם בתוך הפקד
        self.right_mass_label = QLabel('Mass', self)    # כיתוב נלווה למסה של גוף 2

        self.right_heat_cap_input = QDoubleSpinBox(self)    # פקד הזנת קיבול החום של גוף 2
        self.right_heat_cap_input.setButtonSymbols(QAbstractSpinBox.NoButtons)  # הסתרת חיצים למראה נקי
        self.right_heat_cap_input.setRange(0.01, 10000.0)   # חסימת 0 או ערך שלילי לקיבול חום
        self.right_heat_cap_input.setDecimals(2)            # שתי ספרות אחרי הנקודה
        self.right_heat_cap_input.setSingleStep(0.1)        # צעד שינוי נוח
        self.right_heat_cap_input.setValue(0.40)            # ערך ברירת מחדל של 0.40
        self.right_heat_cap_input.setSuffix(' J/kg°C')      # הוספת יחידות קיבול חום בתוך הפקד
        self.right_heat_cap_label = QLabel('H. Cap.', self) # כיתוב נלווה לקיבול החום של גוף 2

        # מיקום הפקדים והכיתובים של גוף 2 בצורה סימטרית לטבלה השמאלית
        right_inputs_layout.addWidget(self.right_temp_display, 0, 0)
        right_inputs_layout.addWidget(self.right_temp_label, 0, 1)
        right_inputs_layout.addWidget(self.right_mass_input, 1, 0)
        right_inputs_layout.addWidget(self.right_mass_label, 1, 1)
        right_inputs_layout.addWidget(self.right_heat_cap_input, 2, 0)
        right_inputs_layout.addWidget(self.right_heat_cap_label, 2, 1)
        bottom_layout.addLayout(right_inputs_layout)

        main_layout.addLayout(bottom_layout)            # הוספת החלק התחתון לחלון הראשי
        self.setLayout(main_layout)                     # החלת הפריסה הראשית על החלון

    def open_graph_window(self):                        # מתודה שפותחת ומציגה את חלון הגרפים
        self.graph_window.show()                        # הצגת חלון הגרפים על המסך

    def open_about_window(self):                        # מתודה שפותחת ומציגה את חלון ה-About
        self.about_window.show()                        # הצגת חלון ה-About על המסך


if __name__ == '__main__':                              # קוד הרצה ראשי של התוכנה
    app = QApplication()                                # יצירת האפליקציה
    window = HeatTransfer()                             # יצירת החלון הראשי של סימולציית מעבר החום
    window.show()                                       # הצגת החלון הראשי על המסך
    app.exec()                                          # הפעלת לולאת האירועים עד לסגירת התוכנה