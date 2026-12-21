const applicantJobSelect =
    document.getElementById("applicantJobSelect");

const applicantList =
    document.getElementById("applicantList");

const applicantMessage =
    document.getElementById("applicantMessage");

let applicantRequestId = 0;


// Display messages

function showApplicantMessage(message, type) {

    applicantMessage.className = `alert alert-${type}`;

    applicantMessage.textContent = message;

    applicantMessage.hidden = false;

}


// Create HTML elements safely

function makeApplicantElement(tag, className, text = "") {

    const element = document.createElement(tag);

    element.className = className;

    element.textContent = text;

    return element;

}


// Send authenticated API requests

async function applicantRequest(url, method = "GET", body = null) {

    const options = {

        method: method,

        headers: {}

    };

    if (body !== null) {

        options.headers["Content-Type"] = "application/json";

        options.body = JSON.stringify(body);

    }

    const response = await authenticatedFetch(url, options);

    if (!response.ok) {

        const data = await response.json().catch(() => ({}));

        const message = data.detail ||
            Object.entries(data)
                .map(([field, errors]) => `${field}: ${errors}`)
                .join(" | ") ||
            "Request failed.";

        throw new Error(message);

    }

    return response;

}


// Update statistics

function updateApplicantStats(applications) {

    setValue("applicantTotal", applications.length);

    setValue(
        "applicantPending",
        applications.filter(app => app.status === "pending").length
    );

    setValue(
        "applicantShortlisted",
        applications.filter(app => app.status === "shortlisted").length
    );

    setValue(
        "applicantSelected",
        applications.filter(app => app.status === "selected").length
    );

    setValue(
        "applicantRejected",
        applications.filter(app => app.status === "rejected").length
    );

}


// Create action button

function makeApplicantButton(text, className, action) {

    const button = makeApplicantElement(
        "button",
        className,
        text
    );

    button.type = "button";

    button.addEventListener("click", async function () {

        const actions = button.closest(".applicant-actions");

        const buttons = actions.querySelectorAll("button");

        buttons.forEach(btn => btn.disabled = true);

        try {

            await action();

        } catch (error) {

            showApplicantMessage(error.message, "danger");

            console.error(error);

        } finally {

            buttons.forEach(btn => btn.disabled = false);

        }

    });

    return button;

}


// Create applicant card

function createApplicantCard(application) {

    const card = makeApplicantElement(
        "div",
        "applicant-card"
    );

    const header = makeApplicantElement(
        "div",
        "d-flex flex-wrap align-items-center gap-3"
    );

    const avatar = makeApplicantElement(
        "div",
        "applicant-avatar"
    );

    avatar.innerHTML = '<i class="bi bi-person"></i>';

    header.appendChild(avatar);

    const information = makeApplicantElement(
        "div",
        "flex-grow-1"
    );

    information.appendChild(
        makeApplicantElement(
            "h5",
            "applicant-name",
            application.student_name
        )
    );

    const appliedDate = new Date(
        application.applied_at
    ).toLocaleDateString("en-IN");

    information.appendChild(
        makeApplicantElement(
            "p",
            "applicant-info mb-0",
            `Applied on: ${appliedDate}`
        )
    );

    header.appendChild(information);

    header.appendChild(
        makeApplicantElement(
            "span",
            `status-badge status-${application.status}`,
            application.status
        )
    );

    card.appendChild(header);

    const actions = makeApplicantElement(
        "div",
        "applicant-actions"
    );


    // Download resume button

    actions.appendChild(
        makeApplicantButton(
            "Download Resume",
            "btn btn-outline-primary",
            () => downloadApplicantResume(application)
        )
    );


    // Pending applications

    if (application.status === "pending") {

        actions.appendChild(
            makeApplicantButton(
                "Shortlist",
                "btn btn-primary",
                () => updateApplicantStatus(
                    application,
                    "shortlisted"
                )
            )
        );

        actions.appendChild(
            makeApplicantButton(
                "Reject",
                "btn btn-outline-danger",
                () => updateApplicantStatus(
                    application,
                    "rejected"
                )
            )
        );

    }


    // Shortlisted applications

    else if (application.status === "shortlisted") {

        actions.appendChild(
            makeApplicantButton(
                "Select",
                "btn btn-success",
                () => updateApplicantStatus(
                    application,
                    "selected"
                )
            )
        );

        actions.appendChild(
            makeApplicantButton(
                "Reject",
                "btn btn-outline-danger",
                () => updateApplicantStatus(
                    application,
                    "rejected"
                )
            )
        );

    }


    // Final application decisions

    else {

        actions.appendChild(
            makeApplicantElement(
                "span",
                "text-secondary small",
                "Decision finalized"
            )
        );

    }

    card.appendChild(actions);

    return card;

}


// Load applicants for selected job

async function loadApplicants() {

    const requestId = ++applicantRequestId;

    const jobId = applicantJobSelect.value;

    applicantList.replaceChildren();

    updateApplicantStats([]);

    if (!jobId) {

        applicantList.appendChild(
            makeApplicantElement(
                "p",
                "text-secondary",
                "Select a job to view applicants."
            )
        );

        return;

    }

    applicantList.appendChild(
        makeApplicantElement(
            "p",
            "text-secondary",
            "Loading applicants..."
        )
    );

    try {

        const response = await applicantRequest(
            `/api/applications/job/${jobId}/applicants/`
        );

        const data = await response.json();

        if (requestId !== applicantRequestId) {

            return;

        }

        const applications = Array.isArray(data)
            ? data
            : data.results;

        applicantList.replaceChildren();

        updateApplicantStats(applications);

        if (applications.length === 0) {

            applicantList.appendChild(
                makeApplicantElement(
                    "p",
                    "text-secondary",
                    "No students have applied for this job yet."
                )
            );

            return;

        }

        applications.forEach(application => {

            applicantList.appendChild(
                createApplicantCard(application)
            );

        });

    } catch (error) {

        if (requestId !== applicantRequestId) {

            return;

        }

        applicantList.replaceChildren();

        showApplicantMessage(error.message, "danger");

        console.error(error);

    }

}


// Load recruiter's own jobs

async function loadApplicantJobs() {

    if (!sessionStorage.getItem("access_token") ||
        userRole !== "recruiter") {

        logout();

        return;

    }

    try {

        const response = await applicantRequest(
            "/api/jobs/my-jobs/"
        );

        const data = await response.json();

        const jobs = Array.isArray(data)
            ? data
            : data.results;

        applicantJobSelect.replaceChildren();

        const defaultOption = document.createElement("option");

        defaultOption.value = "";

        defaultOption.textContent = "Select a job";

        applicantJobSelect.appendChild(defaultOption);

        jobs.forEach(job => {

            const option = document.createElement("option");

            option.value = job.id;

            option.textContent =
                `${job.title} - ${job.company}` +
                (job.is_active ? "" : " (Inactive)");

            applicantJobSelect.appendChild(option);

        });

        if (jobs.length === 0) {

            applicantJobSelect.disabled = true;

            showApplicantMessage(
                "Create a job before managing applicants.",
                "info"
            );

            return;

        }

        applicantJobSelect.disabled = false;

        applicantJobSelect.value = jobs[0].id;

        await loadApplicants();

    } catch (error) {

        showApplicantMessage(error.message, "danger");

        console.error(error);

    }

}


// Update application status

async function updateApplicantStatus(application, newStatus) {

    const confirmed = window.confirm(
        `Change ${application.student_name}'s status to ${newStatus}?`
    );

    if (!confirmed) {

        return;

    }

    await applicantRequest(
        `/api/applications/${application.id}/status/`,
        "PATCH",
        {
            status: newStatus
        }
    );

    showApplicantMessage(
        `Application status updated to ${newStatus}.`,
        "success"
    );

    await loadApplicants();

}


// Download applicant resume

async function downloadApplicantResume(application) {

    const response = await applicantRequest(
        `/api/applications/${application.id}/resume/`
    );

    const blob = await response.blob();

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;

    const safeName = application.student_name.replace(
        /[^a-zA-Z0-9_-]/g,
        "_"
    );

    link.download = `${safeName}_Resume.pdf`;

    document.body.appendChild(link);

    link.click();

    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);

    showApplicantMessage(
        "Resume download started.",
        "success"
    );

}


// Detect job selection changes

applicantJobSelect.addEventListener("change", function () {

    applicantMessage.hidden = true;

    loadApplicants();

});


// Load jobs when page opens

loadApplicantJobs();