
"""
Complaint Ranking Service (Module 4 - Member 2)

Applies the agreed ranking order to an existing
SQLAlchemy Complaint query.
"""

from sqlalchemy import case
from app.models import Complaint


class ComplaintRanking:
    """
    Ranks complaints using the following order:

    1. Priority Level: Critical, High, Medium, Low
    2. Similarity Score: Highest first
    3. Creation Date: Newest first
    4. Complaint ID: Lowest first

    Missing priority and similarity values are placed last.
    """

    @staticmethod
    def apply_default_ranking(query):
        """
        Applies the default complaint ranking to a SQLAlchemy query.

        Args:
            query: Existing SQLAlchemy Complaint query.

        Returns:
            SQLAlchemy query with ranking applied.
        """

        priority_order = case(
            (Complaint.priority_level == 'Critical', 1),
            (Complaint.priority_level == 'High', 2),
            (Complaint.priority_level == 'Medium', 3),
            (Complaint.priority_level == 'Low', 4),
            else_=5
        )

        similarity_null_order = case(
            (Complaint.similarity_score.is_(None), 1),
            else_=0
        )

        return query.order_by(None).order_by(
            priority_order.asc(),
            similarity_null_order.asc(),
            Complaint.similarity_score.desc(),
            Complaint.created_at.desc(),
            Complaint.complaint_id.asc()
        )
