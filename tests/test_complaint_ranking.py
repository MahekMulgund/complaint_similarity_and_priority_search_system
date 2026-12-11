
"""
Unit Tests for Complaint Ranking Service (Module 4 - Member 2)

Verifies the SQLAlchemy ranking expressions without
inserting, updating, or deleting database records.
"""

import unittest

from sqlalchemy import select

from app.models import Complaint
from app.services.complaint_ranking import ComplaintRanking


class TestComplaintRanking(unittest.TestCase):

    def setUp(self):
        self.query = select(Complaint)

    def test_priority_order(self):
        """Critical must rank above High, Medium, and Low."""

        ranked_query = ComplaintRanking.apply_default_ranking(
            self.query
        )

        compiled_sql = str(
            ranked_query.compile(
                compile_kwargs={"literal_binds": True}
            )
        )

        self.assertLess(
            compiled_sql.index("'Critical'"),
            compiled_sql.index("'High'")
        )

        self.assertLess(
            compiled_sql.index("'High'"),
            compiled_sql.index("'Medium'")
        )

        self.assertLess(
            compiled_sql.index("'Medium'"),
            compiled_sql.index("'Low'")
        )

    def test_similarity_score_descending(self):
        """Similarity score must be sorted in descending order."""

        ranked_query = ComplaintRanking.apply_default_ranking(
            self.query
        )

        compiled_sql = str(ranked_query)

        self.assertIn(
            "complaints.similarity_score DESC",
            compiled_sql
        )

    def test_creation_date_descending(self):
        """Newest complaints must appear first."""

        ranked_query = ComplaintRanking.apply_default_ranking(
            self.query
        )

        compiled_sql = str(ranked_query)

        self.assertIn(
            "complaints.created_at DESC",
            compiled_sql
        )

    def test_complaint_id_ascending(self):
        """Lower complaint IDs must appear first."""

        ranked_query = ComplaintRanking.apply_default_ranking(
            self.query
        )

        compiled_sql = str(ranked_query)

        self.assertIn(
            "complaints.complaint_id ASC",
            compiled_sql
        )

    def test_missing_similarity_values_last(self):
        """NULL similarity scores must receive the last sort group."""

        ranked_query = ComplaintRanking.apply_default_ranking(
            self.query
        )

        compiled_sql = str(ranked_query)

        self.assertIn(
            "complaints.similarity_score IS NULL",
            compiled_sql
        )

    def test_previous_ordering_is_cleared(self):
        """Previous query ordering must be replaced."""

        previously_ordered_query = self.query.order_by(
            Complaint.complaint_id.desc()
        )

        ranked_query = ComplaintRanking.apply_default_ranking(
            previously_ordered_query
        )

        compiled_sql = str(ranked_query)

        self.assertNotIn(
            "complaints.complaint_id DESC",
            compiled_sql
        )

        self.assertIn(
            "complaints.complaint_id ASC",
            compiled_sql
        )


if __name__ == "__main__":
    unittest.main()
