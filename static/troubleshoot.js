// ============================================================
// NETSAGE TROUBLESHOOTING FRONTEND
// AI ANALYSIS -> HUMAN REVIEW
// ============================================================

let selectedCaseId = null;
let currentDiagnosis = null;
let selectedVerdict = null;


// ============================================================
// INITIALIZATION
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    () => {
        loadCases();
    }
);


// ============================================================
// LOAD CASES
// ============================================================

async function loadCases() {

    const select =
        document.getElementById(
            "caseSelect"
        );

    const analyzeButton =
        document.getElementById(
            "analyzeButton"
        );


    try {

        console.log(
            "NetSage: loading cases..."
        );


        const response =
            await fetch(
                "/api/cases"
            );


        if (!response.ok) {

            throw new Error(
                `HTTP ${response.status}`
            );
        }


        const result =
            await response.json();


        if (
            !Array.isArray(
                result.cases
            )
        ) {

            throw new Error(
                "Invalid case list response."
            );
        }


        select.innerHTML = `
            <option value="">
                Select a troubleshooting case...
            </option>
        `;


        result.cases.forEach(
            networkCase => {

                const option =
                    document.createElement(
                        "option"
                    );


                option.value =
                    networkCase.case_id;


                option.textContent =
                    `${networkCase.case_id} — ${networkCase.case_name}`;


                select.appendChild(
                    option
                );
            }
        );


        analyzeButton.disabled =
            true;


        console.log(
            `NetSage: ${result.cases.length} cases loaded.`
        );


        // ----------------------------------------------------
        // CASE LIBRARY LINK SUPPORT
        // /troubleshoot?case=NS-PT-30
        // ----------------------------------------------------

        const params =
            new URLSearchParams(
                window.location.search
            );


        const requestedCase =
            params.get(
                "case"
            );


        if (requestedCase) {

            const exists =
                result.cases.some(
                    item =>
                        item.case_id
                        === requestedCase
                );


            if (exists) {

                select.value =
                    requestedCase;


                await loadSelectedCase(
                    requestedCase
                );
            }
        }

    }

    catch (error) {

        console.error(
            "NetSage case loading error:",
            error
        );


        select.innerHTML = `
            <option value="">
                Failed to load cases
            </option>
        `;


        analyzeButton.disabled =
            true;
    }
}


// ============================================================
// CASE SELECTION
// ============================================================

document
.getElementById(
    "caseSelect"
)
.addEventListener(
    "change",
    async function () {

        const caseId =
            this.value;


        if (!caseId) {

            selectedCaseId =
                null;

            currentDiagnosis =
                null;

            selectedVerdict =
                null;


            document
            .getElementById(
                "analyzeButton"
            )
            .disabled =
                true;


            hideElement(
                "caseOverview"
            );

            hideElement(
                "evidencePanel"
            );

            hideElement(
                "analysisArea"
            );

            hideElement(
                "reviewForm"
            );

            hideElement(
                "reviewSuccess"
            );


            return;
        }


        await loadSelectedCase(
            caseId
        );
    }
);


// ============================================================
// LOAD SELECTED CASE
// ============================================================

async function loadSelectedCase(
    caseId
) {

    selectedCaseId =
        caseId;

    currentDiagnosis =
        null;

    selectedVerdict =
        null;


    document
    .getElementById(
        "analyzeButton"
    )
    .disabled =
        false;


    hideElement(
        "analysisArea"
    );

    hideElement(
        "reviewForm"
    );

    hideElement(
        "reviewSuccess"
    );


    try {

        const response =
            await fetch(
                `/api/case/${encodeURIComponent(caseId)}`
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
                "Unable to load case."
            );
        }


        const networkCase =
            result.case;


        setText(
            "symptomText",
            networkCase.symptom
        );


        setText(
            "topologyText",
            networkCase.topology_or_environment
            ||
            networkCase.topology
        );


        setText(
            "conceptText",
            networkCase.concept_tag
            ||
            networkCase.concept
        );


        setText(
            "layerText",
            networkCase.osi_layer
        );


        setText(
            "evidenceText",
            networkCase.evidence
            ||
            "No CLI evidence available."
        );


        showElement(
            "caseOverview"
        );


        showElement(
            "evidencePanel"
        );

    }

    catch (error) {

        console.error(
            "NetSage case detail error:",
            error
        );


        alert(
            "Unable to load this case.\n\n"
            +
            error.message
        );
    }
}


// ============================================================
// RUN AI ANALYSIS
// ============================================================

document
.getElementById(
    "analyzeButton"
)
.addEventListener(
    "click",
    async function () {

        if (!selectedCaseId) {

            alert(
                "Select a network case first."
            );

            return;
        }


        const button =
            this;


        button.disabled =
            true;


        button.textContent =
            "Analyzing...";


        showElement(
            "loadingBox"
        );


        hideElement(
            "analysisArea"
        );


        hideElement(
            "reviewSuccess"
        );


        try {

            const response =
                await fetch(
                    `/api/diagnose/${encodeURIComponent(selectedCaseId)}`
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
                    "NetSage analysis failed."
                );
            }


            currentDiagnosis =
                result;


            renderAnalysis(
                result
            );


            hideElement(
                "loadingBox"
            );


            showElement(
                "analysisArea"
            );


            document
            .getElementById(
                "analysisArea"
            )
            .scrollIntoView({
                behavior:
                    "smooth",

                block:
                    "start"
            });

        }

        catch (error) {

            hideElement(
                "loadingBox"
            );


            console.error(
                "NetSage analysis error:",
                error
            );


            alert(
                "Analysis failed.\n\n"
                +
                error.message
            );
        }

        finally {

            button.disabled =
                false;


            button.textContent =
                "◇ Run Analysis";
        }
    }
);


// ============================================================
// RENDER AI ANALYSIS
// ============================================================

function renderAnalysis(
    result
) {

    const ai =
        result.ai_analysis
        ||
        {};


    const support =
        result.deterministic_support
        ||
        {};


    const human =
        result.human_review
        ||
        {};


    // --------------------------------------------------------
    // AI
    // --------------------------------------------------------

    setText(
        "aiRootCause",
        ai.root_cause
    );


    setText(
        "aiConfidence",
        formatConfidence(
            ai.confidence
        )
    );


    setConfidenceBar(
        "aiConfidenceBar",
        ai.confidence
    );


    setText(
        "aiLayer",
        ai.osi_layer
    );


    setText(
        "aiConcept",
        ai.concept
    );


    setText(
        "referenceCase",
        ai.matched_reference_case
    );


    setText(
        "reviewPriority",
        human.review_priority
    );


    setText(
        "aiCommand",
        ai.next_command
    );


    setText(
        "aiFix",
        ai.recommended_fix
    );


    renderAIEvidence(
        ai.evidence
    );


    // --------------------------------------------------------
    // SUPPORTING RULE CHECK
    // --------------------------------------------------------

    setText(
        "ruleCheck",
        support.primary_check
        ||
        "No deterministic rule"
    );


    setText(
        "ruleFinding",
        support.finding
        ||
        "No supporting finding"
    );


    setText(
        "ruleConfidence",
        formatConfidence(
            support.confidence
        )
    );


    // Reset review UI
    selectedVerdict =
        null;


    hideElement(
        "reviewForm"
    );


    hideElement(
        "reviewSuccess"
    );
}


// ============================================================
// AI EVIDENCE
// ============================================================

function renderAIEvidence(
    evidence
) {

    const container =
        document.getElementById(
            "aiEvidenceList"
        );


    container.innerHTML =
        "";


    if (
        !Array.isArray(evidence)
        ||
        evidence.length === 0
    ) {

        container.innerHTML = `
            <div class="evidence-entry">
                No specific evidence lines were returned by the AI.
            </div>
        `;

        return;
    }


    evidence.forEach(
        item => {

            const element =
                document.createElement(
                    "div"
                );


            element.className =
                "evidence-entry";


            element.textContent =
                item;


            container.appendChild(
                element
            );
        }
    );
}


// ============================================================
// HUMAN REVIEW BUTTONS
// ============================================================

document
.querySelectorAll(
    ".review-button"
)
.forEach(
    button => {

        button.addEventListener(
            "click",
            function () {

                if (!currentDiagnosis) {

                    alert(
                        "Run NetSage analysis first."
                    );

                    return;
                }


                selectedVerdict =
                    this.dataset.verdict;


                setText(
                    "selectedVerdict",
                    selectedVerdict
                );


                const aiDiagnosis =
                    currentDiagnosis
                    ?.ai_analysis
                    ?.root_cause
                    ||
                    "";


                const ruleSuggestion =
                    currentDiagnosis
                    ?.deterministic_support
                    ?.finding
                    ||
                    "";


                const diagnosisInput =
                    document.getElementById(
                        "finalDiagnosis"
                    );


                const reasonInput =
                    document.getElementById(
                        "reviewReason"
                    );


                // --------------------------------------------
                // ACCEPT
                // --------------------------------------------

                if (
                    selectedVerdict
                    === "ACCEPT"
                ) {

                    diagnosisInput.value =
                        aiDiagnosis;


                    reasonInput.value =
                        "AI troubleshooting diagnosis accepted after reviewing the supplied CLI evidence.";
                }


                // --------------------------------------------
                // EDIT
                // --------------------------------------------

                else if (
                    selectedVerdict
                    === "EDIT"
                ) {

                    // Rule finding is a suggestion only.
                    diagnosisInput.value =
                        ruleSuggestion
                        ||
                        aiDiagnosis;


                    reasonInput.value =
                        "";
                }


                // --------------------------------------------
                // REJECT
                // --------------------------------------------

                else {

                    // Again: support only, human can overwrite.
                    diagnosisInput.value =
                        ruleSuggestion;


                    reasonInput.value =
                        "";
                }


                showElement(
                    "reviewForm"
                );


                hideElement(
                    "reviewSuccess"
                );


                document
                .getElementById(
                    "reviewForm"
                )
                .scrollIntoView({
                    behavior:
                        "smooth",

                    block:
                        "nearest"
                });
            }
        );
    }
);


// ============================================================
// SAVE REVIEW
// ============================================================

document
.getElementById(
    "saveReviewButton"
)
.addEventListener(
    "click",
    async function () {

        if (
            !selectedCaseId
            ||
            !selectedVerdict
        ) {

            alert(
                "Choose Accept, Edit, or Reject first."
            );

            return;
        }


        const finalDiagnosis =
            document
            .getElementById(
                "finalDiagnosis"
            )
            .value
            .trim();


        const reason =
            document
            .getElementById(
                "reviewReason"
            )
            .value
            .trim();


        const evidenceVerified =
            document
            .getElementById(
                "evidenceVerified"
            )
            .checked;


        const reviewer =
            document
            .getElementById(
                "reviewer"
            )
            .value
            .trim()
            ||
            "Human Reviewer";


        if (!finalDiagnosis) {

            alert(
                "Enter the final human diagnosis."
            );

            return;
        }


        if (
            (
                selectedVerdict
                === "EDIT"
                ||
                selectedVerdict
                === "REJECT"
            )
            &&
            !reason
        ) {

            alert(
                "Explain why the AI diagnosis was changed or rejected."
            );

            return;
        }


        const payload = {

            case_id:
                selectedCaseId,

            verdict:
                selectedVerdict,

            final_diagnosis:
                finalDiagnosis,

            correction:
                selectedVerdict
                === "ACCEPT"
                    ? ""
                    : finalDiagnosis,

            reason:
                reason,

            evidence_verified:
                evidenceVerified,

            reviewer:
                reviewer
        };


        const button =
            this;


        button.disabled =
            true;


        button.textContent =
            "Saving Review...";


        try {

            const response =
                await fetch(
                    "/api/review",
                    {

                        method:
                            "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(
                                payload
                            )
                    }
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
                    "Unable to save review."
                );
            }


            hideElement(
                "reviewForm"
            );


            showElement(
                "reviewSuccess"
            );


            console.log(
                "NetSage review saved:",
                result
            );

        }

        catch (error) {

            console.error(
                "NetSage review error:",
                error
            );


            alert(
                "Failed to save review.\n\n"
                +
                error.message
            );
        }

        finally {

            button.disabled =
                false;


            button.textContent =
                "Save Human Review";
        }
    }
);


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
        value === undefined
        ||
        value === null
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


function formatConfidence(
    value
) {

    if (
        value === undefined
        ||
        value === null
        ||
        value === ""
    ) {

        return "—";
    }


    const numeric =
        Number(value);


    if (
        Number.isNaN(
            numeric
        )
    ) {

        return "—";
    }


    if (
        Number.isInteger(
            numeric
        )
    ) {

        return `${numeric}%`;
    }


    return `${numeric.toFixed(2)}%`;
}


function setConfidenceBar(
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


    let numeric =
        Number(value);


    if (
        Number.isNaN(
            numeric
        )
    ) {

        numeric =
            0;
    }


    numeric =
        Math.max(
            0,
            Math.min(
                100,
                numeric
            )
        );


    element.style.width =
        `${numeric}%`;
}


function showElement(
    id
) {

    const element =
        document.getElementById(
            id
        );


    if (element) {

        element
        .classList
        .remove(
            "hidden"
        );
    }
}


function hideElement(
    id
) {

    const element =
        document.getElementById(
            id
        );


    if (element) {

        element
        .classList
        .add(
            "hidden"
        );
    }
}