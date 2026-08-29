let reviews = [];


// ============================================================
// INITIALIZE
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    loadReviews
);


// ============================================================
// LOAD REVIEWS
// ============================================================

async function loadReviews() {

    try {

        const response =
            await fetch(
                "/api/reviews"
            );

        const result =
            await response.json();


        if (
            !response.ok ||
            !result.success
        ) {

            throw new Error(
                result.error ||
                "Unable to load reviews."
            );
        }


        reviews =
            result.reviews;


        renderSummary(
            result.summary
        );


        renderReviews(
            reviews
        );

    }

    catch (error) {

        console.error(
            "Review history error:",
            error
        );


        document
            .getElementById(
                "reviewTable"
            )
            .innerHTML = `

                <tr>

                    <td
                        colspan="8"
                        class="empty"
                    >

                        Unable to load review history.

                    </td>

                </tr>

            `;
    }
}


// ============================================================
// SUMMARY
// ============================================================

function renderSummary(summary) {

    setText(
        "totalReviews",
        summary.total
    );

    setText(
        "accepted",
        summary.accepted
    );

    setText(
        "edited",
        summary.edited
    );

    setText(
        "rejected",
        summary.rejected
    );

    setText(
        "acceptanceRate",
        `${summary.acceptance_rate}%`
    );

    setText(
        "correctionRate",
        `${summary.correction_rate}%`
    );

    setText(
        "evidenceRate",
        `${summary.evidence_rate}%`
    );
}


// ============================================================
// APPLY FILTERS
// ============================================================

function applyFilters() {

    const search =
        document
            .getElementById(
                "searchInput"
            )
            .value
            .toLowerCase();


    const verdict =
        document
            .getElementById(
                "verdictFilter"
            )
            .value;


    const evidence =
        document
            .getElementById(
                "evidenceFilter"
            )
            .value;


    const filtered =
        reviews.filter(
            review => {

                const searchable = `

                    ${review.case_id}
                    ${review.scenario}
                    ${review.ai_root_cause}
                    ${review.human_final_diagnosis}
                    ${review.correction_reason}
                    ${review.reviewer}

                `.toLowerCase();


                const searchMatch =
                    !search ||
                    searchable.includes(
                        search
                    );


                const verdictMatch =
                    !verdict ||
                    review.human_verdict
                    === verdict;


                let evidenceMatch =
                    true;


                if (
                    evidence ===
                    "verified"
                ) {

                    evidenceMatch =
                        review.evidence_verified
                        === true;
                }


                if (
                    evidence ===
                    "unverified"
                ) {

                    evidenceMatch =
                        review.evidence_verified
                        === false;
                }


                return (
                    searchMatch &&
                    verdictMatch &&
                    evidenceMatch
                );
            }
        );


    renderReviews(
        filtered
    );
}


// ============================================================
// RENDER TABLE
// ============================================================

function renderReviews(data) {

    const table =
        document.getElementById(
            "reviewTable"
        );


    table.innerHTML =
        "";


    if (!data.length) {

        table.innerHTML = `

            <tr>

                <td
                    colspan="8"
                    class="empty"
                >
                    No reviews match the filters.
                </td>

            </tr>

        `;

        return;
    }


    data.forEach(
        review => {

            const row =
                document.createElement(
                    "tr"
                );


            const verdict =
                review.human_verdict;


            let badgeClass =
                "accept";


            if (
                verdict ===
                "EDIT"
            ) {

                badgeClass =
                    "edit";
            }


            if (
                verdict ===
                "REJECT"
            ) {

                badgeClass =
                    "reject";
            }


            const humanComment =
                review.correction_reason ||
                "No comment provided.";


            row.innerHTML = `

                <td>
                    ${escapeHtml(review.case_id)}
                </td>


                <td>
                    ${escapeHtml(review.ai_root_cause)}
                </td>


                <td>
                    ${formatConfidence(review.ai_confidence)}
                </td>


                <td>

                    <span
                        class="badge ${badgeClass}"
                    >
                        ${escapeHtml(verdict)}
                    </span>

                </td>


                <td>
                    ${escapeHtml(review.human_final_diagnosis)}
                </td>


                <td class="comment-cell">

                    <div class="comment-text">
                        ${escapeHtml(humanComment)}
                    </div>

                </td>


                <td>

                    ${
                        review.evidence_verified
                        ? "✓ Verified"
                        : "Not verified"
                    }

                </td>


                <td>
                    ${escapeHtml(review.reviewer)}
                </td>

            `;


            table.appendChild(
                row
            );
        }
    );
}


// ============================================================
// EVENTS
// ============================================================

document
    .getElementById(
        "searchInput"
    )
    .addEventListener(
        "input",
        applyFilters
    );


document
    .getElementById(
        "verdictFilter"
    )
    .addEventListener(
        "change",
        applyFilters
    );


document
    .getElementById(
        "evidenceFilter"
    )
    .addEventListener(
        "change",
        applyFilters
    );


// ============================================================
// HELPERS
// ============================================================

function setText(
    id,
    value
) {

    document
        .getElementById(
            id
        )
        .textContent =
            value;
}


function formatConfidence(
    value
) {

    const number =
        Number(value);


    if (
        Number.isNaN(
            number
        )
    ) {

        return "—";
    }


    return `${number.toFixed(2)}%`;
}


function escapeHtml(
    value
) {

    if (
        value === null ||
        value === undefined ||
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