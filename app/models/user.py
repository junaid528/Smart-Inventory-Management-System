from werkzeug.security import generate_password_hash, check_password_hash

class User:
    """
    Simulated User class for dictionary-based checks.
    """
    users_db = [
        {"id": 1, "email": "test@test.com", "password_hash": generate_password_hash("12345"), "name": "User One", "age": 25, "gender": "male", "number": "1234567890", "user_type": "customer"},
        {"id": 2, "email": "admin@example.com", "password_hash": generate_password_hash("adminpassword"), "name": "Admin", "age": 32, "gender": "female", "number": "0987654321", "user_type": "admin"}
    ]
    
    class User:
        users_db = []  # This is your simulated database (a list of dictionaries)

    @staticmethod
    def get_user_by_id(user_id):
        # Iterate through the users_db to find the user with the matching ID
        for user in User.users_db:
            if user['id'] == user_id:
                return user
        return None  # Return None if no user is found


    @classmethod
    def get_user_by_email(cls, email):
        user = next((user for user in cls.users_db if user['email'] == email), None)
        return user

    @classmethod
    def register_user(cls, user_data):
        if any(user['email'] == user_data['email'] for user in cls.users_db):
            raise ValueError("Email already exists.")
        
        user_data['password_hash'] = generate_password_hash(user_data['password'])
        del user_data['password']
        user_data['id'] = len(cls.users_db) + 1
        cls.users_db.append(user_data)
        return user_data
