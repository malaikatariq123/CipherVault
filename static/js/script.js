// script.js — CipherVault home page interactivity

document.addEventListener("DOMContentLoaded", () => {
    const textInput = document.getElementById("text-input");
    const shiftInput = document.getElementById("shift-input");
    const encryptBtn = document.getElementById("encrypt-btn");
    const decryptBtn = document.getElementById("decrypt-btn");
    const clearBtn = document.getElementById("clear-btn");
    const errorBox = document.getElementById("error-message");

    const outputSection = document.getElementById("output-section");
    const outputText = document.getElementById("output-text");
    const statusBadge = document.getElementById("status-badge");
    const metaOperation = document.getElementById("meta-operation");
    const metaShift = document.getElementById("meta-shift");

    const copyBtn = document.getElementById("copy-btn");
    const copyConfirm = document.getElementById("copy-confirm");

    function showError(message) {
        errorBox.textContent = message;
        errorBox.classList.remove("hidden");
        outputSection.classList.add("hidden");
    }

    function clearError() {
        errorBox.textContent = "";
        errorBox.classList.add("hidden");
    }

    function validateClientSide(text, shiftRaw) {
        if (!text || text.trim() === "") {
            return "Please enter some text.";
        }
        if (shiftRaw === null || shiftRaw.trim() === "") {
            return "Shift key is required.";
        }
        if (!/^-?\d+$/.test(shiftRaw.trim())) {
            return "Shift key must be a whole number.";
        }
        return null;
    }

    async function runOperation(operation) {
        clearError();

        const text = textInput.value;
        const shiftRaw = shiftInput.value;

        const clientError = validateClientSide(text, shiftRaw);
        if (clientError) {
            showError(clientError);
            return;
        }

        const button = operation === "encrypt" ? encryptBtn : decryptBtn;
        const originalLabel = button.textContent;
        button.disabled = true;
        button.textContent = "Working...";

        try {
            const response = await fetch("/process", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    text: text,
                    shift: shiftRaw.trim(),
                    operation: operation
                })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                showError(data.error || "Something went wrong. Please try again.");
                return;
            }

            outputText.value = data.result;
            statusBadge.textContent = data.operation === "encrypt" ? "Encrypted" : "Decrypted";
            statusBadge.classList.add("success");
            metaOperation.textContent = `Operation: ${data.operation}`;
            metaShift.textContent = `Shift key: ${data.shift}`;
            outputSection.classList.remove("hidden");
            copyConfirm.classList.add("hidden");

        } catch (err) {
            showError("Unable to reach the server. Please check your connection and try again.");
        } finally {
            button.disabled = false;
            button.textContent = originalLabel;
        }
    }

    encryptBtn.addEventListener("click", () => runOperation("encrypt"));
    decryptBtn.addEventListener("click", () => runOperation("decrypt"));

    clearBtn.addEventListener("click", () => {
        textInput.value = "";
        shiftInput.value = "";
        clearError();
        outputSection.classList.add("hidden");
        textInput.focus();
    });

    copyBtn.addEventListener("click", async () => {
        if (!outputText.value) return;
        try {
            await navigator.clipboard.writeText(outputText.value);
            copyConfirm.classList.remove("hidden");
            setTimeout(() => copyConfirm.classList.add("hidden"), 1800);
        } catch (err) {
            // Fallback for browsers without Clipboard API support
            outputText.select();
            document.execCommand("copy");
            copyConfirm.classList.remove("hidden");
            setTimeout(() => copyConfirm.classList.add("hidden"), 1800);
        }
    });
});
