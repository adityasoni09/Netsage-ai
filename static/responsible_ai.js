document.addEventListener(
    "DOMContentLoaded",
    loadResponsibleAI
);


// ============================================================
// LOAD
// ============================================================

async function loadResponsibleAI() {

    try {

        const response =
            await fetch(
                "/api/responsible-ai"
            );


        const result =
            await response.json();


        if (
            !response.ok
            ||
            !result.success
        ) {

            throw new Error(
                result.error
                ||
                "Unable to load Responsible AI data."
            );
        }


        renderSummary(
            result.summary
        );


        renderCorrections(
            result.correction_cases
        );

    }

    catch (error) {

        console.error(
            "Responsible AI error:",
            error
        );


        document
        .getElementById(
            "correctionGrid"
        )
        .innerHTML = `

            <div class="empty-card">
                Unable to load Responsible AI records.
            </div>

        `;
    }
}


// ============================================================
// SUMMARY
// ============================================================

function renderSummary(summary) {

    setText(
        "totalReviews",
        summary.total_reviews
    );


    setText(
        "correctionCases",
        summary.correction_cases
    );


    setText(
        "verifiedCorrections",
        summary.verified_corrections
    );


    setText(
        "correctionRate",
        `${summary.correction_rate}%`
    );


    setText(
        "requirementProgress",
        `${summary.correction_cases} / ${summary.requirement_target}`
    );


    const banner =
        document.getElementById(
            "requirementBanner"
        );


    if (
        summary.requirement_met
    ) {

        setText(
            "requirementTitle",
            "Responsible AI Requirement Satisfied"
        );


        setText(
            "requirementText",
            "At least five AI diagnoses have required documented human correction."
        );


        banner.style.borderColor =
            "rgba(34,197,94,.25)";

    }

    else {

        setText(
            "requirementTitle",
            "Responsible AI Evidence Still Needed"
        );


        setText(
            "requirementText",
            `${summary.remaining} more genuine AI correction case(s) are required to reach the project target of five.`
        );
    }
}


// ============================================================
// CORRECTIONS
// ============================================================

function renderCorrections(cases) {

    const grid =
        document.getElementById(
            "correctionGrid"
        );


    grid.innerHTML =
        "";


    if (!cases.length) {

        grid.innerHTML = `

            <div class="empty-card">

                No AI corrections have been
                documented yet.

            </div>

        `;

        return;
    }


    cases.forEach(
        review => {

            const card =
                document.createElement(
                    "article"
                );


            card.className =
                "correction-card";


            const badge =
                review.human_verdict
                === "REJECT"
                ? "reject"
                : "edit";


            card.innerHTML = `

                <div class="correction-top">

                    <span class="case-id">
                        ${escapeHtml(review.case_id)}
                    </span>

                    <span
                        class="badge ${badge}"
                    >
                        ${escapeHtml(review.human_verdict)}
                    </span>

                </div>


                <h3>

                    ${escapeHtml(review.scenario)}

                </h3>


                <div class="compare-box">

                    <div>

                        <span>
                            AI DIAGNOSIS
                        </span>

                        <strong>
                            ${escapeHtml(review.ai_root_cause)}
                        </strong>

                    </div>


                    <div>

                        <span>
                            HUMAN DIAGNOSIS
                        </span>

                        <strong>
                            ${escapeHtml(review.human_final_diagnosis)}
                        </strong>

                    </div>

                </div>


                <div class="reason">

                    <span>
                        WHY THE AI WAS CORRECTED
                    </span>

                    <p>
                        ${escapeHtml(review.correction_reason)}
                    </p>

                </div>


                <div class="verified">

                    ${
                        review.evidence_verified
                        ? "✓ CLI evidence verified by reviewer"
                        : "⚠ CLI evidence not marked verified"
                    }

                </div>

            `;


            grid.appendChild(
                card
            );
        }
    );
}


// ============================================================
// HELPERS
// ============================================================

function setText(id, value) {

    document
    .getElementById(id)
    .textContent =
        value;
}


function escapeHtml(value) {

    if (
        value === null
        ||
        value === undefined
        ||
        value === ""
    ) {

        return "—";
    }


    return String(value)

        .replaceAll(
            "&",
            "&amp;"
        )

        .replaceAll(
            "<",
            "&lt;"
        )

        .replaceAll(
            ">",
            "&gt;"
        )

        .replaceAll(
            '"',
            "&quot;"
        )

        .replaceAll(
            "'",
            "&#039;"
        );
}