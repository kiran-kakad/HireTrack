// Authentication state

let refreshPromise = null;

let logoutPromise = null;

let isLoggingOut = false;


// Clear authentication information

function clearAuthStorage() {

    sessionStorage.removeItem("access_token");

    sessionStorage.removeItem("refresh_token");

    sessionStorage.removeItem("user_role");

    sessionStorage.removeItem("username");

}


// Secure logout function

function logout() {

    if (logoutPromise) {

        return logoutPromise;

    }

    isLoggingOut = true;

    const logoutButton = document.getElementById("logoutButton");

    if (logoutButton) {

        logoutButton.disabled = true;

        logoutButton.textContent = "Logging out...";

    }

    logoutPromise = (async function () {

        try {

            // Wait for any ongoing token refresh

            if (refreshPromise) {

                try {

                    await refreshPromise;

                } catch (error) {

                    console.error("Token refresh failed:", error);

                }

            }

            // Get the latest refresh token

            const refreshToken = sessionStorage.getItem(
                "refresh_token"
            );

            if (refreshToken) {

                // Request server-side token blacklisting

                const response = await fetch("/api/logout/", {

                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        refresh: refreshToken
                    }),

                    signal: AbortSignal.timeout(5000)

                });

                if (!response.ok) {

                    console.warn(
                        "Server-side logout could not be confirmed."
                    );

                }

            }

        } catch (error) {

            console.error("Server logout failed:", error);

        } finally {

            // Always clear local authentication

            clearAuthStorage();

            window.location.replace("/login/");

        }

    })();

    return logoutPromise;

}


// Generate a new access token

async function refreshAccessToken() {

    if (isLoggingOut) {

        return null;

    }

    if (refreshPromise) {

        return refreshPromise;

    }

    const refreshToken = sessionStorage.getItem(
        "refresh_token"
    );

    if (!refreshToken) {

        return null;

    }

    refreshPromise = (async function () {

        const response = await fetch("/api/token/refresh/", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                refresh: refreshToken
            }),

            signal: AbortSignal.timeout(10000)

        });

        if (response.status === 401 ||
            response.status === 400) {

            return null;

        }

        if (!response.ok) {

            throw new Error(
                "Token refresh failed. Please try again."
            );

        }

        const data = await response.json();

        if (!data.access) {

            return null;

        }

        sessionStorage.setItem(
            "access_token",
            data.access
        );

        // Store rotated refresh token

        if (data.refresh) {

            sessionStorage.setItem(
                "refresh_token",
                data.refresh
            );

        }

        return data.access;

    })();

    try {

        return await refreshPromise;

    } finally {

        refreshPromise = null;

    }

}


// Reusable authenticated API request

async function authenticatedFetch(url, options = {}) {

    if (isLoggingOut) {

        throw new Error("Logout is in progress.");

    }

    let token = sessionStorage.getItem("access_token");

    if (!token) {

        logout();

        throw new Error("Authentication required.");

    }

    const headers = new Headers(options.headers || {});

    headers.set("Authorization", `Bearer ${token}`);

    let response = await fetch(url, {

        ...options,

        headers: headers

    });

    if (isLoggingOut) {

        throw new Error("Logout is in progress.");

    }


    // Refresh expired access token

    if (response.status === 401) {

        const currentToken = sessionStorage.getItem(
            "access_token"
        );

        if (currentToken && currentToken !== token) {

            token = currentToken;

        } else {

            token = await refreshAccessToken();

        }

        if (isLoggingOut) {

            throw new Error("Logout is in progress.");

        }

        if (!token) {

            logout();

            throw new Error("Session expired.");

        }

        headers.set("Authorization", `Bearer ${token}`);


        // Retry original request only once

        response = await fetch(url, {

            ...options,

            headers: headers

        });

        if (isLoggingOut) {

            throw new Error("Logout is in progress.");

        }

        if (response.status === 401) {

            logout();

            throw new Error("Session expired.");

        }

    }

    return response;

}