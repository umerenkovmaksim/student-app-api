from src.core.dao import BaseDAO
from src.students.models import GroupLeadership, StudentConfirmation


class StudentConfirmationDAO(BaseDAO):
    model = StudentConfirmation


class GroupLeadershipDAO(BaseDAO):
    model = GroupLeadership
