const createJobForm =
    document.getElementById("createJobForm");

const createJobMessage =
    document.getElementById("createJobMessage");


// Display messages

function showCreateJobMessage(message, type) {

    createJobMessage.className = `alert alert-${type}`;

    createJobMessage.textContent = message;

    createJobMessage.hidden = false;

}


// Handle form submission

createJobForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    if (!sessionStorage.getItem("access_token") ||
        userRole !== "recruiter") {

        logout();

        return;

    }

    const button = createJobForm.querySelector("button");

    const jobData = {

        title: document.getElementById("title").value.trim(),

        company: document.getElementById("company").value.trim(),

        location: document.getElementById("location").value.trim(),

        salary: document.getElementById("salary").value.trim(),

        job_type: document.getElementById("jobType").value,

        skills: document.getElementById("skills").value.trim(),

        description: document.getElementById("description").value.trim(),

        is_active: document.getElementById("isActive").checked

    };


    // Disable button during submission

    button.disabled = true;

    button.textContent = "Creating Job...";

    createJobMessage.hidden = true;

    try {

        // Create job with automatic JWT refresh

        const response = await authenticatedFetch(
            "/api/jobs/create/",
            {
                method: "POST",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify(jobData)

            }
        );

        const data = await response.json();


        // Successful job creation

        if (response.ok) {

            showCreateJobMessage(
                jobData.is_active
                    ? "Job published successfully!"
                    : "Inactive job created successfully!",
                "success"
            );

            createJobForm.reset();

            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });

        }


        // Handle backend validation errors

        else {

            const errorMessage = data.detail ||
                Object.entries(data)
                    .map(([field, errors]) => {
                        return `${field}: ${errors}`;
                    })
                    .join(" | ");

            showCreateJobMessage(
                errorMessage,
                "danger"
            );

        }

    } catch (error) {

        showCreateJobMessage(
            "Unable to create job. Please try again.",
            "danger"
        );

        console.error(error);

    } finally {

        button.disabled = false;

        button.textContent = "Publish Job";

    }

});