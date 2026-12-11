
from app.services.text_preprocessing import preprocess_complaint_text
from app.services.tfidf_vectorization import ComplaintTfidfVectorizer
from app.services.cosine_similarity import ComplaintCosineSimilarity
from app.services.similarity_matching import ComplaintSimilarityMatching


def test_complete_similarity_workflow():

    # Step 1: Existing complaints
    existing_complaints = [
        {
            "complaint_id": 101,
            "title": "Water supply problem",
            "description": "No water supply in our locality."
        },
        {
            "complaint_id": 102,
            "title": "Street light problem",
            "description": "Street lights are not working at night."
        },
        {
            "complaint_id": 103,
            "title": "Garbage collection problem",
            "description": "Garbage has not been collected for several days."
        }
    ]

    # Step 2: New complaint
    new_complaint = {
        "title": "Water supply stopped",
        "description": "No water supply in our area."
    }

    # Step 3: Preprocess existing complaints
    existing_texts = [
        preprocess_complaint_text(
            complaint["title"],
            complaint["description"]
        )
        for complaint in existing_complaints
    ]

    # Step 4: Preprocess new complaint
    new_text = preprocess_complaint_text(
        new_complaint["title"],
        new_complaint["description"]
    )

    # Step 5: Fit TF-IDF on existing complaints
    tfidf_service = ComplaintTfidfVectorizer()
    existing_vectors = tfidf_service.fit_transform(existing_texts)

    # Step 6: Transform the new complaint
    new_vector = tfidf_service.transform([new_text])

    # Step 7: Calculate similarity against each existing complaint
    cosine_service = ComplaintCosineSimilarity()

    similarity_scores = {}

    for index, complaint in enumerate(existing_complaints):

        score = cosine_service.compare_two_complaints(
            new_vector,
            existing_vectors[index]
        )

        similarity_scores[complaint["complaint_id"]] = score

    # Step 8: Find the best match and make grouping decision
    matcher = ComplaintSimilarityMatching()

    result = matcher.find_best_match(
        similarity_scores,
        threshold=0.50
    )

    # Step 9: Verify the final result
    assert result["matched_complaint_id"] == 101
    assert result["similarity_score"] >= 0.50
    assert result["decision"] == "Merged"
