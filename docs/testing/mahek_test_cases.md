# Mahek – Test Cases

## Module 3 – Text Preprocessing

| Test ID | Module | Test Scenario | Input Data | Expected Output | Pass / Fail Criteria |
|---|---|---|---|---|---|
| TC-NLP-001 | Module 3 | Lowercase conversion and punctuation removal | Text containing uppercase letters and punctuation | Lowercase text without punctuation | Pass if text is normalized correctly |
| TC-NLP-002 | Module 3 | Stopword removal | Text containing English stopwords | Stopwords are removed | Pass if stopwords are excluded |
| TC-NLP-003 | Module 3 | Porter stemming | Words with different grammatical forms | Words are reduced to their stems | Pass if stemming is applied correctly |
| TC-NLP-004 | Module 3 | Preserve alphanumeric identifiers | Text containing identifiers such as room numbers | Alphanumeric identifiers are retained | Pass if identifiers are preserved |
| TC-NLP-005 | Module 3 | Combine complaint title and description | Separate title and description | Combined and preprocessed complaint text | Pass if both fields are included |
| TC-NLP-006 | Module 3 | Handle empty and invalid text content | None, blank text, punctuation-only text and stopwords-only text | Empty string returned | Pass if these inputs are handled correctly |
| TC-NLP-007 | Module 3 | Validate non-string input | Numeric or other non-string input | TypeError raised | Pass if invalid input is rejected |
| TC-NLP-008 | Module 3 | Validate missing NLTK resources | Required NLTK resources unavailable | LookupError raised with download guidance | Pass if missing resources are reported |
| TC-NLP-009 | Module 3 | Prevent automatic NLTK downloads | Missing NLTK resources | Application does not download resources automatically | Pass if no automatic download occurs |

## Module 4 – Priority Calculation Engine

| Test ID | Module | Test Scenario | Input Data | Expected Output | Pass / Fail Criteria |
|---|---|---|---|---|---|
| TC-PRI-001 | Module 4 | Validate priority weights | Default priority weights | Sum equals 1.0 | Pass if valid weights are accepted |
| TC-PRI-002 | Module 4 | Reject invalid priority weights | Weights whose sum is invalid | ValueError raised | Pass if invalid weights are rejected |
| TC-PRI-003 | Module 4 | Validate normalized factor bounds | Different count, severity and affected-user values | Normalized factors remain within 0–100 | Pass if all factors stay within bounds |
| TC-PRI-004 | Module 4 | Handle zero count and affected users | Count = 0, affected users = 0 | Corresponding normalized scores equal 0 | Pass if zero values are handled correctly |
| TC-PRI-005 | Module 4 | Verify severity normalization | Severity values from 1 to 5 | Severity score calculated using (S / 5) × 100 | Pass if expected scores are returned |
| TC-PRI-006 | Module 4 | Validate final priority score bounds | Different valid input combinations | Final score remains within 0–100 | Pass if score stays within bounds |
| TC-PRI-007 | Module 4 | Verify priority classifications | Inputs producing Low, Medium, High and Critical scores | Correct priority level assigned | Pass if score maps to the correct classification |
| TC-PRI-008 | Module 4 | Verify recency decay | Different elapsed times in hours | Recency score decreases according to configured decay | Pass if the recency formula is applied correctly |
| TC-PRI-009 | Module 4 | Reject invalid inputs | Negative values, invalid severity and invalid timestamps | ValueError raised | Pass if invalid inputs are rejected |

## Module 3 – TF-IDF Vectorization

| Test ID | Module | Test Scenario | Input Data | Expected Output | Pass / Fail Criteria |
|---|---|---|---|---|---|
| TC-TFIDF-001 | Module 3 | Generate TF-IDF vectors | Three valid preprocessed complaints | TF-IDF matrix with three rows and valid features | Pass if vectors are generated successfully |
| TC-TFIDF-002 | Module 3 | Extract feature names | Valid complaint corpus | Learned vocabulary terms returned | Pass if expected terms are present |
| TC-TFIDF-003 | Module 3 | Transform new complaint | New complaint using fitted vectorizer | Vector with the same feature dimensions | Pass if transformation succeeds |
| TC-TFIDF-004 | Module 3 | Transform before fitting | New complaint without fitting vectorizer | RuntimeError raised | Pass if transformation is rejected |
| TC-TFIDF-005 | Module 3 | Handle empty complaint list | Empty list | ValueError raised | Pass if empty input is rejected |
| TC-TFIDF-006 | Module 3 | Validate input container type | String instead of list or tuple | TypeError raised | Pass if invalid container is rejected |
| TC-TFIDF-007 | Module 3 | Validate complaint text type | List containing a non-string value | TypeError raised | Pass if invalid complaint text is rejected |
| TC-TFIDF-008 | Module 3 | Handle all-empty complaints | Blank strings and whitespace | ValueError raised | Pass if empty complaint corpus is rejected |
| TC-TFIDF-009 | Module 3 | Handle unknown vocabulary terms | Words not present in fitted vocabulary | Zero-valued TF-IDF vector | Pass if unknown terms produce a zero vector |


## 4. Module 3 – Cosine Similarity Test Cases

| Test Case ID | Test Scenario | Expected Result |
|---|---|---|
| TC-COS-001 | Generate pairwise similarity matrix | A similarity matrix with correct dimensions should be generated. |
| TC-COS-002 | Compare identical complaint vectors | Similarity score should be 1.0. |
| TC-COS-003 | Compare orthogonal complaint vectors | Similarity score should be 0.0. |
| TC-COS-004 | Check diagonal similarity values | All diagonal values should be 1.0 for non-zero vectors. |
| TC-COS-005 | Compare two individual complaints | The method should return a float similarity score. |
| TC-COS-006 | Pass None as input | ValueError should be raised. |
| TC-COS-007 | Pass a list instead of a matrix | TypeError should be raised. |
| TC-COS-008 | Pass one-dimensional input | ValueError should be raised. |
| TC-COS-009 | Pass vectors with zero rows | ValueError should be raised. |
| TC-COS-010 | Pass vectors with zero features | ValueError should be raised. |
| TC-COS-011 | Pass multiple rows to individual comparison | ValueError should be raised. |
| TC-COS-012 | Compare vectors with different feature dimensions | ValueError should be raised. |


## 5. Module 3 – Similarity Decision Test Cases

| Test Case ID | Test Description | Expected Result |
|---|---|---|
| TC-DEC-001 | Similarity score 0.80 with threshold 0.50 | Merged |
| TC-DEC-002 | Similarity score 0.65 with threshold 0.50 | Merged |
| TC-DEC-003 | Similarity score equal to threshold 0.50 | Merged |
| TC-DEC-004 | Similarity score 0.35 below threshold 0.50 | New Group |
| TC-DEC-005 | Similarity score 0.20 below threshold 0.50 | New Group |
| TC-DEC-006 | Score 0.0 with threshold 0.0 | Merged |
| TC-DEC-007 | Score 1.0 with threshold 1.0 | Merged |
| TC-DEC-008 | Boolean similarity score | TypeError |
| TC-DEC-009 | Boolean threshold | TypeError |
| TC-DEC-010 | String similarity score | TypeError |
| TC-DEC-011 | String threshold | TypeError |
| TC-DEC-012 | Negative similarity score | ValueError |
| TC-DEC-013 | Similarity score greater than 1.0 | ValueError |
| TC-DEC-014 | Negative threshold | ValueError |
| TC-DEC-015 | Threshold greater than 1.0 | ValueError |


## 6. Module 3 – Similarity Matching Test Cases

| Test Case ID | Test Description | Expected Result |
|---|---|---|
| TC-MAT-001 | Select highest similarity score | Correct complaint selected |
| TC-MAT-002 | Return correct similarity score | Correct score returned |
| TC-MAT-003 | Highest score above threshold | Merged |
| TC-MAT-004 | Highest score below threshold | New Group |
| TC-MAT-005 | Score equal to threshold | Merged |
| TC-MAT-006 | Single complaint score | Correct complaint selected |
| TC-MAT-007 | Equal similarity scores | First complaint selected |
| TC-MAT-008 | Empty dictionary | ValueError |
| TC-MAT-009 | List instead of dictionary | TypeError |
| TC-MAT-010 | String complaint ID | TypeError |
| TC-MAT-011 | Boolean complaint ID | TypeError |
| TC-MAT-012 | Zero complaint ID | ValueError |
| TC-MAT-013 | Negative complaint ID | ValueError |
| TC-MAT-014 | Similarity score above 1.0 | ValueError |
| TC-MAT-015 | Threshold above 1.0 | ValueError |

## Module 3 – End-to-End Similarity Testing

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| TC-E2E-001 | Test the complete complaint similarity workflow using existing complaints and a new water-supply complaint. | The system should preprocess the text, generate TF-IDF vectors, calculate cosine similarity, identify complaint ID 101 as the best match, and return `Merged` when the similarity score meets the 0.50 threshold. |

## 8. Module 4 - Complaint Ranking Test Cases

| Test Case ID | Test Scenario | Expected Result |
|---|---|---|
| TC-RANK-001 | Rank complaints by priority level | Critical complaints appear before High, Medium and Low complaints. |
| TC-RANK-002 | Rank complaints by similarity score | Higher similarity scores appear before lower scores within the same priority level. |
| TC-RANK-003 | Rank complaints by creation date | More recently created complaints appear first when previous ranking criteria are equal. |
| TC-RANK-004 | Rank complaints by complaint ID | Lower complaint IDs appear first when previous ranking criteria are equal. |
| TC-RANK-005 | Handle missing similarity values | Complaints with missing similarity values appear after complaints with valid similarity values. |
| TC-RANK-006 | Clear previous query ordering | Existing query ordering is cleared before the default ranking rules are applied. |

## 9. Module 3 & 4 - Pipeline Group Recalculation Test Cases (`tests/test_pipeline_group_recalculation.py`)

| Test Case ID | Test Scenario | Expected Result |
|---|---|---|
| PG-01 | First complaint with no matching candidates creates a new `IssueGroup` | New `IssueGroup` created with `complaint_count == 1`, complaint linked, session committed once. |
| PG-02 | Similar complaint merges into existing `IssueGroup` | Existing `IssueGroup.complaint_count` increments (`2 -> 3`) and complaint receives matched `group_id`. |
| PG-03 | Every sibling complaint in the merged group is recalculated | `calculate_priority_score()` runs for all group members and updates every sibling's `priority_score` and `priority_level`. |
| PG-04 | Updated `IssueGroup.complaint_count` is passed to priority calculation | Every sibling priority recalculation call receives the incremented `count` (`3`). |
| PG-05 | Already `Processed` complaint with existing `group_id` is skipped | Pipeline returns `True` immediately without incrementing `complaint_count` or committing again. |