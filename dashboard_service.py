import csv
from collections import Counter
from pathlib import Path

from case_loader import CaseLoader


BASE_DIR = Path(__file__).resolve().parent
REVIEWS_FILE = BASE_DIR / "data" / "human_reviews.csv"


class DashboardService:

    def __init__(self):

        self.loader = CaseLoader()

    # ------------------------------------------------
    # REVIEWS
    # ------------------------------------------------

    def get_reviews(self):

        if not REVIEWS_FILE.exists():
            return []

        reviews = []

        with open(
            REVIEWS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:
                reviews.append(row)

        return reviews

    # ------------------------------------------------
    # DASHBOARD SUMMARY
    # ------------------------------------------------

    def get_summary(self):

        cases = self.loader.all_cases()

        reviews = self.get_reviews()

        total_cases = len(cases)

        total_reviews = len(reviews)

        verdict_counter = Counter(
            str(
                review.get(
                    "human_verdict",
                    ""
                )
            ).upper()
            for review in reviews
        )

        accepted = verdict_counter.get(
            "ACCEPT",
            0
        )

        edited = verdict_counter.get(
            "EDIT",
            0
        )

        rejected = verdict_counter.get(
            "REJECT",
            0
        )

        # Human-AI agreement
        if total_reviews:

            agreement_count = sum(

                str(
                    review.get(
                        "agreement",
                        ""
                    )
                ).lower()
                == "true"

                for review in reviews
            )

            agreement_rate = round(
                agreement_count
                / total_reviews
                * 100,
                1
            )

        else:

            agreement_count = 0
            agreement_rate = 0

        corrections = (
            edited + rejected
        )

        review_rate = (

            round(
                total_reviews
                / total_cases
                * 100,
                1
            )

            if total_cases
            else 0
        )

        # --------------------------------------------
        # ISSUE DISTRIBUTION
        # --------------------------------------------

        concept_counter = Counter()

        for case in cases:

            concept = str(
                case.get(
                    "concept_tag",
                    "Unknown"
                )
            )

            concept_counter[
                concept
            ] += 1

        concepts = [

            {
                "name": name,
                "count": count
            }

            for name, count
            in concept_counter.most_common(8)
        ]

        # --------------------------------------------
        # OSI LAYER DISTRIBUTION
        # --------------------------------------------

        osi_counter = Counter()

        for case in cases:

            layer = str(
                case.get(
                    "osi_layer",
                    "Unknown"
                )
            )

            osi_counter[
                layer
            ] += 1

        osi_layers = [

            {
                "name": name,
                "count": count
            }

            for name, count
            in osi_counter.most_common()
        ]

        # --------------------------------------------
        # REVIEW LOG
        # --------------------------------------------

        recent_reviews = list(
            reversed(
                reviews[-10:]
            )
        )

        return {

            "total_cases":
                total_cases,

            "total_reviews":
                total_reviews,

            "review_rate":
                review_rate,

            "accepted":
                accepted,

            "edited":
                edited,

            "rejected":
                rejected,

            "corrections":
                corrections,

            "agreement_count":
                agreement_count,

            "agreement_rate":
                agreement_rate,

            "concepts":
                concepts,

            "osi_layers":
                osi_layers,

            "recent_reviews":
                recent_reviews
        }


dashboard_service = DashboardService()