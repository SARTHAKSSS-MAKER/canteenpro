from flask_mysqldb import MySQL

# Initialize MySQL (Ensure this is initialized in your app)
mysql = MySQL()

class MenuItem:
    def __init__(self, item_id, name, category, price):
        self.id = item_id
        self.name = name
        self.category = category
        self.price = price

    @staticmethod
    def get_all_menu_items():
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT id, name, category, price FROM menu_items")
        items = cursor.fetchall()
        cursor.close()
        return [MenuItem(item[0], item[1], item[2], float(item[3])) for item in items]