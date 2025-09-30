import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from app.models.user_behavior import UserBehavior  



def generate_product_recommendations(user_id):
    """
    Generate product recommendations based on user behavior.
    :param user_id: The ID of the user
    :return: List of recommended product IDs
    """
    # Fetch user behaviors for the given user_id from the in-memory UserBehavior class
    user_behavior = UserBehavior.get_user_behavior(user_id)

    if not user_behavior:
        return []  # Return an empty list if no behavior exists

    # Example logic: Recommend products the user has viewed but not purchased
    viewed_products = {b['product_id'] for b in user_behavior if b['action_type'] == 'view'}
    purchased_products = {b['product_id'] for b in user_behavior if b['action_type'] == 'purchase'}

    # Recommend products the user has viewed but not purchased
    recommendations = list(viewed_products - purchased_products)

    return recommendations
