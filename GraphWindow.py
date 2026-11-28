import os
import csv
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QComboBox,
    QPushButton,
    QMessageBox,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class GraphWindow(QWidget):                             # מחלקה שבונה ומנהלת את חלון הגרפים של הסימולציה

    def __init__(self, main_window=None):               # מקבלת גישה לחלון הראשי כדי למשוך ממנו את נתוני הסימולציה
        super().__init__()
        self.main_window = main_window                  # שמירת הפניה לחלון הראשי בתוך משתנה של המחלקה
        self.setupUI()                                  # קריאה לפונקציה שבונה את כל הממשק הגרפי של החלון

    def setupUI(self):                                  # בניית התצורה הויזואלית של חלון הגרפים
        self.setWindowTitle('Graph Window')             # כותרת החלון כדי שלא יופיע השם python
        self.resize(680, 460)                           # הגדרת גודל התחלתי נוח לחלון הגרפים

        # עיצוב כללי של החלון, הרשימה הנפתחת והכפתורים בצבעים ברורים וקריאים
        self.setStyleSheet("""
            QWidget {
                background-color: #f4f6f9;
                color: #1f2937;
                font-family: Arial;
                font-size: 14px;
            }
            QComboBox {
                background-color: #ffffff;
                color: #111827;
                border: 1px solid #9ca3af;
                border-radius: 5px;
                padding: 6px 10px;
                min-height: 28px;
                font-weight: bold;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                color: #111827;
                selection-background-color: #2563eb;
                selection-color: #ffffff;
            }
            QPushButton {
                background-color: #e2e8f0;
                color: #1f2937;
                border: 1px solid #94a3b8;
                border-radius: 5px;
                padding: 10px;
                min-width: 145px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #cbd5e1;
            }
        """)

        main_layout = QHBoxLayout()                     # פריסה אופקית: בצד שמאל הגרף ובצד ימין הפקדים והכפתורים
        main_layout.setContentsMargins(15, 15, 15, 15)  # שוליים מסודרים מסביב לתוכן החלון
        main_layout.setSpacing(15)                      # מרווח בין אזור הגרף לבין עמודת הכפתורים

        # יצירת אזור השרטוט של matplotlib וחיבור שלו כפקד בתוך PySide6
        self.figure = Figure(facecolor='#f4f6f9')       # יצירת אובייקט הגרף עם רקע תואם לחלון
        self.canvas = FigureCanvas(self.figure)         # הפיכת הגרף לווידג'ט שאפשר לשים בחלון
        self.axes = self.figure.add_subplot(111)        # יצירת מערכת הצירים בתוך הגרף
        self.format_empty_axes()                        # עיצוב מערכת הצירים ההתחלתית

        main_layout.addWidget(self.canvas, stretch=3)   # הוספת הגרף לצד שמאל עם יחס רוחב גדול יותר

        # יצירת פריסה אנכית בצד ימין עבור רשימת הבחירה והכפתורים
        controls_layout = QVBoxLayout()                 # סידור הפקדים אחד מתחת לשני
        controls_layout.setSpacing(12)                  # מרווח אחיד בין הרשימה לכפתורים

        self.body_selector = QComboBox(self)            # רשימה נפתחת לבחירת הגוף שאותו נרצה לשרטט
        self.body_selector.addItems(['Body 1', 'Body 2'])  # הוספת שתי האפשרויות לבחירה: גוף 1 וגוף 2
        controls_layout.addWidget(self.body_selector)   # הוספת הרשימה הנפתחת לעמודת הפקדים

        self.draw_button = QPushButton('Draw', self)    # כפתור שמוסיף את השרטוט של הגוף הנבחר לגרף
        self.draw_button.clicked.connect(self.draw_graph)  # חיבור הלחיצה למתודת השרטוט
        controls_layout.addWidget(self.draw_button)     # הוספת כפתור השרטוט לעמודה

        self.clear_button = QPushButton('Clear', self)  # כפתור שמנקה את כל השרטוטים מהגרף
        self.clear_button.clicked.connect(self.clear_graph)  # חיבור הלחיצה למתודת הניקוי
        controls_layout.addWidget(self.clear_button)    # הוספת כפתור הניקוי לעמודה

        self.export_csv_button = QPushButton('Export to CSV', self)  # כפתור לייצוא נתוני הניסוי לאקסל
        self.export_csv_button.clicked.connect(self.export_to_csv)   # חיבור הלחיצה למתודת הייצוא
        controls_layout.addWidget(self.export_csv_button)            # הוספת כפתור הייצוא לעמודה

        controls_layout.addStretch()                    # דוחף את כל הכפתורים כלפי מעלה כמו בדוגמה במטלה

        main_layout.addLayout(controls_layout, stretch=1)  # הוספת עמודת הכפתורים לצד ימין של החלון
        self.setLayout(main_layout)                     # החלת הפריסה הראשית על החלון

    def format_empty_axes(self):                        # מתודת עזר שמגדירה את העיצוב והכותרות של הצירים
        self.axes.set_facecolor('white')                # צבע רקע לבן בתוך אזור הגרף עצמו
        self.axes.set_xlabel('Time (s)', fontsize=11)   # כותרת לציר האופקי (זמן בשניות)
        self.axes.set_ylabel('Temperature (°C)', fontsize=11)  # כותרת לציר האנכי (טמפרטורה במעלות צלזיוס)
        self.axes.set_title('Temperature vs. Time', fontsize=12, fontweight='bold')  # כותרת עליונה לגרף
        self.axes.grid(True, linestyle='--', alpha=0.4) # הוספת רשת עדינה שעוזרת לקרוא ערכים על הגרף
        self.axes.spines['top'].set_visible(False)      # הסתרת המסגרת העליונה של הגרף למראה נקי
        self.axes.spines['right'].set_visible(False)    # הסתרת המסגרת הימנית של הגרף למראה נקי
        self.axes.set_xlim(0, 1)                        # טווח התחלתי לציר X לפני שיש נתונים
        self.axes.set_ylim(0, 1)                        # טווח התחלתי לציר Y לפני שיש נתונים
        self.figure.tight_layout()                      # התאמת שולי הגרף כדי שכותרות הצירים לא ייחתכו

    def draw_graph(self):                               # מתודה שמוסיפה את עקומת הטמפרטורה של הגוף הנבחר לגרף
        # בדיקה שיש נתונים מהחלון הראשי לפני שמנסים לשרטט
        if self.main_window is None or len(self.main_window.time_history) == 0:
            QMessageBox.information(self, 'No Data', 'Please run the simulation first before drawing a graph.')
            return

        selected_body = self.body_selector.currentText()  # קריאת שם הגוף שנבחר ברשימה הנפתחת
        time_data = self.main_window.time_history         # משיכת רשימת הזמנים מהחלון הראשי

        # בדיקה אם הגוף הזה כבר שורטט כדי לא להכפיל את השם שלו במקרא
        existing_labels = self.axes.get_legend_handles_labels()[1]
        plot_label = selected_body if selected_body not in existing_labels else None

        # בחירת רשימת הטמפרטורות והצבע המתאים לפי הגוף שנבחר (אדום לגוף 1 וכחול לגוף 2)
        if selected_body == 'Body 1':
            temp_data = self.main_window.body1_temp_history
            line_color = '#cc1111'                      # צבע אדום ברור עבור גוף 1
        else:
            temp_data = self.main_window.body2_temp_history
            line_color = '#1122bb'                      # צבע כחול ברור עבור גוף 2

        # הוספת השרטוט לגרף בלי לנקות שרטוטים שכבר קיימים
        self.axes.plot(time_data, temp_data, color=line_color, linewidth=2.2, label=plot_label)
        self.axes.relim()                               # חישוב מחדש של גבולות הנתונים בגרף
        self.axes.autoscale(True)                       # התאמה אוטומטית של הצירים לטווח של הנתונים
        self.axes.autoscale_view()                      # הפעלת ההתאמה האוטומטית בתצוגה
        self.axes.legend(loc='best')                    # הצגת מקרא שמבדיל בין Body 1 ל-Body 2
        self.figure.tight_layout()                      # שמירה על שוליים מסודרים
        self.canvas.draw()                              # רענון התצוגה של הגרף על המסך

    def clear_graph(self):                              # מתודה שמנקה את כל השרטוטים מהגרף
        self.axes.clear()                               # מחיקת כל הקווים והמקרא מהגרף
        self.format_empty_axes()                        # החזרת העיצוב, הרשת וכותרות הצירים
        self.canvas.draw()                              # רענון התצוגה על המסך

    def export_to_csv(self):                            # מתודה שמייצאת את כל נתוני הניסוי לקובץ CSV ופותחת באקסל
        # בדיקה שיש נתונים לייצוא לפני יצירת הקובץ
        if self.main_window is None or len(self.main_window.time_history) == 0:
            QMessageBox.information(self, 'No Data', 'Please run the simulation first before exporting to CSV.')
            return

        file_path = os.path.abspath('heat_transfer_data.csv')  # שמירת הקובץ בתיקיית הפרויקט עם נתיב מלא

        # פתיחת קובץ ה-CSV לכתיבה עם קידוד utf-8-sig כדי שאקסל יציג את סימן המעלה (°C) בצורה תקינה
        with open(file_path, mode='w', newline='', encoding='utf-8-sig') as csv_file:
            writer = csv.writer(csv_file)               # יצירת כותב CSV של פייתון
            # כתיבת שורת הכותרות של שלוש העמודות לפי דרישות המטלה
            writer.writerow(['Time (s)', 'Body 1 Temperature (°C)', 'Body 2 Temperature (°C)'])

            # מעבר על שלוש הרשימות במקביל וכתיבת כל שורת נתונים לקובץ
            for time_val, temp1_val, temp2_val in zip(
                self.main_window.time_history,
                self.main_window.body1_temp_history,
                self.main_window.body2_temp_history,
            ):
                writer.writerow([f'{time_val:.3f}', f'{temp1_val:.2f}', f'{temp2_val:.2f}'])

        # פתיחה אוטומטית של קובץ ה-CSV באקסל במערכת Windows
        os.startfile(file_path)


if __name__ == '__main__':                              # קוד הרצה לבדיקה ויזואלית של החלון לבדו
    app = QApplication()                                # יצירת האפליקציה
    app.setStyle('Fusion')                              # עיצוב אחיד לכל מערכות ההפעלה
    window = GraphWindow()                              # יצירת חלון הגרפים בלי חלון ראשי לצורך בדיקה
    window.show()                                       # הצגת החלון על המסך
    app.exec()                                          # הרצת לולאת האירועים עד לסגירת החלון