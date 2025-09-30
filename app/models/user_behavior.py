from datetime import datetime

class UserBehavior:
    """
    Simulated UserBehavior class for dictionary-based checks.
    """
    # In-memory storage for user behaviors
    user_behaviors = []

    @classmethod
    def log_behavior(cls, user_id, product_id, action_type):
        """
        Logs a user behavior into the in-memory storage.
        :param user_id: ID of the user
        :param product_id: ID of the product
        :param action_type: Type of action (e.g., view, add_to_cart, purchase)
        """
        # Validate user existence by checking against the users_db in User class
        user_exists = any(user['id'] == user_id for user in User.users_db)
        if not user_exists:
            raise ValueError(f"Invalid user ID: {user_id}")
        
        # Create the behavior log entry
        behavior = {
            "user_id": user_id,
            "product_id": product_id,
            "action_type": action_type,
            "timestamp": datetime.utcnow().isoformat()
        }

        # Add the behavior to the in-memory list
        cls.user_behaviors.append(behavior)

    @classmethod
    def get_user_behavior(cls, user_id):
        """
        Retrieves all behaviors logged for a specific user ID.
        :param user_id: ID of the user to retrieve behaviors for
        :return: List of behaviors for the specified user
        """
        # Fetch and return all behaviors for the given user_id
        return [behavior for behavior in cls.user_behaviors if behavior['user_id'] == user_id]
