from src.core.dao import BaseDAO
from src.feedback.models import Feedback


class FeedbackDAO(BaseDAO):
    model = Feedback
