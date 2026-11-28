from PySide6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt


class AboutWindow(QWidget):                             # מחלקה שבונה את חלון ה-About של הפרויקט

    def __init__(self):
        super().__init__()
        self.setWindowTitle('About - Heat Transfer')    # כותרת החלון כדי שלא יהיה כתוב סתם python
        self.resize(420, 580)                           # הגדרת גודל החלון כדי שהקישורים והתמונה ייכנסו במלואם

        # עיצוב כללי של החלון והטקסטים בעזרת CSS כדי שהחלון ייראה מושקע ומסודר
        self.setStyleSheet("""
            QWidget {
                background-color: #f4f6f9;
                font-family: Arial;
            }
            QLabel#titleLabel {
                font-size: 20px;
                font-weight: bold;
                color: #1f3b5c;
            }
            QLabel#infoLabel {
                font-size: 14px;
                color: #333333;
            }
            QLabel#linkLabel {
                font-size: 14px;
            }
        """)

        layout = QVBoxLayout()                          # פריסה אנכית שמסדרת את כל האלמנטים אחד מתחת לשני
        layout.setAlignment(Qt.AlignCenter)             # מרכוז של כל התוכן באמצע החלון
        layout.setContentsMargins(20, 20, 20, 20)       # שוליים מסביב לתוכן שלא ייצמד לקצוות החלון
        layout.setSpacing(10)                           # מרווח אחיד בין השורות

        self.title_label = QLabel('Heat Transfer Simulation', self)   # כותרת ראשית בתוך החלון עם שם הפרויקט
        self.title_label.setObjectName('titleLabel')    # חיבור התווית לעיצוב הכותרת ב-CSS
        self.title_label.setAlignment(Qt.AlignCenter)   # מרכוז הטקסט של הכותרת
        layout.addWidget(self.title_label)              # הוספת הכותרת לפריסה של החלון

        self.my_name = QLabel('Created by: Tomer Eini', self)         # התווית שמציגה את השם שלי
        self.my_name.setObjectName('infoLabel')         # חיבור לעיצוב הטקסט הרגיל
        self.my_name.setAlignment(Qt.AlignCenter)       # מרכוז השם באמצע
        layout.addWidget(self.my_name)                  # הוספת השם לחלון

        self.my_email = QLabel('Tomer.eini@s.afeka.ac.il', self)      # תווית להצגת המייל של אפקה
        self.my_email.setObjectName('infoLabel')        # חיבור לעיצוב הטקסט הרגיל
        self.my_email.setAlignment(Qt.AlignCenter)      # מרכוז המייל באמצע
        layout.addWidget(self.my_email)                 # הוספת המייל לחלון

        # יצירת קישור ללינקדאין שלי
        self.my_linkedin = QLabel('<a href="https://www.linkedin.com/in/tomer-eini-284889245/">My LinkedIn</a>', self)
        self.my_linkedin.setObjectName('linkLabel')     # חיבור לעיצוב הקישורים
        self.my_linkedin.setAlignment(Qt.AlignCenter)   # מרכוז הקישור
        self.my_linkedin.setOpenExternalLinks(True)     # פתיחת הקישור בדפדפן בעת לחיצה
        layout.addWidget(self.my_linkedin)              # הוספת הקישור לחלון

        # יצירת קישור למאגר הקוד של תרגיל מעבר החום ב-GitHub
        self.my_github = QLabel('<a href="https://github.com/tomertom077-maker/heat_transfer_exercise">My GitHub Repository</a>', self)
        self.my_github.setObjectName('linkLabel')       # חיבור לעיצוב הקישורים
        self.my_github.setAlignment(Qt.AlignCenter)     # מרכוז הקישור
        self.my_github.setOpenExternalLinks(True)       # פתיחת הקישור בדפדפן בעת לחיצה
        layout.addWidget(self.my_github)                # הוספת הקישור לחלון

        self.my_picture = QLabel(self)                  # תווית להצגת התמונה שלי
        self.my_picture.setAlignment(Qt.AlignCenter)    # מרכוז התמונה באמצע החלון

        # טעינת התמונה בשם pic.jpeg והתאמת הגודל שלה תוך שמירה על הפרופורציות
        image = QPixmap('pic.jpeg').scaled(300, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.my_picture.setPixmap(image)                # הצבת התמונה בתוך התווית
        layout.addWidget(self.my_picture)               # הוספת התמונה לחלון

        self.setLayout(layout)                          # החלת הפריסה האנכית על כל החלון


if __name__ == '__main__':                              # קוד להרצת החלון לבדיקה רק כשמריצים את הקובץ ישירות
    app = QApplication()                                # יצירת האפליקציה
    window = AboutWindow()                              # יצירת חלון ה-About
    window.show()                                       # הצגת החלון על המסך
    app.exec()                                          # הפעלת החלון עד שסוגרים אותו