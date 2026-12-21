const resumeForm = document.getElementById("resumeForm");

const resumeFile = document.getElementById("resumeFile");

const resumeMessage = document.getElementById("resumeMessage");

const downloadButton = document.getElementById("downloadResumeButton");

let hasResume = false;


// Display messages

function showResumeMessage(message, type) {

    resumeMessage.className = `alert alert-${type}`;

    resumeMessage.textContent = message;

    resumeMessage.hidden = false;

}


// Check current resume status

async function loadResumeStatus() {

    if (!sessionStorage.getItem("access_token") ||
        userRole !== "student") {

        logout();

        return;

    }

    const statusElement =
        document.getElementById("currentResumeStatus");

    try {

        const response = await authenticatedFetch(
            "/api/student/dashboard/"
        );

        if (!response.ok) {

            throw new Error("Unable to check resume status");

        }

        const data = await response.json();

        hasResume = Boolean(data.has_resume);

        if (hasResume) {

            statusElement.textContent = "Resume uploaded";

            statusElement.className = "text-success fw-medium";

            downloadButton.disabled = false;

        } else {

            statusElement.textContent = "No resume uploaded";

            statusElement.className = "text-secondary";

            downloadButton.disabled = true;

        }

    } catch (error) {

        hasResume = false;

        statusElement.textContent = "Unable to check resume status";

        statusElement.className = "text-secondary";

        downloadButton.disabled = true;

        showResumeMessage(
            "Unable to load resume information.",
            "danger"
        );

        console.error(error);

    }

}


// Upload or replace resume

resumeForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const file = resumeFile.files[0];

    const button = resumeForm.querySelector("button");

    if (!file) {

        showResumeMessage(
            "Please select a resume.",
            "danger"
        );

        return;

    }


    // Check file extension

    if (!file.name.toLowerCase().endsWith(".pdf")) {

        showResumeMessage(
            "Only PDF files are allowed.",
            "danger"
        );

        return;

    }


    // Check file size

    if (file.size > 5 * 1024 * 1024) {

        showResumeMessage(
            "Resume size must not exceed 5 MB.",
            "danger"
        );

        return;

    }

    const formData = new FormData();

    formData.append("resume", file);

    button.disabled = true;

    button.textContent = "Uploading...";

    resumeMessage.hidden = true;

    try {

        const response = await authenticatedFetch(
            "/api/resume/upload/",
            {
                method: "POST",

                body: formData
            }
        );

        const data = await response.json();

        if (response.ok) {

            showResumeMessage(
                "Resume uploaded successfully!",
                "success"
            );

            resumeForm.reset();

            await loadResumeStatus();

        } else {

            const errorMessage = data.detail ||
                Object.values(data).flat().join(" | ");

            showResumeMessage(
                errorMessage,
                "danger"
            );

        }

    } catch (error) {

        showResumeMessage(
            "Unable to upload resume. Please try again.",
            "danger"
        );

        console.error(error);

    } finally {

        button.disabled = false;

        button.textContent = "Upload Resume";

    }

});


// Download resume securely

downloadButton.addEventListener("click", async function () {

    if (!hasResume) {

        return;

    }

    downloadButton.disabled = true;

    downloadButton.textContent = "Downloading...";

    try {

        const response = await authenticatedFetch(
            "/api/resume/download/"
        );

        if (response.status === 404) {

            await loadResumeStatus();

            throw new Error("Resume file is not available.");

        }

        if (!response.ok) {

            throw new Error("Resume download failed");

        }

        const blob = await response.blob();

        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = url;

        link.download = "HireTrack_Resume.pdf";

        document.body.appendChild(link);

        link.click();

        link.remove();

        setTimeout(() => URL.revokeObjectURL(url), 1000);

        showResumeMessage(
            "Resume download started.",
            "success"
        );

    } catch (error) {

        showResumeMessage(
            error.message || "Unable to download resume.",
            "danger"
        );

        console.error(error);

    } finally {

        downloadButton.disabled = !hasResume;

        downloadButton.textContent = "Download Resume";

    }

});


// Load resume status when page opens

loadResumeStatus();