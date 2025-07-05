from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt

# Initialize MySQL and Bcrypt (Ensure this is initialized in your app)
mysql = MySQL()
bcrypt = Bcrypt()

class User:
    def __init__(self, user_id, email, password):
        self.id = user_id
        self.email = email
        self.password = password

    @staticmethod
    def get_user_by_email(email):
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user_data = cursor.fetchone()
        cursor.close()
        if user_data:
            return User(user_data[0], user_data[1], user_data[2])
        return None

    @staticmethod
    def create_user(email, password):
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        cursor = mysql.connection.cursor()
        cursor.execute("INSERT INTO users (email, password) VALUES (%s, %s)", (email, hashed_password))
        mysql.connection.commit()
        cursor.close()

    @staticmethod
    def verify_password(stored_password, password):
        return bcrypt.check_password_hash(stored_password, password)