
document.addEventListener("DOMContentLoaded", function () {

    const chatBox = document.getElementById("chat-box");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");
    const micBtn = document.getElementById("mic-btn");

    const historyBtn = document.getElementById("history-btn");
    const chatBtn = document.getElementById("chat-btn");
    const clearHistoryBtn = document.getElementById("clear-history-btn");

    const inputArea = document.getElementById("input-area");
    const welcomeSection = document.querySelector(".welcome-section");

    let historyMode = false;

    // Display messages
    function addMessage(message, sender) {
        const messageDiv = document.createElement("div");
        messageDiv.classList.add("message", sender);
        messageDiv.textContent = message;

        chatBox.appendChild(messageDiv);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    // Send message to Flask backend
    async function sendMessage() {

        if (historyMode) return;

        const message = userInput.value.trim();
        if (!message) return;

        addMessage(message, "user");

        userInput.value = "";
        sendBtn.disabled = true;

        try {

            const response = await fetch("/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ message: message })
            });

            if (!response.ok) {
                throw new Error("Server response error");
            }

            const data = await response.json();

            // Open Google search in user's browser
            if (data.reply.startsWith("SEARCH_GOOGLE:")) {

                const searchUrl = data.reply.replace(
                    "SEARCH_GOOGLE:",
                    ""
                );

                addMessage("Opening Google search...", "assistant");

                window.open(searchUrl, "_blank", "noopener");

                sendBtn.disabled = false;
                userInput.focus();
                return;
            }

            addMessage(data.reply, "assistant");

            if (data.speak) {
                window.speechSynthesis.cancel();

                const speech = new SpeechSynthesisUtterance(data.reply);
                speech.lang = "en-IN";

                window.speechSynthesis.speak(speech);
            }

        } catch (error) {

            console.error(error);

            addMessage(
                "Sorry, connection error. Please try again.",
                "assistant"
            );
        }

        sendBtn.disabled = false;
        userInput.focus();
    }

    // Send button
    sendBtn.addEventListener("click", sendMessage);

    // Enter key
    userInput.addEventListener("keydown", function (event) {
        if (event.key === "Enter") {
            sendMessage();
        }
    });

    // Microphone
    if (micBtn) {

        const SpeechRecognition =
            window.SpeechRecognition ||
            window.webkitSpeechRecognition;

        if (SpeechRecognition) {

            const recognition = new SpeechRecognition();
            recognition.lang = "en-IN";

            micBtn.addEventListener("click", function () {
                try {
                    recognition.start();
                    micBtn.textContent = "Listening...";
                } catch (error) {
                    console.error(error);
                }
            });

            recognition.onresult = function (event) {
                userInput.value = event.results[0][0].transcript;
                micBtn.textContent = "🎤";
                sendMessage();
            };

            recognition.onend = function () {
                micBtn.textContent = "🎤";
            };

            recognition.onerror = function () {
                micBtn.textContent = "🎤";

                addMessage(
                    "Microphone could not recognize your voice.",
                    "assistant"
                );
            };

        } else {
            micBtn.disabled = true;
            micBtn.title = "Speech recognition is not supported";
        }
    }

    // Open Chat History
    historyBtn.addEventListener("click", async function () {

        historyBtn.disabled = true;

        try {

            const response = await fetch("/history");

            if (!response.ok) {
                throw new Error("Could not load history");
            }

            const history = await response.json();

            chatBox.innerHTML = "";

            if (history.length === 0) {
                addMessage(
                    "No previous conversations found.",
                    "assistant"
                );
            } else {
                history.forEach(function (record) {
                    addMessage(record.user_message, "user");
                    addMessage(record.assistant_reply, "assistant");
                });
            }

            historyMode = true;

            welcomeSection.style.display = "none";
            inputArea.style.display = "none";

            historyBtn.style.display = "none";
            chatBtn.style.display = "block";
            clearHistoryBtn.style.display = "block";

        } catch (error) {

            console.error(error);

            addMessage(
                "Unable to load chat history.",
                "assistant"
            );
        }

        historyBtn.disabled = false;
    });

    // Back to Chat
    chatBtn.addEventListener("click", function () {

        historyMode = false;
        chatBox.innerHTML = "";

        addMessage(
            "Hello! I am AURA AI. How can I help you today?",
            "assistant"
        );

        welcomeSection.style.display = "block";
        inputArea.style.display = "block";

        historyBtn.style.display = "block";
        chatBtn.style.display = "none";
        clearHistoryBtn.style.display = "none";

        userInput.focus();
    });

    // Clear Chat History
    clearHistoryBtn.addEventListener("click", async function () {

        const confirmation = confirm(
            "Are you sure you want to delete all chat history?"
        );

        if (!confirmation) return;

        clearHistoryBtn.disabled = true;

        try {

            const response = await fetch("/clear-history", {
                method: "DELETE"
            });

            if (!response.ok) {
                throw new Error("Could not clear history");
            }

            const data = await response.json();

            chatBox.innerHTML = "";
            addMessage(data.message, "assistant");

        } catch (error) {

            console.error(error);

            addMessage(
                "Unable to clear chat history.",
                "assistant"
            );
        }

        clearHistoryBtn.disabled = false;
    });

    // Initial button visibility
    chatBtn.style.display = "none";
    clearHistoryBtn.style.display = "none";

});
