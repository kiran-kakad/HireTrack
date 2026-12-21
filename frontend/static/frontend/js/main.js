// Display success or error messages

function showMessage(element, message, type) {
    element.className = `alert alert-${type}`;
    element.textContent = message;
    element.hidden = false;
}


// Convert API errors into readable messages

function getErrorMessage(data) {
    if (data.detail) {
        return data.detail;
    }

    return Object.entries(data)
        .map(([field, errors]) => {
            return `${field}: ${errors}`;
        })
        .join(" | ");
}


// Registration System

const registerForm = document.getElementById("registerForm");

if (registerForm) {

    registerForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const message = document.getElementById("registerMessage");
        const button = registerForm.querySelector("button");

        const userData = {
            username: document.getElementById("username").value.trim(),
            email: document.getElementById("email").value.trim(),
            password: document.getElementById("password").value,
            role: document.getElementById("role").value
        };

        button.disabled = true;
        button.textContent = "Creating Account...";

        try {

            const response = await fetch("/api/register/", {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(userData)
            });

            const data = await response.json();

            if (response.ok) {

                showMessage(
                    message,
                    "Registration successful! Redirecting to login...",
                    "success"
                );

                setTimeout(() => {
                    window.location.href = "/login/";
                }, 1500);

            } else {

                showMessage(
                    message,
                    getErrorMessage(data),
                    "danger"
                );

            }

        } catch (error) {

            showMessage(
                message,
                "Unable to complete registration. Please try again.",
                "danger"
            );

        } finally {

            button.disabled = false;
            button.textContent = "Create Account";

        }

    });

}


// Login System

const loginForm = document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const message = document.getElementById("loginMessage");
        const button = loginForm.querySelector("button");

        const loginData = {
            username: document.getElementById("username").value.trim(),
            password: document.getElementById("password").value
        };

        button.disabled = true;
        button.textContent = "Logging in...";

        try {

            const response = await fetch("/api/login/", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(loginData)

            });

            const data = await response.json();

            if (!response.ok) {

                showMessage(
                    message,
                    getErrorMessage(data),
                    "danger"
                );

                return;
            }

            // Get the authenticated user's profile

            const profileResponse = await fetch("/api/profile/", {

                headers: {
                    "Authorization": `Bearer ${data.access}`
                }

            });

            if (!profileResponse.ok) {
                throw new Error("Unable to load profile");
            }

            const profile = await profileResponse.json();

            // Store authentication details for local development

            sessionStorage.setItem("access_token", data.access);
            sessionStorage.setItem("refresh_token", data.refresh);
            sessionStorage.setItem("user_role", profile.role);
            sessionStorage.setItem("username", profile.username);

            showMessage(
                message,
                `Welcome, ${profile.username}! Login successful.`,
                "success"
            );

            loginForm.reset();

            if (profile.role === "student") {

    window.location.replace("/student/dashboard/");

} else if (profile.role === "recruiter") {

    window.location.replace("/recruiter/dashboard/");

} else {

    showMessage(message, "Unknown user role.", "danger");

}

        } catch (error) {

            showMessage(
                message,
                "Unable to complete login. Please try again.",
                "danger"
            );

        } finally {

            button.disabled = false;
            button.textContent = "Login";

        }

    });

}