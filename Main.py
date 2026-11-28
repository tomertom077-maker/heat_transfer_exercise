from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QSlider,
    QDoubleSpinBox,
    QComboBox,
    QCheckBox,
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

        # מילון חומרים מוכנים לבחירה מהירה (בסקאלה של ערך ברירת המחדל 0.40 במטלה)
        self.materials = {
            'Custom': None,                             # מצב הזנה ידנית של המשתמש
            'Lead': 0.13,                               # עופרת - מתחממת ומתקררת מהר מאוד
            'Copper': 0.39,                             # נחושת - קרוב מאוד לערך ברירת המחדל
            'Iron': 0.45,                               # ברזל
            'Glass': 0.84,                              # זכוכית
            'Aluminum': 0.90,                           # אלומיניום
            'Water': 4.18,                              # מים - קיבול חום גבוה מאוד
        }

        # יצירת משתנים נוספים שנצטרך לטובת הסימולציה הפיזיקלית והאנימציה
        self.body1 = None                               # ישמור את האובייקט של הגוף השמאלי כשנתחיל סימולציה
        self.body2 = None                               # ישמור את האובייקט של הגוף הימני כשנתחיל סימולציה
        self.dt = 0.05                                  # צעד הזמן של כל חישוב בסימולציה בשניות (50 מילישניות)
        self.elapsed_time = 0.0                         # הזמן המצטבר שעבר מתחילת הניסוי הנוכחי בשניות
        self.tick_count = 0                             # מונה פעימות לצורך אנימציית חצי זרימת החום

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
        self.resize(700, 560)                           # הגדלה קלה של החלון כדי שכל פקדי הבונוסים יישבו מרווח

        # עיצוב מושקע של החלון עם רקע גרדיאנט עדין, כפתורים ופקדים ברורים
        self.setStyleSheet("""
            QWidget#mainWindow {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #f8fafc, stop: 1 #e2e8f0
                );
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
                min-width: 110px;
                min-height: 24px;
                font-size: 13px;
                font-weight: bold;
            }
            QLabel#statusLabel {
                background-color: #ffffff;
                color: #1e3a5f;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
                font-weight: bold;
            }
            QDoubleSpinBox {
                background-color: #ffffff;
                color: #111827;
                border: 1px solid #9ca3af;
                border-radius: 5px;
                padding: 4px 8px;
                min-width: 110px;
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
            QComboBox {
                background-color: #ffffff;
                color: #111827;
                border: 1px solid #9ca3af;
                border-radius: 5px;
                padding: 4px 8px;
                min-width: 110px;
                min-height: 24px;
                font-size: 13px;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                color: #111827;
                selection-background-color: #2563eb;
                selection-color: #ffffff;
            }
            QCheckBox {
                color: #1f2937;
                font-weight: bold;
                font-size: 12px;
                spacing: 6px;
                background-color: transparent;
            }
            QPushButton {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #f1f5f9, stop: 1 #cbd5e1
                );
                color: #1f2937;
                border: 1px solid #94a3b8;
                border-radius: 6px;
                padding: 8px 16px;
                min-width: 130px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #e2e8f0, stop: 1 #94a3b8
                );
            }
            QPushButton#startButton {
                color: #15803d;
                font-size: 15px;
            }
            QPushButton#startButton:checked {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #fee2e2, stop: 1 #fecaca
                );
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
        self.setObjectName('mainWindow')                # חיבור החלון הראשי לעיצוב הרקע הגרדיאנטי

        main_layout = QVBoxLayout()                     # פריסה אנכית ראשית: למעלה הגופים, באמצע הנתונים, למטה סטטוס
        main_layout.setContentsMargins(26, 22, 26, 18)  # שוליים נקיים מסביב לכל התוכן בחלון
        main_layout.setSpacing(18)                      # מרווח אחיד בין האזורים

        # ==================== חלק עליון: סליידרים, שני הגופים והגשר המוליך ====================
        top_layout = QHBoxLayout()                      # פריסה אופקית שמסדרת את הסליידרים והגופים משמאל לימין
        top_layout.setSpacing(0)                        # ביטול מרווחים אוטומטיים כדי שהגשר יתחבר לגופים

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
        self.left_body_box.setFixedSize(120, 200)       # גודל קבוע וברור לגוף השמאלי
        self.left_body_box.setStyleSheet('background-color: rgb(255, 0, 0); border-radius: 8px; border: 2px solid #475569;')
        top_layout.addWidget(self.left_body_box)        # הוספת הגוף השמאלי לשורה העליונה

        # עמודה מרכזית: שדה מוליכות החום והגשר הצבעוני עם אנימציית זרימת החום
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
        self.conductivity_input.setFixedWidth(135)      # רוחב קבוע ונקי כדי שלא יימתח על כל האמצע
        self.conductivity_input.setRange(0.01, 1000.0)  # חסימת ערך של 0 או שלילי כדי למנוע נתון לא הגיוני
        self.conductivity_input.setDecimals(2)          # הצגת שתי ספרות אחרי הנקודה
        self.conductivity_input.setSingleStep(0.1)      # צעד שינוי נוח
        self.conductivity_input.setValue(1.00)          # ערך ברירת מחדל של 1.00 כמו במטלה
        self.conductivity_input.setSuffix(' J/s°C')     # הוספת יחידות המידה בתוך הפקד

        # מרכוז תיבת המוליכות מעל הגשר
        cond_box_layout = QHBoxLayout()
        cond_box_layout.addStretch()
        cond_box_layout.addWidget(self.conductivity_input)
        cond_box_layout.addStretch()
        middle_connector_layout.addLayout(cond_box_layout)

        middle_connector_layout.addSpacing(8)           # מרווח קטן בין תיבת המוליכות לגשר

        # הגשר המחבר בין הגופים עם גרדיאנט חי וחיצי אנימציה לכיוון זרימת החום (בונוס גרפי)
        self.connector_bar = QLabel('', self)           # שימוש ב-QLabel כדי שנוכל להציג גם חצים מונפשים עליו
        self.connector_bar.setFixedHeight(32)           # עובי הגשר המחבר
        self.connector_bar.setMinimumWidth(175)         # רוחב מינימלי בין שני הגופים
        self.connector_bar.setAlignment(Qt.AlignCenter) # מרכוז חיצי זרימת החום בתוך הגשר
        middle_connector_layout.addWidget(self.connector_bar)

        middle_connector_layout.addStretch(2)           # יישור הגשר לאמצע הגופים כמו בדוגמה
        top_layout.addLayout(middle_connector_layout)   # הוספת העמודה האמצעית לשורה העליונה

        # המלבן שמייצג ויזואלית את גוף 2 (מתחיל בשחור כי הטמפרטורה 0)
        self.right_body_box = QFrame(self)              # מסגרת מלבנית שמייצגת את הגוף הימני
        self.right_body_box.setFixedSize(120, 200)      # גודל זהה לגוף השמאלי
        self.right_body_box.setStyleSheet('background-color: rgb(0, 0, 0); border-radius: 8px; border: 2px solid #475569;')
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
        bottom_layout.setSpacing(20)                    # מרווח אחיד בין שלושת האזורים

        # ----- אזור הזנת נתונים עבור גוף 1 (שמאל) -----
        left_inputs_layout = QGridLayout()              # טבלה מסודרת של כיתובים ופקדים לגוף השמאלי
        left_inputs_layout.setVerticalSpacing(8)        # רווח אנכי בין השורות
        left_inputs_layout.setHorizontalSpacing(10)     # רווח בין הכיתוב לתיבה

        self.left_temp_label = QLabel('Temp.', self)    # כיתוב נלווה לטמפרטורה של גוף 1
        self.left_temp_display = QLabel('200.0 °C', self)     # תצוגת טמפרטורה ב-QLabel כדי שלא יהיה ניתן להקליד בה
        self.left_temp_display.setObjectName('tempDisplay')   # חיבור לעיצוב האפור של תיבת הטמפרטורה ב-CSS
        self.left_temp_display.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)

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
        self.left_heat_cap_input.valueChanged.connect(self.left_manual_heat_cap_changed)

        # בונוס חוויית משתמש: בחירת סוג חומר מוכן עבור גוף 1
        self.left_material_label = QLabel('Material', self)
        self.left_material_combo = QComboBox(self)      # רשימה נפתחת לבחירת חומר לגוף 1
        self.left_material_combo.addItems(list(self.materials.keys()))
        self.left_material_combo.currentTextChanged.connect(self.left_material_changed)

        # בונוס פיזיקלי: גוף חימום בהספק Watt עבור גוף 1
        self.left_heater_label = QLabel('Heater', self)
        self.left_heater_input = QDoubleSpinBox(self)   # פקד הזנת הספק גוף החימום של גוף 1
        self.left_heater_input.setRange(0.0, 500.0)     # 0 משמעותו גוף חימום כבוי
        self.left_heater_input.setDecimals(1)           # ספרה אחת אחרי הנקודה
        self.left_heater_input.setSingleStep(5.0)       # צעד נוח של 5 וואט
        self.left_heater_input.setValue(0.0)            # ברירת מחדל כבוי (0 וואט)
        self.left_heater_input.setSuffix(' W')          # הוספת יחידות וואט בתוך הפקד

        # מיקום כל הפקדים של גוף 1 בטבלה השמאלית
        left_inputs_layout.addWidget(self.left_temp_label, 0, 0)
        left_inputs_layout.addWidget(self.left_temp_display, 0, 1)
        left_inputs_layout.addWidget(self.left_mass_label, 1, 0)
        left_inputs_layout.addWidget(self.left_mass_input, 1, 1)
        left_inputs_layout.addWidget(self.left_heat_cap_label, 2, 0)
        left_inputs_layout.addWidget(self.left_heat_cap_input, 2, 1)
        left_inputs_layout.addWidget(self.left_material_label, 3, 0)
        left_inputs_layout.addWidget(self.left_material_combo, 3, 1)
        left_inputs_layout.addWidget(self.left_heater_label, 4, 0)
        left_inputs_layout.addWidget(self.left_heater_input, 4, 1)
        bottom_layout.addLayout(left_inputs_layout)

        # ----- אזור כפתורי השליטה והאוטומציה במרכז -----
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

        # בונוס אוטומציה: תיבת סימון לעצירה אוטומטית כשהטמפרטורות משתוות
        self.auto_stop_checkbox = QCheckBox('Auto-stop\nwhen equalized', self)
        self.auto_stop_checkbox.setChecked(True)        # מופעל כברירת מחדל וניתן לביטול בלחיצה
        center_buttons_layout.addWidget(self.auto_stop_checkbox, alignment=Qt.AlignCenter)

        center_buttons_layout.addStretch()
        bottom_layout.addLayout(center_buttons_layout)

        # ----- אזור הזנת נתונים עבור גוף 2 (ימין) -----
        right_inputs_layout = QGridLayout()             # טבלה מסודרת של פקדים וכיתובים לגוף הימני
        right_inputs_layout.setVerticalSpacing(8)       # רווח אנכי בין השורות
        right_inputs_layout.setHorizontalSpacing(10)    # רווח בין התיבה לכיתוב

        self.right_temp_display = QLabel('0.0 °C', self)      # תצוגת טמפרטורה ב-QLabel כדי שלא יהיה ניתן להקליד בה
        self.right_temp_display.setObjectName('tempDisplay')  # חיבור לעיצוב האפור של תיבת הטמפרטורה ב-CSS
        self.right_temp_display.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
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
        self.right_heat_cap_input.valueChanged.connect(self.right_manual_heat_cap_changed)
        self.right_heat_cap_label = QLabel('H. Cap.', self) # כיתוב נלווה לקיבול החום של גוף 2

        # בונוס חוויית משתמש: בחירת סוג חומר מוכן עבור גוף 2
        self.right_material_combo = QComboBox(self)     # רשימה נפתחת לבחירת חומר לגוף 2
        self.right_material_combo.addItems(list(self.materials.keys()))
        self.right_material_combo.currentTextChanged.connect(self.right_material_changed)
        self.right_material_label = QLabel('Material', self)

        # בונוס פיזיקלי: גוף חימום בהספק Watt עבור גוף 2
        self.right_heater_input = QDoubleSpinBox(self)  # פקד הזנת הספק גוף החימום של גוף 2
        self.right_heater_input.setRange(0.0, 500.0)    # 0 משמעותו גוף חימום כבוי
        self.right_heater_input.setDecimals(1)          # ספרה אחת אחרי הנקודה
        self.right_heater_input.setSingleStep(5.0)      # צעד נוח של 5 וואט
        self.right_heater_input.setValue(0.0)           # ברירת מחדל כבוי (0 וואט)
        self.right_heater_input.setSuffix(' W')         # הוספת יחידות וואט בתוך הפקד
        self.right_heater_label = QLabel('Heater', self)

        # מיקום כל הפקדים של גוף 2 בצורה סימטרית לטבלה השמאלית
        right_inputs_layout.addWidget(self.right_temp_display, 0, 0)
        right_inputs_layout.addWidget(self.right_temp_label, 0, 1)
        right_inputs_layout.addWidget(self.right_mass_input, 1, 0)
        right_inputs_layout.addWidget(self.right_mass_label, 1, 1)
        right_inputs_layout.addWidget(self.right_heat_cap_input, 2, 0)
        right_inputs_layout.addWidget(self.right_heat_cap_label, 2, 1)
        right_inputs_layout.addWidget(self.right_material_combo, 3, 0)
        right_inputs_layout.addWidget(self.right_material_label, 3, 1)
        right_inputs_layout.addWidget(self.right_heater_input, 4, 0)
        right_inputs_layout.addWidget(self.right_heater_label, 4, 1)
        bottom_layout.addLayout(right_inputs_layout)

        main_layout.addLayout(bottom_layout)            # הוספת החלק התחתון לחלון הראשי

        # שורת סטטוס תחתונה שמציגה זמן ריצה, כיוון מעבר החום והודעת שיווי משקל (בונוס גרפי)
        self.status_label = QLabel('Status: Ready  |  Time: 0.0 s', self)
        self.status_label.setObjectName('statusLabel')
        self.status_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.status_label)

        self.setLayout(main_layout)                     # החלת הפריסה הראשית על החלון

        # עדכון ראשוני של הגרדיאנט על הגשר המחבר בהתאם לטמפרטורות ההתחלתיות
        self.update_connector_visual(200.0, 0.0, is_running=False)

    def temp_to_red(self, temperature):                 # מתודת עזר שממירה טמפרטורה (0-200) לערך האדום ב-RGB (0-255)
        red_value = int((temperature / 200.0) * 255)    # חישוב יחסי על כל טווח האדום
        return max(0, min(255, red_value))              # שמירה על ערך תקין בין 0 ל-255

    def update_body_color(self, body_box, temperature): # עדכון צבע הרקע של הגוף בהתאם לטמפרטורה שלו
        red_value = self.temp_to_red(temperature)
        body_box.setStyleSheet(
            f'background-color: rgb({red_value}, 0, 0); border-radius: 8px; border: 2px solid #475569;'
        )

    def update_connector_visual(self, temp1, temp2, is_running):  # עדכון הגרדיאנט ואנימציית החצים על הגשר
        red1 = self.temp_to_red(temp1)                  # צבע צד שמאל של הגשר לפי גוף 1
        red2 = self.temp_to_red(temp2)                  # צבע צד ימין של הגשר לפי גוף 2

        # הגדרת צבע גרדיאנט רציף שזורם מהצבע של גוף 1 אל הצבע של גוף 2
        self.connector_bar.setStyleSheet(
            f'background: qlineargradient(x1:0, y1:0, x2:1, y2:0, '
            f'stop:0 rgb({red1}, 0, 0), stop:1 rgb({red2}, 0, 0)); '
            f'color: #ffffff; font-size: 16px; font-weight: bold; '
            f'border-top: 1px solid #475569; border-bottom: 1px solid #475569;'
        )

        # אם הסימולציה לא רצה, מנקים את חיצי האנימציה
        if not is_running:
            self.connector_bar.setText('')
            return

        # הצגת חצים זזים לכיוון מעבר החום (מהגוף החם אל הגוף הקר)
        phase = (self.tick_count // 3) % 3              # מחליף פריים של אנימציה כל 3 פעימות טיימר
        if temp1 - temp2 > 0.5:                         # חום זורם משמאל לימין
            frames = ['»      »      »', '  »      »    ', '    »      »  ']
            self.connector_bar.setText(frames[phase])
        elif temp2 - temp1 > 0.5:                       # חום זורם מימין לשמאל
            frames = ['«      «      «', '    «      «  ', '  «      «    ']
            self.connector_bar.setText(frames[phase])
        else:                                           # הגופים כמעט בשיווי משקל תרמי
            self.connector_bar.setText('=')

    def left_material_changed(self, material_name):     # עדכון אוטומטי של קיבול החום לגוף 1 כשבוחרים חומר מהרשימה
        heat_cap_value = self.materials.get(material_name)
        if heat_cap_value is not None:                  # רק אם נבחר חומר אמיתי ולא Custom
            self.left_heat_cap_input.blockSignals(True) # חוסם לרגע אותות כדי שלא יחזיר את הרשימה ל-Custom
            self.left_heat_cap_input.setValue(heat_cap_value)
            self.left_heat_cap_input.blockSignals(False)

    def right_material_changed(self, material_name):    # עדכון אוטומטי של קיבול החום לגוף 2 כשבוחרים חומר מהרשימה
        heat_cap_value = self.materials.get(material_name)
        if heat_cap_value is not None:                  # רק אם נבחר חומר אמיתי ולא Custom
            self.right_heat_cap_input.blockSignals(True)
            self.right_heat_cap_input.setValue(heat_cap_value)
            self.right_heat_cap_input.blockSignals(False)

    def left_manual_heat_cap_changed(self):             # אם המשתמש מקליד ידנית קיבול חום, מעביר את החומר ל-Custom
        self.left_material_combo.blockSignals(True)
        self.left_material_combo.setCurrentText('Custom')
        self.left_material_combo.blockSignals(False)

    def right_manual_heat_cap_changed(self):            # אם המשתמש מקליד ידנית קיבול חום, מעביר את החומר ל-Custom
        self.right_material_combo.blockSignals(True)
        self.right_material_combo.setCurrentText('Custom')
        self.right_material_combo.blockSignals(False)

    def left_temperature_changed(self):                 # מתודה שמופעלת תוך כדי גרירת הסליידר השמאלי
        temp = self.left_slider.value()                 # קריאת הטמפרטורה הנוכחית מהסליידר השמאלי
        self.left_temp_display.setText(f'{temp:.1f} °C')  # עדכון תצוגת המספר בתיבת הטמפרטורה השמאלית
        self.update_body_color(self.left_body_box, temp)  # עדכון הצבע של הגוף השמאלי בהתאם לטמפרטורה
        right_temp = float(self.right_temp_display.text().split()[0])
        self.update_connector_visual(temp, right_temp, self.timer.isActive())
        if self.timer.isActive() and self.body1 is not None:  # אם מזיזים את הסליידר בזמן שהסימולציה רצה
            self.body1.temperature = float(temp)        # מעדכן גם את הטמפרטורה בתוך האובייקט של גוף 1

    def right_temperature_changed(self):                # מתודה שמופעלת תוך כדי גרירת הסליידר הימני
        temp = self.right_slider.value()                # קריאת הטמפרטורה הנוכחית מהסליידר הימני
        self.right_temp_display.setText(f'{temp:.1f} °C')  # עדכון תצוגת המספר בתיבת הטמפרטורה הימנית
        self.update_body_color(self.right_body_box, temp)  # עדכון הצבע של הגוף הימני בהתאם לטמפרטורה
        left_temp = float(self.left_temp_display.text().split()[0])
        self.update_connector_visual(left_temp, temp, self.timer.isActive())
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

            # אתחול הזמן, מונה האנימציה ורשימות הנתונים בתחילת כל ניסוי חדש
            self.elapsed_time = 0.0
            self.tick_count = 0
            self.time_history = [0.0]                   # שמירת נקודת ההתחלה בזמן 0
            self.body1_temp_history = [left_temp]       # שמירת הטמפרטורה ההתחלתית של גוף 1
            self.body2_temp_history = [right_temp]      # שמירת הטמפרטורה ההתחלתית של גוף 2

            self.status_label.setText('Status: Running simulation...  |  Time: 0.0 s')
            self.timer.start()                          # הפעלת הטיימר שמתחיל להריץ את הסימולציה
        else:                                           # כשהכפתור משוחרר - עוצרים את הסימולציה
            self.timer.stop()                           # עצירת הטיימר
            self.start_stop_button.setText('Start')     # החזרת הכיתוב על הכפתור למצב התחלה
            left_temp = float(self.left_temp_display.text().split()[0])
            right_temp = float(self.right_temp_display.text().split()[0])
            self.update_connector_visual(left_temp, right_temp, is_running=False)
            self.status_label.setText(f'Status: Stopped  |  Time: {self.elapsed_time:.1f} s')

    def timer_method(self):                             # מתודה שרצה בכל פעימת טיימר ומבצעת צעד פיזיקלי אחד
        sigma = self.conductivity_input.value()         # קריאת ערך המוליכות הנוכחי מהמסך
        left_heater = self.left_heater_input.value()    # הספק גוף החימום של גוף 1 בוואט (J/s)
        right_heater = self.right_heater_input.value()  # הספק גוף החימום של גוף 2 בוואט (J/s)
        t1 = self.body1.temperature                     # הטמפרטורה הנוכחית של גוף 1
        t2 = self.body2.temperature                     # הטמפרטורה הנוכחית של גוף 2

        # שלב 1 בפיזיקה: חישוב מעבר החום בהולכה + תוספת אנרגיה מגופי החימום (בונוס פיזיקלי)
        heat_flow_1 = sigma * (t2 - t1)                 # I1 = sigma * (T2 - T1)
        heat_flow_2 = sigma * (t1 - t2)                 # I2 = sigma * (T1 - T2)
        delta_q1 = (heat_flow_1 + left_heater) * self.dt   # dQ1 = (I1 + P_heater1) * dt
        delta_q2 = (heat_flow_2 + right_heater) * self.dt  # dQ2 = (I2 + P_heater2) * dt

        # שלב 2 בפיזיקה: הוספת החום לגופים דרך מתודת add_heat וקבלת הטמפרטורות החדשות
        new_t1 = self.body1.add_heat(delta_q1)
        new_t2 = self.body2.add_heat(delta_q2)

        # שלב 3: איסוף הנתונים החדשים לרשימות ההיסטוריה בעזרת append
        self.tick_count = self.tick_count + 1                   # קידום מונה הפעימות עבור אנימציית החצים
        self.elapsed_time = self.elapsed_time + self.dt         # קידום הזמן המצטבר של הניסוי
        self.time_history.append(self.elapsed_time)             # הוספת הזמן הנוכחי לרשימת הזמנים
        self.body1_temp_history.append(new_t1)                  # הוספת הטמפרטורה החדשה של גוף 1
        self.body2_temp_history.append(new_t2)                  # הוספת הטמפרטורה החדשה של גוף 2

        # שלב 4: עדכון הממשק הגרפי (מספרים, סליידרים, צבעים וגרדיאנט הגשר)
        self.left_temp_display.setText(f'{new_t1:.1f} °C')      # עדכון הטמפרטורה המדויקת של גוף 1
        self.right_temp_display.setText(f'{new_t2:.1f} °C')     # עדכון הטמפרטורה המדויקת של גוף 2

        # עדכון מיקום הסליידרים בלי להפעיל שוב את אירוע הגרירה כדי שלא תאבד ספרה עשרונית
        self.left_slider.blockSignals(True)
        self.left_slider.setValue(max(0, min(200, round(new_t1))))
        self.left_slider.blockSignals(False)

        self.right_slider.blockSignals(True)
        self.right_slider.setValue(max(0, min(200, round(new_t2))))
        self.right_slider.blockSignals(False)

        self.update_body_color(self.left_body_box, new_t1)      # עדכון צבע הגוף השמאלי לטמפרטורה החדשה
        self.update_body_color(self.right_body_box, new_t2)     # עדכון צבע הגוף הימני לטמפרטורה החדשה
        self.update_connector_visual(new_t1, new_t2, is_running=True)  # עדכון גרדיאנט ואנימציה בגשר
        self.status_label.setText(
            f'Status: Running  |  Time: {self.elapsed_time:.1f} s  |  Heat Flow: {abs(heat_flow_1):.1f} W'
        )

        # שלב 5 (בונוס אוטומציה): עצירה אוטומטית כשהטמפרטורות השתוו ואין גופי חימום דולקים
        if self.auto_stop_checkbox.isChecked() and left_heater == 0 and right_heater == 0:
            if abs(new_t1 - new_t2) < 0.5:                      # בדיקה שההפרש בין הגופים קטן מחצי מעלה
                self.timer.stop()                               # עצירת הטיימר אוטומטית
                self.start_stop_button.setChecked(False)        # שחרור כפתור ההפעלה
                self.start_stop_button.setText('Start')         # החזרת הכיתוב ל-Start
                self.update_connector_visual(new_t1, new_t2, is_running=False)
                self.status_label.setText(
                    f'Status: Equilibrium reached ({new_t1:.1f} °C)  |  Time: {self.elapsed_time:.1f} s'
                )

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