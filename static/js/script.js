
async function checkPNR() {

    const pnr = document.getElementById("pnr").value.trim();
    const message = document.getElementById("message");
    const button = document.getElementById("checkBtn");

    if (!/^\d{10}$/.test(pnr)) {
        message.textContent = "Please enter a valid 10-digit PNR.";
        return;
    }

    button.disabled = true;
    button.innerHTML = "Checking...";
    message.textContent = "Fetching train details...";
    message.style.color = "#555";

    try {

        const response = await fetch("/check-pnr", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ pnr: pnr })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "PNR check failed");
        }

        sessionStorage.setItem("pnrResult", JSON.stringify(data));

        window.location.href = "/result";

    } catch (error) {

        message.textContent = error.message;
        message.style.color = "red";

        button.disabled = false;
        button.innerHTML = '<i class="fa-solid fa-magnifying-glass"></i>';
    }
}
