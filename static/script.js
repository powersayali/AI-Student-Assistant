
const chatBox = document.getElementById("chat-box");
const input = document.getElementById("user-input");

// Display messages
function addMessage(text, sender) {
    const messageElement = document.createElement("div");

    messageElement.className = "message " + sender;

    if (sender === "bot" && window.marked && window.DOMPurify) {
        messageElement.innerHTML = DOMPurify.sanitize(
            marked.parse(text)
        );
    } else {
        messageElement.textContent = text;
    }

    chatBox.appendChild(messageElement);
    chatBox.scrollTop = chatBox.scrollHeight;

    return messageElement;
}

// Save chat history
function saveChatHistory() {
    localStorage.setItem(
        "studentChatHistory",
        chatBox.innerHTML
    );
}

// Load chat history
function loadChatHistory() {
    const savedHistory = localStorage.getItem("studentChatHistory");

    if (savedHistory) {
        chatBox.innerHTML = savedHistory;
    }
}

// Save AI answer as a study note
async function saveNote(content, button) {

    const subject = prompt("Enter subject name:");

    if (!subject || !subject.trim()) {
        return;
    }

    const topic = prompt("Enter topic name:");

    if (!topic || !topic.trim()) {
        return;
    }

    button.disabled = true;
    button.textContent = "Saving...";

    try {
        const response = await fetch("/save-note", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                subject: subject.trim(),
                topic: topic.trim(),
                content: content
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message);
        }

        button.textContent = "Saved ✓";
        alert(result.message);

    } catch (error) {

        button.disabled = false;
        button.textContent = "Save Note";

        alert(error.message || "Unable to save note.");
        console.error(error);
    }
}

// Send message to AI
async function sendMessage() {

    const message = input.value.trim();

    const style = document.getElementById("answer-style").value;

    if (message === "") {
        return;
    }

    addMessage(message, "user");

    input.value = "";

    const botMessage = addMessage("Thinking...", "bot");

    saveChatHistory();

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message,
                style: style
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.reply || "Request failed");
        }

        // Display formatted AI answer
        if (window.marked && window.DOMPurify) {

            botMessage.innerHTML = DOMPurify.sanitize(
                marked.parse(data.reply)
            );

        } else {

            botMessage.textContent = data.reply;
        }

        // Create Save Note button
        const saveButton = document.createElement("button");

        saveButton.textContent = "Save Note";
        saveButton.className = "save-note-btn";

        saveButton.onclick = function () {
            saveNote(data.reply, saveButton);
        };

        botMessage.appendChild(document.createElement("br"));
        botMessage.appendChild(saveButton);

    } catch (error) {

        botMessage.textContent =
            error.message || "Sorry, something went wrong.";

        console.error(error);
    }

    saveChatHistory();

    chatBox.scrollTop = chatBox.scrollHeight;
}

// Enter key support
input.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        sendMessage();
    }

});

// Load previous conversation
loadChatHistory();
document.querySelectorAll(".progress-fill").forEach(function(bar) {
    const percentage = Number(bar.dataset.width);

    if (Number.isFinite(percentage)) {
        bar.style.width = percentage + "%";
    }
});