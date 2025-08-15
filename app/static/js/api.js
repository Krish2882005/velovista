async function apiFetch(url, options = {}) {
    const headers = {
        "Content-Type": "application/json",
        ...options.headers,
    };

    try {
        const response = await fetch(url, { ...options, headers });

        if (response.status === 401) {
            window.location.href = "/";
            throw new Error("Unauthorized");
        }
        if (!response.ok) {
            const errorData = await response
                .json()
                .catch(() => ({ detail: "An unknown error occurred." }));
            throw new Error(
                errorData.detail || `HTTP error! status: ${response.status}`
            );
        }

        if (response.status === 204) {
            return null;
        }

        return response.json();
    } catch (error) {
        console.error("API Fetch Error:", error);
        throw error;
    }
}

function pollTaskStatus(taskId, onComplete, onError) {
    const interval = setInterval(async () => {
        try {
            const data = await apiFetch(`/api/v1/tasks/${taskId}/status`);

            if (data.status === "SUCCESS" || data.status === "FAILURE") {
                clearInterval(interval);
                if (data.status === "SUCCESS") {
                    onComplete(data.result);
                } else {
                    onError(data.result);
                }
            }
        } catch (error) {
            clearInterval(interval);
            onError({ detail: "Failed to poll task status." });
        }
    }, 3000); // Poll every 3 seconds
}
