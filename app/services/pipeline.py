
"""
Pipeline Orchestrator & Priority Calculation Engine
Member 2 - Complaint Similarity and Priority Search

Features:
1. Standardized priority calculation.
2. NLTK text preprocessing.
3. TF-IDF vectorization.
4. Cosine similarity matching.
5. Automatic issue-group assignment.
6. Group-wide priority recalculation.
7. Similarity audit records and queue history.
"""

import logging
from datetime import datetime
from config import Config

logger = logging.getLogger(__name__)


def calculate_priority_score(
    count: int,
    severity: int,
    affected: int,
    created_at: datetime,
    current_time=None
) -> dict:
    """
    Computes the standardized weighted priority score.

    Priority factors:
    - Complaint count: 35%
    - Severity: 25%
    - Affected users: 25%
    - Recency: 15%
    """

    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError("count must be a non-negative integer.")

    if (
        isinstance(severity, bool)
        or not isinstance(severity, int)
        or severity < 1
        or severity > 5
    ):
        raise ValueError(
            "severity must be an integer between 1 and 5 inclusive."
        )

    if isinstance(affected, bool) or not isinstance(affected, int) or affected < 0:
        raise ValueError("affected must be a non-negative integer.")

    if not isinstance(created_at, datetime):
        raise ValueError("created_at must be a valid datetime.")

    if current_time is None:
        current_time = datetime.utcnow()
    elif not isinstance(current_time, datetime):
        raise ValueError("current_time must be a valid datetime.")

    if current_time < created_at:
        raise ValueError("current_time cannot be earlier than created_at.")

    Config.validate_weights()

    weights = Config.PRIORITY_WEIGHTS

    if any(weight < 0 for weight in weights.values()):
        raise ValueError("Priority weights must be non-negative.")

    c_max = Config.PRIORITY_C_MAX
    u_max = Config.PRIORITY_U_MAX
    decay_rate = Config.PRIORITY_RECENCY_DECAY

    norm_count = min(count / c_max, 1.0) * 100.0
    norm_severity = (severity / 5.0) * 100.0
    norm_affected = min(affected / u_max, 1.0) * 100.0

    elapsed_seconds = (current_time - created_at).total_seconds()
    elapsed_hours = elapsed_seconds / 3600.0

    norm_recency = max(
        100.0 - (elapsed_hours * decay_rate),
        0.0
    )

    raw_score = (
        weights['count'] * norm_count
        + weights['severity'] * norm_severity
        + weights['affected'] * norm_affected
        + weights['recency'] * norm_recency
    )

    final_score = round(
        max(0.0, min(100.0, raw_score)),
        2
    )

    level = 'Critical'

    for label, (low, high) in Config.PRIORITY_LEVELS.items():

        if label == 'Critical':
            if low <= final_score <= high:
                level = label
                break

        elif low <= final_score < high:
            level = label
            break

    return {
        'priority_score': final_score,
        'priority_level': level,
        'normalized_factors': {
            'count': round(norm_count, 2),
            'severity': round(norm_severity, 2),
            'affected': round(norm_affected, 2),
            'recency': round(norm_recency, 2)
        }
    }


def process_complaint_pipeline(complaint_id: int) -> bool:
    """
    Processes a complaint using real NLP similarity matching.

    Workflow:
    1. Fetch the complaint.
    2. Find processed complaints in the same category.
    3. Preprocess complaint title and description.
    4. Generate TF-IDF vectors.
    5. Calculate cosine similarity.
    6. Find the best matching complaint.
    7. Merge into an existing group or create a new group.
    8. Recalculate priority for every complaint in the group.
    9. Save similarity records and queue history.

    Returns:
        True if processing succeeds.
        False if the complaint does not exist.
    """

    from app.models import (
        db,
        Complaint,
        IssueGroup,
        SimilarityRecord,
        ComplaintHistory
    )

    from app.services.text_preprocessing import (
        preprocess_complaint_text
    )

    from app.services.tfidf_vectorization import (
        ComplaintTfidfVectorizer
    )

    from app.services.cosine_similarity import (
        ComplaintCosineSimilarity
    )

    from app.services.similarity_matching import (
        ComplaintSimilarityMatching
    )

    complaint = (
        Complaint.query
        .filter_by(complaint_id=complaint_id)
        .with_for_update()
        .first()
    )

    if not complaint:
        return False

    # Prevent duplicate group-count increments.
    if (
        complaint.queue_status == 'Processed'
        and complaint.group_id is not None
    ):
        return True

    old_queue = complaint.queue_status or 'Queued'

    try:

        # --------------------------------------------------
        # STEP 1: Mark complaint as Processing
        # --------------------------------------------------

        complaint.queue_status = 'Processing'

        db.session.flush()

        # --------------------------------------------------
        # STEP 2: Find existing complaints in same category
        # --------------------------------------------------

        candidates = (
            Complaint.query
            .filter(
                Complaint.category_id == complaint.category_id,
                Complaint.complaint_id != complaint.complaint_id,
                Complaint.queue_status == 'Processed',
                Complaint.group_id.isnot(None)
            )
            .order_by(Complaint.complaint_id.asc())
            .all()
        )

        # --------------------------------------------------
        # STEP 3: Preprocess new complaint
        # --------------------------------------------------

        new_text = preprocess_complaint_text(
            complaint.title,
            complaint.description
        )

        similarity_score = 0.0
        compared_complaint_id = None
        decision = 'New Group'
        matched_group = None

        usable_candidates = []

        for candidate in candidates:

            candidate_text = preprocess_complaint_text(
                candidate.title,
                candidate.description
            )

            if candidate_text.strip():
                usable_candidates.append(
                    (candidate, candidate_text)
                )

        # --------------------------------------------------
        # STEP 4: TF-IDF and Cosine Similarity
        # --------------------------------------------------

        if new_text.strip() and usable_candidates:

            vectorizer = ComplaintTfidfVectorizer()

            candidate_texts = [
                text
                for _, text in usable_candidates
            ]

            candidate_vectors = vectorizer.fit_transform(
                candidate_texts
            )

            new_vector = vectorizer.transform(
                [new_text]
            )

            cosine_service = ComplaintCosineSimilarity()

            similarity_scores = {}

            for index, (candidate, _) in enumerate(
                usable_candidates
            ):

                score = cosine_service.compare_two_complaints(
                    candidate_vectors[index],
                    new_vector
                )

                similarity_scores[candidate.complaint_id] = score

            # --------------------------------------------------
            # STEP 5: Find best matching complaint
            # --------------------------------------------------

            matching_service = ComplaintSimilarityMatching()

            match_result = matching_service.find_best_match(
                similarity_scores,
                Config.SIMILARITY_THRESHOLD
            )

            similarity_score = match_result['similarity_score']
            decision = match_result['decision']

            # --------------------------------------------------
            # STEP 6: Retrieve matched issue group
            # --------------------------------------------------

            if decision == 'Merged':

                compared_complaint_id = (
                    match_result['matched_complaint_id']
                )

                matched_candidate = next(
                    candidate
                    for candidate, _ in usable_candidates
                    if candidate.complaint_id == compared_complaint_id
                )

                matched_group = (
                    IssueGroup.query
                    .filter_by(
                        group_id=matched_candidate.group_id
                    )
                    .with_for_update()
                    .first()
                )

                if not matched_group:
                    raise RuntimeError(
                        "Matched complaint's issue group was not found."
                    )

        # --------------------------------------------------
        # STEP 7: Merge or create a new issue group
        # --------------------------------------------------

        if decision == 'Merged':

            matched_group.complaint_count += 1

            group = matched_group
            group_count = matched_group.complaint_count

        else:

            group = IssueGroup(
                category_id=complaint.category_id,
                group_title=complaint.title,
                complaint_count=1
            )

            db.session.add(group)
            db.session.flush()

            group_count = 1

        complaint.group_id = group.group_id
        complaint.similarity_score = similarity_score

        db.session.flush()

        # --------------------------------------------------
        # STEP 8: Recalculate priority for all group members
        # --------------------------------------------------

        siblings = (
            Complaint.query
            .filter_by(group_id=group.group_id)
            .order_by(Complaint.complaint_id.asc())
            .all()
        )

        now_utc = datetime.utcnow()
        latest_created_at = max(
            (s.created_at for s in siblings if s.created_at is not None),
            default=now_utc
        )
        # Compensate for MySQL DATETIME(0) rounding fractional seconds up by <= 1s
        if 0 < (latest_created_at - now_utc).total_seconds() <= 1.0:
            calculation_time = latest_created_at
        else:
            calculation_time = now_utc

        for sibling in siblings:

            priority_result = calculate_priority_score(
                count=group_count,
                severity=sibling.severity,
                affected=sibling.affected_users,
                created_at=sibling.created_at,
                current_time=calculation_time
            )

            sibling.priority_score = (
                priority_result['priority_score']
            )

            sibling.priority_level = (
                priority_result['priority_level']
            )

        # --------------------------------------------------
        # STEP 9: Complete complaint processing
        # --------------------------------------------------

        complaint.queue_status = 'Processed'

        if not complaint.resolution_status:
            complaint.resolution_status = 'Open'

        # --------------------------------------------------
        # STEP 10: Save similarity audit record
        # --------------------------------------------------

        similarity_log = SimilarityRecord(
            complaint_id=complaint.complaint_id,
            compared_complaint_id=compared_complaint_id,
            group_id=group.group_id,
            similarity_score=similarity_score,
            threshold_used=Config.SIMILARITY_THRESHOLD,
            decision=decision
        )

        db.session.add(similarity_log)

        # --------------------------------------------------
        # STEP 11: Save queue history
        # --------------------------------------------------

        history = ComplaintHistory(
            complaint_id=complaint.complaint_id,
            actor_id=None,
            status_type='queue_status',
            old_value=old_queue,
            new_value='Processed',
            remarks=(
                'Automated NLP similarity matching and '
                'group priority recalculation completed.'
            )
        )

        db.session.add(history)

        # --------------------------------------------------
        # STEP 12: Commit transaction
        # --------------------------------------------------

        db.session.commit()

        return True

    except Exception as exc:

        logger.exception(
            "Automated pipeline failed for complaint_id=%s",
            complaint_id
        )
        db.session.rollback()

        # Mark failed complaint and record history after rollback.
        try:
            failed_complaint = (
                db.session.get(Complaint, complaint_id)
                if hasattr(db.session, 'get')
                else Complaint.query.get(complaint_id)
            )

            if failed_complaint:
                error_detail = str(exc).strip() or type(exc).__name__
                failed_complaint.queue_status = 'Failed'
                failure_history = ComplaintHistory(
                    complaint_id=failed_complaint.complaint_id,
                    actor_id=None,
                    status_type='queue_status',
                    old_value=old_queue,
                    new_value='Failed',
                    remarks=f"Automated pipeline failed: {error_detail[:250]}"
                )
                db.session.add(failure_history)
                db.session.commit()

        except Exception:
            db.session.rollback()

        raise
