from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QSlider,
    QDoubleSpinBox,
    QFrame,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
)
from PySide6.QtCore import Qt, QTimer
from Body import Body                                   # ייבוא המחלקה הפיזיקלית שבנינו בשלב 1
from About import AboutWindow                           # ייבוא חלון ה-About שבנינו בשלב 2
from GraphWindow import GraphWindow                     # ייבוא חלון הגרפים שבנינו בשלב 2


class HeatTransfer(QWidget):                            # המחלקה הראשית של חלון סימולציית מעבר החום

    def __init__(self):
        super().__init__()
        # יצירת משתנים עבור החלונות הנוספים של התוכנה
        self.about_window = AboutWindow()               # יצירת אובייקט חלון ה-About
        self.graph_window = GraphWindow(self)           # יצירת חלון הגרפים והעברת גישה לחלון הראשי

        # יצירת משתנים נוספים שנצטרך לטובת הסימולציה הפיזיקלית
        self.body1 = None                               # ישמור את האובייקט של הגוף השמאלי כשנתחיל סימולציה
        self.body2 = None                               # ישמור את האובייקט של הגוף הימני כשנתחיל סימולציה
        self.dt = 0.05                                  # צעד הזמן של כל חישוב בסימולציה בשניות (50 מילישניות)
        self.elapsed_time = 0.0                         # הזמן המצטבר שעבר מתחילת הניסוי הנוכחי בשניות

        # רשימות לשמירת היסטוריית הנתונים של הניסוי עבור שרטוט הגרפים וייצוא לאקסל
        self.time_history = []                          # רשימת זמני המדידה בשניות
        self.body1_temp_history = []                    # רשימת הטמפרטורות של גוף 1 לאורך הזמן
        self.body2_temp_history = []                    # רשימת הטמפרטורות של גוף 2 לאורך הזמן

        # אתחול הטיימר שמריץ את צעדי הסימולציה באופן רציף
        self.timer = QTimer(self)                       # יצירת טיימר של PySide6
        self.timer.setInterval(50)                      # הגדרת קצב ריצה של כל 50 מילישניות (תואם ל-dt = 0.05)
        self.timer.timeout.connect(self.timer_method)   # חיבור כל פעימה של הטיימר למתודת החישוב הפיזיקלי

        self.setupUI()                                  # קריאה למתודה שבונה את כל הרכיבים הגרפיים בחלון

    def setupUI(self):                                  # בניית התצורה הויזואלית של החלון הראשי
        self.setWindowTitle('Heat Transfer')            # כותרת החלון כדי שלא יופיע השם python
        self.resize(640, 460)                           # הגדרת גודל התחלתי נוח ומסודר לחלון

        # עיצוב כללי של החלון, הפקדים והסליידרים בצבעים ברורים ונקיים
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
            QLabel#tempDisplay {
                background-color: #e2e8f0;
                color: #111827;
                border: 1px solid #94a3b8;
                border-radius: 5px;
                padding: 5px 8px;
                min-width: 105px;
                min-height: 24px;
                font-size: 13px;
                font-weight: bold;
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
            QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
                width: 0px;
                border: none;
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
        self.left_slider.valueChanged.connect(self.left_temperature_changed)  # עדכון חי בזמן גרירת הסליידר השמאלי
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
        self.right_slider.valueChanged.connect(self.right_temperature_changed)  # עדכון חי בזמן גרירת הסליידר הימני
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
        self.left_temp_display = QLabel('200.0 °C', self)     # תצוגת טמפרטורה ב-QLabel כדי שלא יהיה ניתן להקליד בה
        self.left_temp_display.setObjectName('tempDisplay')   # חיבור לעיצוב האפור של תיבת הטמפרטורה ב-CSS
        self.left_temp_display.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)  # יישור הטקסט בתוך התווית

        self.left_mass_label = QLabel('Mass', self)     # כיתוב נלווה למסה של גוף 1
        self.left_mass_input = QDoubleSpinBox(self)     # פקד הזנת המסה של גוף 1
        self.left_mass_input.setRange(0.01, 10000.0)    # חסימת 0 או ערך שלילי למסה
        self.left_mass_input.setDecimals(2)             # שתי ספרות אחרי הנקודה
        self.left_mass_input.setValue(10.00)            # ערך ברירת מחדל של 10 ק"ג
        self.left_mass_input.setSuffix(' kg')           # הוספת יחידות קילוגרם בתוך הפקד

        self.left_heat_cap_label = QLabel('H. Cap.', self)  # כיתוב נלווה לקיבול החום של גוף 1
        self.left_heat_cap_input = QDoubleSpinBox(self)     # פקד הזנת קיבול החום של גוף 1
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
        self.start_stop_button.clicked.connect(self.start_stop_button_method)  # חיבור הלחיצה להפעלה ועצירה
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

        self.right_temp_display = QLabel('0.0 °C', self)      # תצוגת טמפרטורה ב-QLabel כדי שלא יהיה ניתן להקליד בה
        self.right_temp_display.setObjectName('tempDisplay')  # חיבור לעיצוב האפור של תיבת הטמפרטורה ב-CSS
        self.right_temp_display.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)  # יישור הטקסט בתוך התווית
        self.right_temp_label = QLabel('Temp.', self)   # כיתוב נלווה לטמפרטורה של גוף 2

        self.right_mass_input = QDoubleSpinBox(self)    # פקד הזנת המסה של גוף 2
        self.right_mass_input.setRange(0.01, 10000.0)   # חסימת 0 או ערך שלילי למסה
        self.right_mass_input.setDecimals(2)            # שתי ספרות אחרי הנקודה
        self.right_mass_input.setValue(10.00)           # ערך ברירת מחדל של 10 ק"ג
        self.right_mass_input.setSuffix(' kg')          # הוספת יחידות קילוגרם בתוך הפקד
        self.right_mass_label = QLabel('Mass', self)    # כיתוב נלווה למסה של גוף 2

        self.right_heat_cap_input = QDoubleSpinBox(self)    # פקד הזנת קיבול החום של גוף 2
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

    def update_body_color(self, body_box, temperature): # מתודת עזר שממירה טמפרטורה (0-200) לכל תחום האדום (0-255)
        red_value = int((temperature / 200.0) * 255)    # חישוב עוצמת הצבע האדום באופן יחסי לטמפרטורה
        red_value = max(0, min(255, red_value))         # שמירה שהערך יישאר תמיד בטווח התקני של RGB
        body_box.setStyleSheet(f'background-color: rgb({red_value}, 0, 0); border-radius: 6px;')

    def left_temperature_changed(self):                 # מתודה שמופעלת תוך כדי גרירת הסליידר השמאלי
        temp = self.left_slider.value()                 # קריאת הטמפרטורה הנוכחית מהסליידר השמאלי
        self.left_temp_display.setText(f'{temp:.1f} °C')  # עדכון תצוגת המספר בתיבת הטמפרטורה השמאלית
        self.update_body_color(self.left_body_box, temp)  # עדכון הצבע של הגוף השמאלי בהתאם לטמפרטורה
        if self.timer.isActive() and self.body1 is not None:  # אם מזיזים את הסליידר בזמן שהסימולציה רצה
            self.body1.temperature = float(temp)        # מעדכן גם את הטמפרטורה בתוך האובייקט של גוף 1

    def right_temperature_changed(self):                # מתודה שמופעלת תוך כדי גרירת הסליידר הימני
        temp = self.right_slider.value()                # קריאת הטמפרטורה הנוכחית מהסליידר הימני
        self.right_temp_display.setText(f'{temp:.1f} °C')  # עדכון תצוגת המספר בתיבת הטמפרטורה הימנית
        self.update_body_color(self.right_body_box, temp)  # עדכון הצבע של הגוף הימני בהתאם לטמפרטורה
        if self.timer.isActive() and self.body2 is not None:  # אם מזיזים את הסליידר בזמן שהסימולציה רצה
            self.body2.temperature = float(temp)        # מעדכן גם את הטמפרטורה בתוך האובייקט של גוף 2

    def start_stop_button_method(self):                 # מתודה שמפעילה או עוצרת את הסימולציה לפי מצב הכפתור
        if self.start_stop_button.isChecked():          # כשהכפתור לחוץ - מתחילים סימולציה חדשה
            self.start_stop_button.setText('Stop')      # שינוי הכיתוב על הכפתור כדי שיהיה ברור שניתן לעצור

            # קריאת כל הנתונים הנוכחיים מהמסך עבור שני הגופים
            left_mass = self.left_mass_input.value()
            left_heat_cap = self.left_heat_cap_input.value()
            left_temp = float(self.left_temp_display.text().split()[0])

            right_mass = self.right_mass_input.value()
            right_heat_cap = self.right_heat_cap_input.value()
            right_temp = float(self.right_temp_display.text().split()[0])

            # יצירת אובייקטים חדשים של המחלקה Body עם הנתונים שהוזנו במסך
            self.body1 = Body(left_mass, left_heat_cap, left_temp)
            self.body2 = Body(right_mass, right_heat_cap, right_temp)

            # אתחול הזמן ורשימות הנתונים בתחילת כל ניסוי חדש כדי שלא יישארו נתונים מניסוי קודם
            self.elapsed_time = 0.0
            self.time_history = [0.0]                   # שמירת נקודת ההתחלה בזמן 0
            self.body1_temp_history = [left_temp]       # שמירת הטמפרטורה ההתחלתית של גוף 1
            self.body2_temp_history = [right_temp]      # שמירת הטמפרטורה ההתחלתית של גוף 2

            self.timer.start()                          # הפעלת הטיימר שמתחיל להריץ את הסימולציה
        else:                                           # כשהכפתור משוחרר - עוצרים את הסימולציה
            self.timer.stop()                           # עצירת הטיימר
            self.start_stop_button.setText('Start')     # החזרת הכיתוב על הכפתור למצב התחלה

    def timer_method(self):                             # מתודה שרצה בכל פעימת טיימר ומבצעת צעד פיזיקלי אחד
        sigma = self.conductivity_input.value()         # קריאת ערך המוליכות הנוכחי מהמסך
        t1 = self.body1.temperature                     # הטמפרטורה הנוכחית של גוף 1
        t2 = self.body2.temperature                     # הטמפרטורה הנוכחית של גוף 2

        # שלב 1 בפיזיקה: חישוב קצב מעבר החום (I1 ו-I2) וכמות החום שעוברת בצעד הזמן (Q1 ו-Q2)
        heat_flow_1 = sigma * (t2 - t1)                 # I1 = sigma * (T2 - T1)
        heat_flow_2 = sigma * (t1 - t2)                 # I2 = sigma * (T1 - T2)
        delta_q1 = heat_flow_1 * self.dt                # dQ1 = I1 * dt
        delta_q2 = heat_flow_2 * self.dt                # dQ2 = I2 * dt

        # שלב 2 בפיזיקה: הוספת החום לגופים דרך מתודת add_heat וקבלת הטמפרטורות החדשות
        new_t1 = self.body1.add_heat(delta_q1)
        new_t2 = self.body2.add_heat(delta_q2)

        # שלב 3: איסוף הנתונים החדשים לרשימות ההיסטוריה בעזרת append
        self.elapsed_time = self.elapsed_time + self.dt         # קידום הזמן המצטבר של הניסוי
        self.time_history.append(self.elapsed_time)             # הוספת הזמן הנוכחי לרשימת הזמנים
        self.body1_temp_history.append(new_t1)                  # הוספת הטמפרטורה החדשה של גוף 1
        self.body2_temp_history.append(new_t2)                  # הוספת הטמפרטורה החדשה של גוף 2

        # שלב 4: עדכון הממשק הגרפי (מספרים, סליידרים וצבעים) עבור שני הגופים
        self.left_temp_display.setText(f'{new_t1:.1f} °C')     # עדכון הטמפרטורה המדויקת של גוף 1
        self.right_temp_display.setText(f'{new_t2:.1f} °C')    # עדכון הטמפרטורה המדויקת של גוף 2

        # עדכון מיקום הסליידרים בלי להפעיל שוב את אירוע הגרירה כדי שלא תאבד ספרה עשרונית
        self.left_slider.blockSignals(True)
        self.left_slider.setValue(max(0, min(200, round(new_t1))))
        self.left_slider.blockSignals(False)

        self.right_slider.blockSignals(True)
        self.right_slider.setValue(max(0, min(200, round(new_t2))))
        self.right_slider.blockSignals(False)

        self.update_body_color(self.left_body_box, new_t1)     # עדכון צבע הגוף השמאלי לטמפרטורה החדשה
        self.update_body_color(self.right_body_box, new_t2)    # עדכון צבע הגוף הימני לטמפרטורה החדשה

    def open_graph_window(self):                        # מתודה שפותחת ומציגה את חלון הגרפים
        self.graph_window.show()                        # הצגת חלון הגרפים על המסך

    def open_about_window(self):                        # מתודה שפותחת ומציגה את חלון ה-About
        self.about_window.show()                        # הצגת חלון ה-About על המסך


if __name__ == '__main__':                              # קוד הרצה ראשי של התוכנה
    app = QApplication()                                # יצירת האפליקציה
    app.setStyle('Fusion')                              # עיצוב אחיד לכל מערכות ההפעלה
    try:
        app.styleHints().setColorScheme(Qt.ColorScheme.Light)  # כפיית עיצוב בהיר כדי שמצב כהה ב-Windows לא יפריע
    except AttributeError:
        pass
    window = HeatTransfer()                             # יצירת החלון הראשי של סימולציית מעבר החום
    window.show()                                       # הצגת החלון הראשי על המסך
    app.exec()                                          # הפעלת לולאת האירועים עד לסגירת התוכנה