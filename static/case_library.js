// ============================================================
// NETSAGE CASE LIBRARY
// ============================================================

let allCases = [];


// ============================================================
// INITIALIZATION
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    () => {
        loadLibrary();
    }
);


// ============================================================
// LOAD LIBRARY
// ============================================================

async function loadLibrary() {

    const grid =
        document.getElementById(
            "caseGrid"
        );

    console.log(
        "NetSage Case Library: loading cases..."
    );

    try {

        const response =
            await fetch(
                "/api/library/cases"
            );


        console.log(
            "Case Library API status:",
            response.status
        );


        if (!response.ok) {

            throw new Error(
                `HTTP ${response.status}`
            );
        }


        const result =
            await response.json();


        console.log(
            "Case Library API response:",
            result
        );


        if (
            !Array.isArray(
                result.cases
            )
        ) {

            throw new Error(
                "API response does not contain a valid cases array."
            );
        }


        allCases =
            result.cases;


        updateStats(
            allCases
        );


        populateFilters();


        renderCases(
            allCases
        );


        console.log(
            `NetSage Case Library: ${allCases.length} cases loaded successfully.`
        );

    }

    catch (error) {

        console.error(
            "NETSAGE CASE LIBRARY ERROR:",
            error
        );


        grid.innerHTML = `

            <div class="loading">

                Failed to load case library.

            </div>

        `;


        setText(
            "totalCases",
            "--"
        );

        setText(
            "ptCases",
            "--"
        );

        setText(
            "healthCases",
            "--"
        );

        setText(
            "visibleCases",
            "--"
        );
    }
}


// ============================================================
// STATS
// ============================================================

function updateStats(cases) {

    const total =
        cases.length;


    const packetTracer =
        cases.filter(
            item =>
                String(
                    item.case_id || ""
                )
                .startsWith(
                    "NS-PT-"
                )
        )
        .length;


    const healthCases =
        cases.filter(
            item =>
                !String(
                    item.case_id || ""
                )
                .startsWith(
                    "NS-PT-"
                )
        )
        .length;


    setText(
        "totalCases",
        total
    );


    setText(
        "ptCases",
        packetTracer
    );


    setText(
        "healthCases",
        healthCases
    );


    setText(
        "visibleCases",
        total
    );
}


// ============================================================
// POPULATE FILTERS
// ============================================================

function populateFilters() {

    populateSelect(
        "categoryFilter",
        getUniqueValues(
            "category"
        )
    );


    populateSelect(
        "layerFilter",
        getUniqueValues(
            "osi_layer"
        )
    );


    populateSelect(
        "conceptFilter",
        getUniqueValues(
            "concept"
        )
    );
}


// ============================================================
// UNIQUE VALUES
// ============================================================

function getUniqueValues(field) {

    return [
        ...new Set(
            allCases
                .map(
                    item =>
                        item[field]
                )
                .filter(
                    value =>
                        value !== null
                        &&
                        value !== undefined
                        &&
                        value !== ""
                )
        )
    ]
    .sort(
        (a, b) =>
            String(a)
            .localeCompare(
                String(b)
            )
    );
}


// ============================================================
// POPULATE SELECT
// ============================================================

function populateSelect(
    elementId,
    values
) {

    const select =
        document.getElementById(
            elementId
        );


    if (!select) {
        return;
    }


    // Preserve first default option
    const firstOption =
        select.options[0]
            ? select.options[0].cloneNode(true)
            : null;


    select.innerHTML =
        "";


    if (firstOption) {

        select.appendChild(
            firstOption
        );
    }


    values.forEach(
        value => {

            const option =
                document.createElement(
                    "option"
                );


            option.value =
                value;


            option.textContent =
                value;


            select.appendChild(
                option
            );
        }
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
        .trim()
        .toLowerCase();


    const category =
        document
        .getElementById(
            "categoryFilter"
        )
        .value;


    const layer =
        document
        .getElementById(
            "layerFilter"
        )
        .value;


    const concept =
        document
        .getElementById(
            "conceptFilter"
        )
        .value;


    const filtered =
        allCases.filter(
            networkCase => {

                const searchable = [

                    networkCase.case_id,
                    networkCase.case_name,
                    networkCase.category,
                    networkCase.symptom,
                    networkCase.expected_fault,
                    networkCase.osi_layer,
                    networkCase.concept

                ]
                .filter(Boolean)
                .join(" ")
                .toLowerCase();


                const matchesSearch =
                    !search
                    ||
                    searchable.includes(
                        search
                    );


                const matchesCategory =
                    !category
                    ||
                    networkCase.category
                    === category;


                const matchesLayer =
                    !layer
                    ||
                    networkCase.osi_layer
                    === layer;


                const matchesConcept =
                    !concept
                    ||
                    networkCase.concept
                    === concept;


                return (
                    matchesSearch
                    &&
                    matchesCategory
                    &&
                    matchesLayer
                    &&
                    matchesConcept
                );
            }
        );


    setText(
        "visibleCases",
        filtered.length
    );


    renderCases(
        filtered
    );
}


// ============================================================
// RENDER CASE CARDS
// ============================================================

function renderCases(cases) {

    const grid =
        document.getElementById(
            "caseGrid"
        );


    grid.innerHTML =
        "";


    if (!cases.length) {

        grid.innerHTML = `

            <div class="loading">

                No troubleshooting cases
                match the selected filters.

            </div>

        `;

        return;
    }


    cases.forEach(
        networkCase => {

            const card =
                document.createElement(
                    "article"
                );


            card.className =
                "case-card";


            const caseId =
                safe(
                    networkCase.case_id,
                    "Unknown"
                );


            const caseName =
                safe(
                    networkCase.case_name,
                    "Unnamed Case"
                );


            const category =
                safe(
                    networkCase.category,
                    "General"
                );


            const symptom =
                safe(
                    networkCase.symptom,
                    "No symptom description available."
                );


            const osiLayer =
                safe(
                    networkCase.osi_layer,
                    "Unknown Layer"
                );


            const concept =
                safe(
                    networkCase.concept,
                    "General"
                );


            const expectedFault =
                safe(
                    networkCase.expected_fault,
                    "Not specified"
                );


            card.innerHTML = `

                <div class="case-top">

                    <span class="case-id">
                        ${escapeHtml(caseId)}
                    </span>

                    <span class="category">
                        ${escapeHtml(category)}
                    </span>

                </div>


                <h3>

                    ${escapeHtml(caseName)}

                </h3>


                <p>

                    ${escapeHtml(symptom)}

                </p>


                <div class="tags">

                    <span class="tag">

                        ${escapeHtml(osiLayer)}

                    </span>


                    <span class="tag">

                        ${escapeHtml(concept)}

                    </span>

                </div>


                <div
                    class="fault-preview"
                    style="
                        margin-top:12px;
                        font-size:9px;
                        color:#8193a9;
                    "
                >

                    Expected fault:

                    <strong
                        style="
                            color:#b9c8d8;
                        "
                    >

                        ${escapeHtml(expectedFault)}

                    </strong>

                </div>


                <div class="case-actions">

                    <button
                        class="inspect"
                        type="button"
                        data-case-id="${escapeHtml(caseId)}"
                    >

                        View Case

                    </button>


                    <button
                        class="analyze"
                        type="button"
                        data-case-id="${escapeHtml(caseId)}"
                    >

                        Troubleshoot

                    </button>

                </div>

            `;


            const inspectButton =
                card.querySelector(
                    ".inspect"
                );


            const troubleshootButton =
                card.querySelector(
                    ".analyze"
                );


            inspectButton
            .addEventListener(
                "click",
                () => {
                    inspectCase(
                        caseId
                    );
                }
            );


            troubleshootButton
            .addEventListener(
                "click",
                () => {
                    troubleshootCase(
                        caseId
                    );
                }
            );


            grid.appendChild(
                card
            );
        }
    );
}


// ============================================================
// VIEW CASE
// ============================================================

function inspectCase(caseId) {

    window.open(
        `/api/case/${encodeURIComponent(caseId)}`,
        "_blank"
    );
}


// ============================================================
// TROUBLESHOOT CASE
// ============================================================

function troubleshootCase(caseId) {

    window.location.href =
        `/troubleshoot?case=${encodeURIComponent(caseId)}`;
}


// ============================================================
// EVENT LISTENERS
// ============================================================

const searchInput =
    document.getElementById(
        "searchInput"
    );


const categoryFilter =
    document.getElementById(
        "categoryFilter"
    );


const layerFilter =
    document.getElementById(
        "layerFilter"
    );


const conceptFilter =
    document.getElementById(
        "conceptFilter"
    );


if (searchInput) {

    searchInput.addEventListener(
        "input",
        applyFilters
    );
}


if (categoryFilter) {

    categoryFilter.addEventListener(
        "change",
        applyFilters
    );
}


if (layerFilter) {

    layerFilter.addEventListener(
        "change",
        applyFilters
    );
}


if (conceptFilter) {

    conceptFilter.addEventListener(
        "change",
        applyFilters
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


    element.textContent =
        value;
}


function safe(
    value,
    fallback
) {

    if (
        value === null
        ||
        value === undefined
        ||
        value === ""
    ) {

        return fallback;
    }


    return String(
        value
    );
}


// ============================================================
// BASIC HTML ESCAPING
// ============================================================

function escapeHtml(value) {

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