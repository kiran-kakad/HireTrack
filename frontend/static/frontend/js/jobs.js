const jobList = document.getElementById("jobList");

const jobCount = document.getElementById("jobCount");

const jobMessage = document.getElementById("jobMessage");

let appliedJobIds = new Set();

let applyingJobIds = new Set();

let jobRequestId = 0;


// Display messages

function showJobMessage(message, type) {

    jobMessage.className = `alert alert-${type}`;

    jobMessage.textContent = message;

    jobMessage.hidden = false;

}


// Create a safe HTML element

function createElement(tag, className, text = "") {

    const element = document.createElement(tag);

    element.className = className;

    element.textContent = text;

    return element;

}


// Set Applied button

function setAppliedButton(button) {

    button.textContent = "Applied";

    button.className = "btn btn-success w-100";

    button.disabled = true;

}


// Fetch previously applied jobs

async function loadAppliedJobs() {

    const response = await authenticatedFetch(
        "/api/applications/my-applications/"
    );

    if (!response.ok) {

        throw new Error("Unable to load application history");

    }

    const data = await response.json();

    const applications = Array.isArray(data)
        ? data
        : data.results;

    return new Set(
        applications.map(application => Number(application.job))
    );

}


// Create job card

function createJobCard(job) {

    const column = createElement(
        "div",
        "col-md-6 col-xl-4"
    );

    const card = createElement("div", "job-card");

    const icon = createElement(
        "div",
        "job-company-icon"
    );

    icon.innerHTML = '<i class="bi bi-building"></i>';

    card.appendChild(icon);

    card.appendChild(
        createElement("h4", "job-title", job.title)
    );

    card.appendChild(
        createElement("p", "job-company", job.company)
    );

    card.appendChild(
        createElement(
            "p",
            "job-details",
            `Location: ${job.location}`
        )
    );

    card.appendChild(
        createElement(
            "p",
            "job-details",
            `Salary: ${job.salary}`
        )
    );

    card.appendChild(
        createElement(
            "p",
            "job-type",
            job.job_type.replaceAll("_", " ")
        )
    );

    card.appendChild(
        createElement(
            "p",
            "job-description",
            job.description
        )
    );

    card.appendChild(
        createElement(
            "div",
            "job-skills",
            `Skills: ${job.skills}`
        )
    );

    const button = createElement(
        "button",
        "btn btn-primary w-100",
        "Apply Now"
    );

    button.type = "button";

    button.dataset.jobId = job.id;


    // Check whether student already applied

    if (appliedJobIds.has(Number(job.id))) {

        setAppliedButton(button);

    } else if (applyingJobIds.has(Number(job.id))) {

        button.disabled = true;

        button.textContent = "Applying...";

    }

    button.addEventListener("click", function () {

        applyForJob(job.id, button);

    });

    card.appendChild(button);

    column.appendChild(card);

    return column;

}


// Update visible application buttons

function updateJobButtons(jobId, applied) {

    const buttons = jobList.querySelectorAll(
        `button[data-job-id="${Number(jobId)}"]`
    );

    buttons.forEach(button => {

        if (applied) {

            setAppliedButton(button);

        } else {

            button.disabled = false;

            button.textContent = "Apply Now";

            button.className = "btn btn-primary w-100";

        }

    });

}


// Fetch jobs from backend

async function loadJobs() {

    if (!sessionStorage.getItem("access_token") ||
        userRole !== "student") {

        logout();

        return;

    }

    const requestId = ++jobRequestId;

    const search = document.getElementById("jobSearch")
        .value.trim();

    const location = document.getElementById("jobLocation")
        .value.trim();

    const jobType = document.getElementById("jobType")
        .value;

    const params = new URLSearchParams();

    if (search) {

        params.set("search", search);

    }

    if (location) {

        params.set("location", location);

    }

    if (jobType) {

        params.set("job_type", jobType);

    }

    jobList.replaceChildren();

    jobCount.textContent = "Loading jobs...";

    jobMessage.hidden = true;

    try {

        // Load jobs and application history together

        const [response, existingAppliedIds] = await Promise.all([

            authenticatedFetch(
                `/api/jobs/?${params.toString()}`
            ),

            loadAppliedJobs()

        ]);

        if (!response.ok) {

            throw new Error("Unable to load jobs");

        }

        const data = await response.json();

        if (requestId !== jobRequestId) {

            return;

        }

        existingAppliedIds.forEach(id => {

            appliedJobIds.add(id);

        });

        const jobs = Array.isArray(data)
            ? data
            : data.results;

        jobCount.textContent = `${jobs.length} jobs found`;

        if (jobs.length === 0) {

            showJobMessage(
                "No matching jobs found.",
                "info"
            );

            return;

        }

        jobs.forEach(function (job) {

            jobList.appendChild(
                createJobCard(job)
            );

        });

    } catch (error) {

        if (requestId !== jobRequestId) {

            return;

        }

        jobCount.textContent = "";

        showJobMessage(
            "Unable to load jobs or application history. Please try again.",
            "danger"
        );

        console.error(error);

    }

}


// Apply for a job

async function applyForJob(jobId, button) {

    jobId = Number(jobId);

    if (appliedJobIds.has(jobId)) {

        setAppliedButton(button);

        return;

    }

    if (applyingJobIds.has(jobId)) {

        return;

    }

    applyingJobIds.add(jobId);

    button.disabled = true;

    button.textContent = "Applying...";

    jobMessage.hidden = true;

    try {

        const response = await authenticatedFetch(
            "/api/applications/apply/",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    job: jobId
                })
            }
        );

        const data = await response.json();

        if (response.ok) {

            // Remember the newly applied job

            appliedJobIds.add(jobId);

            setAppliedButton(button);

            updateJobButtons(jobId, true);

            showJobMessage(
                "Application submitted successfully!",
                "success"
            );

        } else {

            const errorMessage = data.detail ||
                Object.values(data).flat().join(" | ");

            showJobMessage(
                errorMessage,
                "danger"
            );

            // Recheck application history

            const existingAppliedIds = await loadAppliedJobs();

            existingAppliedIds.forEach(id => {

                appliedJobIds.add(id);

            });

        }

    } catch (error) {

        showJobMessage(
            "Unable to confirm application. Refresh the page before trying again.",
            "danger"
        );

        console.error(error);

    } finally {

        applyingJobIds.delete(jobId);

        if (appliedJobIds.has(jobId)) {

            setAppliedButton(button);

            updateJobButtons(jobId, true);

        } else {

            button.disabled = false;

            button.textContent = "Apply Now";

            updateJobButtons(jobId, false);

        }

    }

}


// Search form submission

document.getElementById("jobSearchForm")
    .addEventListener("submit", function (event) {

        event.preventDefault();

        loadJobs();

    });


// Load jobs when page opens

loadJobs();