const accessToken = sessionStorage.getItem("access_token");

const userRole = sessionStorage.getItem("user_role");

const requiredRole = document.body.dataset.role;


// Update HTML element values

function setValue(id, value) {

    const element = document.getElementById(id);

    if (element) {

        element.textContent = value ?? "--";

    }

}


// Display dashboard errors

function showDashboardError(message) {

    const element = document.getElementById(
        "dashboardMessage"
    );

    element.className = "alert alert-danger";

    element.textContent = message;

    element.hidden = false;

}


// Update application statistics

function updateApplicationStats(stats) {

    setValue(
        "totalApplications",
        stats.total_applications
    );

    setValue(
        "pendingApplications",
        stats.pending
    );

    setValue(
        "shortlistedApplications",
        stats.shortlisted
    );

    setValue(
        "selectedApplications",
        stats.selected
    );

    setValue(
        "rejectedApplications",
        stats.rejected
    );

}


// Load dashboard data

async function loadDashboard() {

    if (!sessionStorage.getItem("access_token")) {

        logout();

        return;

    }

    if (userRole !== requiredRole) {

        logout();

        return;

    }

    try {

        const response = await authenticatedFetch(
            `/api/${requiredRole}/dashboard/`
        );

        if (response.status === 403) {

            showDashboardError(
                "You do not have permission to access this dashboard."
            );

            return;

        }

        if (!response.ok) {

            throw new Error("Dashboard request failed");

        }

        const data = await response.json();

        setValue("headerUsername", data.username);

        setValue("welcomeUsername", data.username);


        // Student dashboard

        if (requiredRole === "student") {

            updateApplicationStats(data.statistics);

            setValue(
                "resumeStatus",
                data.has_resume
                    ? "Uploaded"
                    : "Not Uploaded"
            );

        }


        // Recruiter dashboard

        if (requiredRole === "recruiter") {

            setValue(
                "totalJobs",
                data.job_statistics.total_jobs
            );

            setValue(
                "activeJobs",
                data.job_statistics.active_jobs
            );

            setValue(
                "inactiveJobs",
                data.job_statistics.inactive_jobs
            );

            updateApplicationStats(
                data.application_statistics
            );

        }

    } catch (error) {

        if (!isLoggingOut) {

            showDashboardError(
                "Unable to load dashboard data. Please try again."
            );

            console.error(error);

        }

    }

}


// Connect logout button to auth.js

document.getElementById("logoutButton")
    .addEventListener("click", function () {

        logout();

    });


// Check authentication and role

if (!accessToken || userRole !== requiredRole) {

    logout();

} else if (document.getElementById("totalApplications")) {

    loadDashboard();

} else {

    setValue(
        "headerUsername",
        sessionStorage.getItem("username")
    );

}