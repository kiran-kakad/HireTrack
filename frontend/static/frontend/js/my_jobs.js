const myJobsList = document.getElementById("myJobsList");

const myJobsMessage = document.getElementById("myJobsMessage");

const editJobForm = document.getElementById("editJobForm");

const editJobMessage = document.getElementById("editJobMessage");

const editModal = new bootstrap.Modal(
    document.getElementById("editJobModal")
);


// Display messages

function showMyJobsMessage(message, type, element = myJobsMessage) {

    element.className = `alert alert-${type}`;

    element.textContent = message;

    element.hidden = false;

}


// Convert API errors into readable text

function getJobError(data) {

    return data.detail ||
        Object.entries(data)
            .map(([field, errors]) => `${field}: ${errors}`)
            .join(" | ");

}


// Send authenticated API requests

async function jobRequest(url, method = "GET", body = null) {

    const options = {

        method: method,

        headers: {}

    };

    if (body !== null) {

        options.headers["Content-Type"] = "application/json";

        options.body = JSON.stringify(body);

    }

    const response = await authenticatedFetch(url, options);

    if (response.status === 204) {

        return null;

    }

    const data = await response.json();

    if (!response.ok) {

        throw new Error(getJobError(data));

    }

    return data;

}


// Create safe HTML elements

function makeJobElement(tag, className, text = "") {

    const element = document.createElement(tag);

    element.className = className;

    element.textContent = text;

    return element;

}


// Create action buttons

function makeJobButton(text, className, action) {

    const button = makeJobElement(
        "button",
        className,
        text
    );

    button.type = "button";

    button.addEventListener("click", async function () {

        button.disabled = true;

        try {

            await action();

        } catch (error) {

            showMyJobsMessage(error.message, "danger");

            console.error(error);

        } finally {

            button.disabled = false;

        }

    });

    return button;

}


// Create job management card

function createManageJobCard(job) {

    const card = makeJobElement("div", "manage-job-card");

    const header = makeJobElement(
        "div",
        "d-flex flex-wrap justify-content-between align-items-center gap-2"
    );

    header.appendChild(
        makeJobElement("h4", "manage-job-title", job.title)
    );

    header.appendChild(
        makeJobElement(
            "span",
            `status-badge ${job.is_active ? "job-active" : "job-inactive"}`,
            job.is_active ? "Active" : "Inactive"
        )
    );

    card.appendChild(header);

    card.appendChild(
        makeJobElement(
            "p",
            "manage-job-info",
            `${job.company} | ${job.location} | ${job.salary}`
        )
    );

    card.appendChild(
        makeJobElement(
            "p",
            "manage-job-info",
            `Job Type: ${job.job_type.replaceAll("_", " ")}`
        )
    );

    card.appendChild(
        makeJobElement(
            "p",
            "manage-job-info mb-0",
            `Skills: ${job.skills}`
        )
    );

    const actions = makeJobElement(
        "div",
        "manage-job-actions"
    );

    actions.appendChild(
        makeJobButton(
            "Edit",
            "btn btn-outline-primary",
            () => openEditModal(job)
        )
    );

    actions.appendChild(
        makeJobButton(
            job.is_active ? "Deactivate" : "Activate",
            job.is_active
                ? "btn btn-outline-warning"
                : "btn btn-outline-success",
            () => toggleJobStatus(job)
        )
    );

    actions.appendChild(
        makeJobButton(
            "Delete",
            "btn btn-outline-danger",
            () => deleteJob(job)
        )
    );

    card.appendChild(actions);

    return card;

}


// Load recruiter's jobs

async function loadMyJobs() {

    if (!sessionStorage.getItem("access_token") ||
        userRole !== "recruiter") {

        logout();

        return;

    }

    try {

        const data = await jobRequest("/api/jobs/my-jobs/");

        const jobs = Array.isArray(data)
            ? data
            : data.results;

        setValue("myTotalJobs", jobs.length);

        setValue(
            "myActiveJobs",
            jobs.filter(job => job.is_active).length
        );

        setValue(
            "myInactiveJobs",
            jobs.filter(job => !job.is_active).length
        );

        myJobsList.replaceChildren();

        if (jobs.length === 0) {

            myJobsList.appendChild(
                makeJobElement(
                    "p",
                    "text-secondary",
                    "You have not created any jobs yet."
                )
            );

            return;

        }

        jobs.forEach(job => {

            myJobsList.appendChild(
                createManageJobCard(job)
            );

        });

    } catch (error) {

        myJobsList.replaceChildren();

        showMyJobsMessage(error.message, "danger");

        console.error(error);

    }

}


// Open edit modal

function openEditModal(job) {

    editJobMessage.hidden = true;

    document.getElementById("editJobId").value = job.id;

    document.getElementById("editTitle").value = job.title;

    document.getElementById("editCompany").value = job.company;

    document.getElementById("editLocation").value = job.location;

    document.getElementById("editSalary").value = job.salary;

    document.getElementById("editJobType").value = job.job_type;

    document.getElementById("editSkills").value = job.skills;

    document.getElementById("editDescription").value = job.description;

    document.getElementById("editIsActive").checked = job.is_active;

    editModal.show();

}


// Save edited job

editJobForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const jobId = document.getElementById("editJobId").value;

    const button = editJobForm.querySelector(
        'button[type="submit"]'
    );

    const jobData = {

        title: document.getElementById("editTitle").value.trim(),

        company: document.getElementById("editCompany").value.trim(),

        location: document.getElementById("editLocation").value.trim(),

        salary: document.getElementById("editSalary").value.trim(),

        job_type: document.getElementById("editJobType").value,

        skills: document.getElementById("editSkills").value.trim(),

        description: document.getElementById("editDescription").value.trim(),

        is_active: document.getElementById("editIsActive").checked

    };

    button.disabled = true;

    button.textContent = "Saving...";

    editJobMessage.hidden = true;

    try {

        await jobRequest(
            `/api/jobs/${jobId}/update/`,
            "PATCH",
            jobData
        );

        editModal.hide();

        showMyJobsMessage(
            "Job updated successfully!",
            "success"
        );

        await loadMyJobs();

    } catch (error) {

        showMyJobsMessage(
            error.message,
            "danger",
            editJobMessage
        );

        console.error(error);

    } finally {

        button.disabled = false;

        button.textContent = "Save Changes";

    }

});


// Activate or deactivate job

async function toggleJobStatus(job) {

    await jobRequest(
        `/api/jobs/${job.id}/update/`,
        "PATCH",
        {
            is_active: !job.is_active
        }
    );

    showMyJobsMessage(
        job.is_active
            ? "Job deactivated successfully!"
            : "Job activated successfully!",
        "success"
    );

    await loadMyJobs();

}


// Delete job

async function deleteJob(job) {

    const confirmed = window.confirm(
        `Are you sure you want to delete "${job.title}"?`
    );

    if (!confirmed) {

        return;

    }

    await jobRequest(
        `/api/jobs/${job.id}/delete/`,
        "DELETE"
    );

    showMyJobsMessage(
        "Job deleted successfully!",
        "success"
    );

    await loadMyJobs();

}


// Load jobs when page opens

loadMyJobs();