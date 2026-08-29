// ============================================================
// NETSAGE DASHBOARD
// ============================================================


// ============================================================
// INITIALIZATION
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    () => {

        loadDashboard();

    }
);


// ============================================================
// LOAD DASHBOARD DATA
// ============================================================

async function loadDashboard() {

    try {

        const response =
            await fetch(
                "/api/dashboard"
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
                "Unable to load dashboard."
            );
        }


        renderDashboard(
            result.data
        );

    }

    catch (error) {

        console.error(
            "NetSage dashboard error:",
            error
        );


        const table =
            document.getElementById(
                "reviewTable"
            );


        if (table) {

            table.innerHTML = `

                <tr>

                    <td
                        colspan="8"
                        class="empty-state"
                    >

                        Unable to load dashboard data.

                    </td>

                </tr>

            `;
        }
    }
}


// ============================================================
// RENDER MAIN DASHBOARD
// ============================================================

function renderDashboard(data) {

    // --------------------------------------------------------
    // KPI
    // --------------------------------------------------------

    setText(
        "totalCases",
        data.total_cases
    );


    setText(
        "totalReviews",
        data.total_reviews
    );


    setText(
        "reviewRate",
        `${data.review_rate}% of case library reviewed`
    );


    setText(
        "agreementRate",
        `${data.agreement_rate}%`
    );


    setText(
        "corrections",
        data.corrections
    );


    setText(
        "bannerCorrections",
        data.corrections
    );


    // --------------------------------------------------------
    // REVIEW COUNTS
    // --------------------------------------------------------

    setText(
        "accepted",
        data.accepted
    );


    setText(
        "edited",
        data.edited
    );


    setText(
        "rejected",
        data.rejected
    );


    setText(
        "reviewTotalDonut",
        data.total_reviews
    );


    // --------------------------------------------------------
    // CHARTS
    // --------------------------------------------------------

    renderConcepts(
        data.concepts || []
    );


    renderDonut(
        data
    );


    // --------------------------------------------------------
    // REVIEW HISTORY
    // --------------------------------------------------------

    renderReviews(
        data.recent_reviews || []
    );
}


// ============================================================
// CONCEPT DISTRIBUTION
// ============================================================

function renderConcepts(concepts) {

    const container =
        document.getElementById(
            "conceptChart"
        );


    if (!container) {
        return;
    }


    container.innerHTML =
        "";


    if (!concepts.length) {

        container.innerHTML = `

            <div class="empty-state">

                No case distribution available.

            </div>

        `;

        return;
    }


    const maximum =
        Math.max(
            ...concepts.map(
                item =>
                    Number(item.count)
                    || 0
            )
        );


    concepts.forEach(
        item => {

            const count =
                Number(
                    item.count
                )
                || 0;


            const percentage =
                maximum > 0
                    ? (
                        count /
                        maximum
                    ) * 100
                    : 0;


            const wrapper =
                document.createElement(
                    "div"
                );


            wrapper.className =
                "bar-item";


            wrapper.innerHTML = `

                <div class="bar-label">

                    <span>
                        ${escapeHtml(item.name)}
                    </span>

                    <strong>
                        ${count}
                    </strong>

                </div>


                <div class="bar-track">

                    <div
                        class="bar-fill"
                        style="width:${percentage}%"
                    >
                    </div>

                </div>

            `;


            container.appendChild(
                wrapper
            );
        }
    );
}


// ============================================================
// DONUT CHART
// ============================================================

function renderDonut(data) {

    const donut =
        document.getElementById(
            "donut"
        );


    if (!donut) {
        return;
    }


    const accepted =
        Number(
            data.accepted
        )
        || 0;


    const edited =
        Number(
            data.edited
        )
        || 0;


    const rejected =
        Number(
            data.rejected
        )
        || 0;


    const total =
        accepted
        +
        edited
        +
        rejected;


    if (total === 0) {

        donut.style.background =
            "rgba(255,255,255,.06)";

        return;
    }


    const acceptAngle =
        accepted
        /
        total
        *
        360;


    const editAngle =
        edited
        /
        total
        *
        360;


    const editEnd =
        acceptAngle
        +
        editAngle;


    donut.style.background = `

        conic-gradient(

            #22c55e
            0deg
            ${acceptAngle}deg,

            #f59e0b
            ${acceptAngle}deg
            ${editEnd}deg,

            #ef4444
            ${editEnd}deg
            360deg

        )

    `;
}


// ============================================================
// REVIEW HISTORY
// ============================================================

function renderReviews(reviews) {

    const table =
        document.getElementById(
            "reviewTable"
        );


    if (!table) {
        return;
    }


    table.innerHTML =
        "";


    if (!reviews.length) {

        table.innerHTML = `

            <tr>

                <td
                    colspan="8"
                    class="empty-state"
                >

                    No human reviews recorded yet.

                </td>

            </tr>

        `;

        return;
    }


    reviews.forEach(
        review => {

            const row =
                document.createElement(
                    "tr"
                );


            const verdict =
                String(
                    review.human_verdict
                    || ""
                )
                .toUpperCase();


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


            const evidenceVerified =
                String(
                    review.evidence_verified
                )
                .toLowerCase()
                === "true";


            const comment =
                review.correction_reason
                ||
                "No review comment provided.";


            const reviewer =
                review.reviewer
                ||
                "Human Reviewer";


            row.innerHTML = `

                <td>

                    <strong class="case-code">

                        ${escapeHtml(
                            review.case_id
                        )}

                    </strong>

                </td>


                <td>

                    ${escapeHtml(
                        review.ai_root_cause
                    )}

                </td>


                <td>

                    ${formatConfidence(
                        review.ai_confidence
                    )}

                </td>


                <td>

                    <span
                        class="badge ${badgeClass}"
                    >

                        ${escapeHtml(
                            verdict
                        )}

                    </span>

                </td>


                <td>

                    ${escapeHtml(
                        review.human_final_diagnosis
                    )}

                </td>


                <td class="dashboard-comment-cell">

                    <div class="dashboard-comment">

                        ${escapeHtml(
                            comment
                        )}

                    </div>

                </td>


                <td>

                    ${
                        evidenceVerified
                        ? "✓ Verified"
                        : "Not verified"
                    }

                </td>


                <td>

                    ${escapeHtml(
                        reviewer
                    )}

                </td>

            `;


            table.appendChild(
                row
            );
        }
    );
}


// ============================================================
// HELPERS
// ============================================================

function setText(
    id,
    value
) {

    const element =
        document.getElementById(
            id
        );


    if (!element) {
        return;
    }


    if (
        value === null
        ||
        value === undefined
        ||
        value === ""
    ) {

        element.textContent =
            "—";

        return;
    }


    element.textContent =
        value;
}


// ============================================================
// CONFIDENCE
// ============================================================

function formatConfidence(
    value
) {

    const number =
        Number(
            value
        );


    if (
        Number.isNaN(
            number
        )
    ) {

        return "—";
    }


    if (
        Number.isInteger(
            number
        )
    ) {

        return `${number}%`;
    }


    return `${number.toFixed(2)}%`;
}


// ============================================================
// HTML ESCAPING
// ============================================================

function escapeHtml(
    value
) {

    if (
        value === null
        ||
        value === undefined
        ||
        value === ""
    ) {

        return "—";
    }


    return String(
        value
    )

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


// ============================================================
// AUTO REFRESH
// ============================================================

// Refresh periodically so newly saved human reviews
// appear without restarting NetSage.

setInterval(
    loadDashboard,
    30000
);