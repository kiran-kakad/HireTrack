const applicationList = document.getElementById("applicationList");

const applicationCount = document.getElementById("applicationCount");

const applicationMessage = document.getElementById("applicationMessage");

let allApplications = [];


// Display messages

function showApplicationMessage(message, type) {

    applicationMessage.className = `alert alert-${type}`;

    applicationMessage.textContent = message;

    applicationMessage.hidden = false;

}


// Format application date

function formatDate(date) {

    return new Date(date).toLocaleDateString("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric"
    });

}


// Update summary cards

function updateSummary() {

    document.getElementById("applicationTotal").textContent =
        allApplications.length;

    document.getElementById("applicationShortlisted").textContent =
        allApplications.filter(
            app => app.status === "shortlisted"
        ).length;

    document.getElementById("applicationSelected").textContent =
        allApplications.filter(
            app => app.status === "selected"
        ).length;

}


// Create table cell

function createCell(value, className = "") {

    const cell = document.createElement("td");

    cell.textContent = value;

    cell.className = className;

    return cell;

}


// Display applications

function renderApplications(applications) {

    applicationList.replaceChildren();

    applicationCount.textContent =
        `${applications.length} applications found`;

    if (applications.length === 0) {

        const row = document.createElement("tr");

        const cell = createCell(
            "No applications found.",
            "text-center text-secondary py-4"
        );

        cell.colSpan = 4;

        row.appendChild(cell);

        applicationList.appendChild(row);

        return;

    }

    applications.forEach(function (application) {

        const row = document.createElement("tr");

        row.appendChild(
            createCell(
                application.job_title,
                "application-job-title"
            )
        );

        row.appendChild(
            createCell(application.company)
        );

        row.appendChild(
            createCell(formatDate(application.applied_at))
        );

        const statusCell = document.createElement("td");

        const status = document.createElement("span");

        status.className =
            `status-badge status-${application.status}`;

        status.textContent = application.status;

        statusCell.appendChild(status);

        row.appendChild(statusCell);

        applicationList.appendChild(row);

    });

}


// Fetch applications from backend

async function loadApplications() {

    if (!sessionStorage.getItem("access_token") ||
        userRole !== "student") {

        logout();

        return;

    }

    applicationMessage.hidden = true;

    applicationCount.textContent = "Loading applications...";

    try {

        const response = await authenticatedFetch(
            "/api/applications/my-applications/"
        );

        if (!response.ok) {

            throw new Error("Unable to load applications");

        }

        const data = await response.json();

        allApplications = Array.isArray(data)
            ? data
            : data.results;

        updateSummary();

        filterApplications();

    } catch (error) {

        applicationCount.textContent = "";

        showApplicationMessage(
            "Unable to load applications. Please try again.",
            "danger"
        );

        console.error(error);

    }

}


// Filter applications by status

function filterApplications() {

    const selectedStatus =
        document.getElementById("statusFilter").value;

    if (!selectedStatus) {

        renderApplications(allApplications);

        return;

    }

    const filteredApplications = allApplications.filter(
        application => application.status === selectedStatus
    );

    renderApplications(filteredApplications);

}


// Detect filter changes

document.getElementById("statusFilter")
    .addEventListener("change", filterApplications);


// Load applications when page opens

loadApplications();