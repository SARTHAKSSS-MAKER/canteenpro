from flask_mysqldb import MySQL

# Initialize MySQL (Ensure this is initialized in your app)
mysql = MySQL()

class Order:
    def __init__(self, order_id, user_id, item_id, quantity):
        self.order_id = order_id
        self.user_id = user_id
        self.item_id = item_id
        self.quantity = quantity

    @staticmethod
    def create_order(user_id, item_id, quantity):
        cursor = mysql.connection.cursor()
        cursor.execute("INSERT INTO orders (user_id, item_id, quantity) VALUES (%s, %s, %s)",
                       (user_id, item_id, quantity))
        mysql.connection.commit()
        cursor.close()

    @staticmethod
    def get_orders_by_user(user_id):
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM orders WHERE user_id = %s", (user_id,))
        orders_data = cursor.fetchall()
        cursor.close()
        return [Order(order[0], order[1], order[2], order[3]) for order in orders_data]