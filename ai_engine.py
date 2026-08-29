import math
from case_loader import CaseLoader

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class LocalAIEngine:
    """
    NetSage local retrieval-based ML diagnostic engine.

    Important:
    - It does NOT call Gemini or any external API.
    - It learns/retrieves from the NetSage case library.
    - During evaluation, the current case can be excluded so the
      engine cannot simply retrieve itself.
    """

    def __init__(self):

        self.loader = CaseLoader()

        self.cases = self.loader.all_cases()

        self.case_texts = [
            self._build_case_text(case)
            for case in self.cases
        ]

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            max_features=8000
        )

        self.matrix = self.vectorizer.fit_transform(
            self.case_texts
        )

    # -------------------------------------------------
    # BUILD SEARCHABLE CASE TEXT
    # -------------------------------------------------

    def _build_case_text(self, case):

        fields = [
            case.get("case_name", ""),
            case.get("category", ""),
            case.get("symptom", ""),
            case.get("topology_or_environment", ""),
            case.get("evidence", ""),
            case.get("topology_note", ""),
            case.get("osi_layer", ""),
            case.get("concept_tag", "")
        ]

        return " ".join(
            str(value)
            for value in fields
            if value is not None
        )

    # -------------------------------------------------
    # CONFIDENCE
    # -------------------------------------------------

    def _confidence_from_similarity(self, similarity):

        similarity = max(
            0.0,
            min(float(similarity), 1.0)
        )

        # Prevent unrealistic 100% AI confidence.
        confidence = 45 + (similarity * 50)

        return round(
            min(confidence, 95),
            2
        )

    # -------------------------------------------------
    # EVIDENCE EXTRACTION
    # -------------------------------------------------

    def _extract_evidence(self, evidence):

        if evidence is None:
            return []

        lines = [
            line.strip()
            for line in str(evidence).splitlines()
            if line.strip()
        ]

        ignored_prefixes = (
            "source:",
            "topology note:",
            "network design:",
            "assigned lan:",
            "client lan:",
            "inside lan:"
        )

        useful = []

        for line in lines:

            lower = line.lower()

            if lower.startswith(
                ignored_prefixes
            ):
                continue

            useful.append(line)

        # Keep output manageable.
        return useful[:5]

    # -------------------------------------------------
    # DIAGNOSE
    # -------------------------------------------------

    def diagnose(
        self,
        case,
        exclude_case_id=None,
        top_k=3
    ):

        query_text = self._build_case_text(case)

        query_vector = self.vectorizer.transform(
            [query_text]
        )

        similarities = cosine_similarity(
            query_vector,
            self.matrix
        )[0]

        ranked = sorted(
            enumerate(similarities),
            key=lambda item: item[1],
            reverse=True
        )

        candidates = []

        for index, similarity in ranked:

            candidate = self.cases[index]

            if (
                exclude_case_id
                and str(candidate.get("case_id"))
                == str(exclude_case_id)
            ):
                continue

            candidates.append(
                {
                    "case": candidate,
                    "similarity": float(similarity)
                }
            )

            if len(candidates) >= top_k:
                break

        if not candidates:

            return {
                "success": False,
                "error": "No reference case available"
            }

        best = candidates[0]

        matched_case = best["case"]

        similarity = best["similarity"]

        confidence = (
            self._confidence_from_similarity(
                similarity
            )
        )

        evidence = self._extract_evidence(
            case.get("evidence", "")
        )

        alternatives = []

        for candidate in candidates[1:]:

            c = candidate["case"]

            alternatives.append(
                {
                    "case_id": c.get("case_id"),
                    "diagnosis": c.get(
                        "expected_fault"
                    ),
                    "similarity": round(
                        candidate["similarity"],
                        4
                    )
                }
            )

        return {
            "success": True,

            "root_cause": matched_case.get(
                "expected_fault"
            ),

            "confidence": confidence,

            "evidence": evidence,

            "osi_layer": matched_case.get(
                "osi_layer"
            ),

            "concept": matched_case.get(
                "concept_tag"
            ),

            "next_command": matched_case.get(
                "next_command_or_test"
            ),

            "recommended_fix": matched_case.get(
                "recommended_fix"
            ),

            "matched_reference_case": matched_case.get(
                "case_id"
            ),

            "similarity": round(
                similarity,
                4
            ),

            "alternatives": alternatives
        }


# =====================================================
# TEST
# =====================================================

if __name__ == "__main__":

    engine = LocalAIEngine()

    loader = CaseLoader()

    test_cases = [
        "NS-PT-04",
        "NS-PT-09",
        "NS-PT-19",
        "NS-PT-21",
        "NS-PT-30"
    ]

    print("=" * 70)
    print("NETSAGE LOCAL AI ENGINE")
    print("=" * 70)

    for case_id in test_cases:

        case = loader.get_case(
            case_id
        )

        if case is None:

            print(
                f"\n{case_id}: NOT FOUND"
            )

            continue

        # VERY IMPORTANT:
        # exclude current case during evaluation
        result = engine.diagnose(
            case,
            exclude_case_id=case_id
        )

        print(
            "\n" + "-" * 70
        )

        print(
            f"Case: {case_id}"
        )

        print(
            f"Scenario: "
            f"{case.get('case_name')}"
        )

        if not result["success"]:

            print(
                f"AI Error: "
                f"{result['error']}"
            )

            continue

        print(
            f"AI Root Cause : "
            f"{result['root_cause']}"
        )

        print(
            f"Confidence    : "
            f"{result['confidence']}%"
        )

        print(
            f"OSI Layer     : "
            f"{result['osi_layer']}"
        )

        print(
            f"Concept       : "
            f"{result['concept']}"
        )

        print(
            f"Reference Case: "
            f"{result['matched_reference_case']}"
        )

        print(
            f"Similarity    : "
            f"{result['similarity']}"
        )

        print(
            f"Next Command  : "
            f"{result['next_command']}"
        )

        print(
            f"Fix           : "
            f"{result['recommended_fix']}"
        )

        print(
            "Evidence used:"
        )

        for evidence in result["evidence"]:

            print(
                f"  - {evidence}"
            )

        if result["alternatives"]:

            print(
                "Alternative diagnoses:"
            )

            for alternative in result[
                "alternatives"
            ]:

                print(
                    "  - "
                    f"{alternative['diagnosis']} "
                    f"[{alternative['case_id']}] "
                    f"similarity="
                    f"{alternative['similarity']}"
                )