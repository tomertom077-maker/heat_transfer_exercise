class Body:                                             # מחלקה שמייצגת גוף פיזיקלי שיכול לקבל או לתת חום
    def __init__(self, mass, heat_capacity, temperature):
        if mass <= 0:                                   # בדיקה שהמסה גדולה מ-0 כי אי אפשר מסה שלילית או אפס
            raise ValueError('Mass must be greater than 0')
        if heat_capacity <= 0:                          # בדיקה שקיבול החום גדול מ-0 לפי הדרישות
            raise ValueError('Heat capacity must be greater than 0')
        if temperature < 0:                             # בדיקה שהטמפרטורה היא 0 מעלות צלזיוס ומעלה
            raise ValueError('Temperature must be 0 or higher')
        
        self.mass = mass                                # שמירת המסה של הגוף בקילוגרמים
        self.heat_capacity = heat_capacity              # שמירת קיבול החום של הגוף
        self.temperature = temperature                  # שמירת הטמפרטורה הנוכחית של הגוף במעלות צלזיוס

    def add_heat(self, heat_amount):                    # מתודה שמוסיפה חום לגוף בג'אולים (יכול להיות גם ערך שלילי)
        delta_t = heat_amount / (self.mass * self.heat_capacity)  # חישוב השינוי בטמפרטורה לפי הנוסחה הפיזיקלית
        self.temperature = self.temperature + delta_t   # עדכון הטמפרטורה החדשה של הגוף
        return self.temperature                         # החזרת הטמפרטורה החדשה (בלי שאני להדפיס אותה)

if __name__ == '__main__':                              # קוד בדיקה שרץ רק אם מריצים את הקובץ הזה ישירות ולא מייבאים אותו
    test_body = Body(100, 0.15, 200)                    # הגדרת גוף לבדיקה: מסה 100, קיבול חום 0.15, טמפרטורה 200

    temp_after_add = test_body.add_heat(20)             # הוספת 20 ג'אול לגוף ושמירת הטמפרטורה שחזרה
    print(temp_after_add)                               # הדפסת הערך שהמתודה החזירה

    temp_after_sub = test_body.add_heat(-40)            # הוספת מינוס 40 ג'אול לגוף ושמירת התוצאה
    print(temp_after_sub)                               # הדפסת הערך שהמתודה החזירה