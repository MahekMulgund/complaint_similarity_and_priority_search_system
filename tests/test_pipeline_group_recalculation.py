
import pytest
from types import SimpleNamespace

import app.models as models
import app.services.pipeline as pipeline


# --------------------------------------------------
# Fake database query support
# --------------------------------------------------

class FakeField:
    def __eq__(self, other):
        return ("eq", other)

    def __ne__(self, other):
        return ("ne", other)

    def isnot(self, other):
        return ("isnot", other)

    def asc(self):
        return self


class FakeQuery:
    def __init__(self, model):
        self.model = model
        self.filters = {}
        self.has_filter = False

    def filter_by(self, **kwargs):
        self.filters.update(kwargs)
        return self

    def filter(self, *args):
        self.has_filter = True
        return self

    def order_by(self, *args):
        return self

    def with_for_update(self):
        return self

    def first(self):
        data = self.model.test_data

        if self.model is FakeComplaint:
            return data["complaint"]

        if self.model is FakeIssueGroup:
            return data["matched_group"]

        return None

    def all(self):
        data = self.model.test_data

        if self.filters.get("group_id") is not None:
            return data["siblings"]

        if self.has_filter:
            return data["candidates"]

        return []

    def get(self, complaint_id):
        return self.model.test_data["complaint"]


class FakeQueryDescriptor:
    def __get__(self, instance, owner):
        return FakeQuery(owner)


# --------------------------------------------------
# Fake models
# --------------------------------------------------

class FakeComplaint:
    query = FakeQueryDescriptor()

    complaint_id = FakeField()
    category_id = FakeField()
    queue_status = FakeField()
    group_id = FakeField()

    test_data = {}


class FakeIssueGroup:
    query = FakeQueryDescriptor()

    def __init__(self, category_id, group_title, complaint_count):
        self.group_id = 900
        self.category_id = category_id
        self.group_title = group_title
        self.complaint_count = complaint_count

    test_data = {}


class FakeRecord:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class FakeSession:
    def __init__(self):
        self.added = []
        self.flush_count = 0
        self.commit_count = 0
        self.rollback_count = 0

    def add(self, obj):
        self.added.append(obj)

    def flush(self):
        self.flush_count += 1

    def commit(self):
        self.commit_count += 1

    def rollback(self):
        self.rollback_count += 1


class FakeDB:
    def __init__(self):
        self.session = FakeSession()


# --------------------------------------------------
# Test setup helper
# --------------------------------------------------

def setup_pipeline(monkeypatch, candidates, siblings, group=None):

    complaint = SimpleNamespace(
        complaint_id=100,
        category_id=1,
        title="Water supply problem",
        description="Water supply is interrupted",
        queue_status="Queued",
        resolution_status=None,
        group_id=None,
        severity=4,
        affected_users=10,
        created_at=pipeline.datetime.utcnow(),
        priority_score=None,
        priority_level=None,
        similarity_score=None
    )

    db = FakeDB()

    FakeComplaint.test_data = {
        "complaint": complaint,
        "candidates": candidates,
        "siblings": siblings
    }

    FakeIssueGroup.test_data = {
        "matched_group": group
    }

    monkeypatch.setattr(models, "db", db)
    monkeypatch.setattr(models, "Complaint", FakeComplaint)
    monkeypatch.setattr(models, "IssueGroup", FakeIssueGroup)
    monkeypatch.setattr(models, "SimilarityRecord", FakeRecord)
    monkeypatch.setattr(models, "ComplaintHistory", FakeRecord)

    priority_calls = []

    def fake_priority(**kwargs):
        priority_calls.append(kwargs)

        return {
            "priority_score": 80.0,
            "priority_level": "High"
        }

    monkeypatch.setattr(
        pipeline,
        "calculate_priority_score",
        fake_priority
    )

    # Mock NLP dependencies.
    from app.services import text_preprocessing
    from app.services import tfidf_vectorization
    from app.services import cosine_similarity
    from app.services import similarity_matching

    monkeypatch.setattr(
        text_preprocessing,
        "preprocess_complaint_text",
        lambda title, description: "cleaned complaint text"
    )

    class FakeVectorizer:
        def fit_transform(self, texts):
            return [object() for _ in texts]

        def transform(self, texts):
            return [object()]

    class FakeCosine:
        def compare_two_complaints(self, first, second):
            return 0.90

    class FakeMatcher:
        def find_best_match(self, scores, threshold):
            return {
                "matched_complaint_id": candidates[0].complaint_id,
                "similarity_score": 0.90,
                "decision": "Merged"
            }

    monkeypatch.setattr(
        tfidf_vectorization,
        "ComplaintTfidfVectorizer",
        FakeVectorizer
    )

    monkeypatch.setattr(
        cosine_similarity,
        "ComplaintCosineSimilarity",
        FakeCosine
    )

    monkeypatch.setattr(
        similarity_matching,
        "ComplaintSimilarityMatching",
        FakeMatcher
    )

    return complaint, db, priority_calls


# --------------------------------------------------
# PG-01: New group creation
# --------------------------------------------------

def test_new_group_starts_with_count_one(monkeypatch):

    complaint, db, calls = setup_pipeline(
        monkeypatch,
        candidates=[],
        siblings=[]
    )

    FakeComplaint.test_data["siblings"] = [complaint]

    result = pipeline.process_complaint_pipeline(100)

    groups = [
        obj for obj in db.session.added
        if isinstance(obj, FakeIssueGroup)
    ]

    assert result is True
    assert len(groups) == 1
    assert groups[0].complaint_count == 1
    assert complaint.group_id == groups[0].group_id
    assert db.session.commit_count == 1


# --------------------------------------------------
# PG-02: Existing group count increment
# --------------------------------------------------

def test_existing_group_count_increases(monkeypatch):

    group = FakeIssueGroup(1, "Water issue", 2)

    candidate = SimpleNamespace(
        complaint_id=50,
        category_id=1,
        title="Water supply issue",
        description="Water is not available",
        group_id=group.group_id,
        severity=3,
        affected_users=5,
        created_at=pipeline.datetime.utcnow()
    )

    complaint, db, calls = setup_pipeline(
        monkeypatch,
        candidates=[candidate],
        siblings=[]
        ,
        group=group
    )

    FakeComplaint.test_data["siblings"] = [
        candidate,
        complaint
    ]

    result = pipeline.process_complaint_pipeline(100)

    assert result is True
    assert group.complaint_count == 3
    assert complaint.group_id == group.group_id


# --------------------------------------------------
# PG-03: Every sibling gets recalculated
# --------------------------------------------------

def test_all_group_complaints_get_recalculated(monkeypatch):

    group = FakeIssueGroup(1, "Water issue", 2)

    candidate = SimpleNamespace(
        complaint_id=50,
        group_id=group.group_id,
        title="Water issue",
        description="Water problem",
        severity=3,
        affected_users=5,
        created_at=pipeline.datetime.utcnow()
    )

    sibling = SimpleNamespace(
        complaint_id=60,
        group_id=group.group_id,
        severity=2,
        affected_users=8,
        created_at=pipeline.datetime.utcnow(),
        priority_score=None,
        priority_level=None
    )

    complaint, db, calls = setup_pipeline(
        monkeypatch,
        candidates=[candidate],
        siblings=[],
        group=group
    )

    FakeComplaint.test_data["siblings"] = [
        candidate,
        sibling,
        complaint
    ]

    pipeline.process_complaint_pipeline(100)

    assert len(calls) == 3
    assert sibling.priority_score == 80.0
    assert sibling.priority_level == "High"
    assert complaint.priority_score == 80.0


# --------------------------------------------------
# PG-04: Updated group count is used
# --------------------------------------------------

def test_priority_calculation_uses_updated_group_count(
    monkeypatch
):

    group = FakeIssueGroup(1, "Water issue", 2)

    candidate = SimpleNamespace(
        complaint_id=50,
        group_id=group.group_id,
        title="Water issue",
        description="Water problem",
        severity=3,
        affected_users=5,
        created_at=pipeline.datetime.utcnow()
    )

    sibling = SimpleNamespace(
        complaint_id=60,
        group_id=group.group_id,
        severity=2,
        affected_users=8,
        created_at=pipeline.datetime.utcnow(),
        priority_score=None,
        priority_level=None
    )

    complaint, db, calls = setup_pipeline(
        monkeypatch,
        candidates=[candidate],
        siblings=[],
        group=group
    )

    FakeComplaint.test_data["siblings"] = [
        candidate,
        sibling,
        complaint
    ]

    pipeline.process_complaint_pipeline(100)

    assert group.complaint_count == 3
    assert len(calls) == 3

    for call in calls:
        assert call["count"] == 3


# --------------------------------------------------
# PG-05: Already processed complaint is not counted twice
# --------------------------------------------------

def test_already_processed_complaint_is_not_processed_again(
    monkeypatch
):

    group = FakeIssueGroup(1, "Water issue", 2)

    complaint, db, calls = setup_pipeline(
        monkeypatch,
        candidates=[],
        siblings=[],
        group=group
    )

    complaint.queue_status = "Processed"
    complaint.group_id = group.group_id

    result = pipeline.process_complaint_pipeline(100)

    assert result is True
    assert group.complaint_count == 2
    assert calls == []
    assert db.session.commit_count == 0
