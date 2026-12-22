
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const chatArea = document.getElementById("chatArea");
const sendButton = document.getElementById("sendButton");



function addMessage(message, sender, category = "", faqId = null) {

    const row = document.createElement("div");
    row.className = `message-row ${sender}`;

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = sender === "user" ? "Y" : "C";

    const content = document.createElement("div");
    content.className = "message-content";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = message;

    content.appendChild(bubble);

    if (sender === "bot") {

        const meta = document.createElement("div");
        meta.className = "message-meta";
        meta.textContent = category
            ? `CampusConnect AI • ${category}`
            : "CampusConnect AI";

        content.appendChild(meta);

        if (faqId !== null) {

            const feedback = document.createElement("div");
            feedback.className = "feedback";

            const helpful = document.createElement("button");
            helpful.textContent = "👍 Helpful";

            const notHelpful = document.createElement("button");
            notHelpful.textContent = "👎 Not Helpful";

            async function submitFeedback(rating) {

                helpful.disabled = true;
                notHelpful.disabled = true;

                try {

                    const response = await fetch("/api/feedback", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            faq_id: faqId,
                            rating: rating
                        })
                    });

                    if (!response.ok) {
                        throw new Error("Feedback could not be saved.");
                    }

                    feedback.textContent = "Thank you for your feedback!";

                } catch (error) {

                    helpful.disabled = false;
                    notHelpful.disabled = false;
                    feedback.textContent = "Unable to save feedback. Please try again.";

                }
            }

            helpful.addEventListener("click", () => {
                submitFeedback("helpful");
            });

            notHelpful.addEventListener("click", () => {
                submitFeedback("not_helpful");
            });

            feedback.append(helpful, notHelpful);
            content.appendChild(feedback);
        }
    }

    if (sender === "user") {
        row.append(content, avatar);
    } else {
        row.append(avatar, content);
    }

    chatArea.appendChild(row);
    chatArea.scrollTop = chatArea.scrollHeight;
}



// Typing indicator
function showTyping() {

    const typing = document.createElement("div");
    typing.className = "message-row bot";
    typing.id = "typing";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = "CampusConnect AI is thinking...";

    typing.appendChild(bubble);
    chatArea.appendChild(typing);

    chatArea.scrollTop = chatArea.scrollHeight;
}


// Remove typing indicator
function removeTyping() {

    const typing = document.getElementById("typing");

    if (typing) {
        typing.remove();
    }
}


// Send question to Flask
async function sendQuestion(question) {

    question = question.trim();

    if (!question || sendButton.disabled) return;

    document.getElementById("welcome")?.remove();

    addMessage(question, "user");

    userInput.value = "";
    sendButton.disabled = true;

    showTyping();

    try {

        const response = await fetch("/api/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Request failed");
        }

        removeTyping();

        addMessage(
    data.answer,
    "bot",
    data.category,
    data.faq_id
);

    } catch (error) {

        removeTyping();

        addMessage(
            "Unable to connect to the server. Please try again.",
            "bot",
            "Connection error"
        );

        console.error(error);

    } finally {

        sendButton.disabled = false;
        userInput.focus();

    }
}


// Form submission
chatForm.addEventListener("submit", function(event) {

    event.preventDefault();

    sendQuestion(userInput.value);

});


// Quick suggestion buttons
function askQuestion(question) {

    sendQuestion(question);

}


// Start a new conversation
function clearChat() {

    chatArea.innerHTML = `

        <div class="welcome" id="welcome">

            <div class="welcome-icon">✦</div>

            <h1>How can I help you today?</h1>

            <p>
                Welcome to CampusConnect AI.
                Ask your college-related questions
                in English or Telugu.
            </p>

            <div class="suggestions">

                <button onclick="askQuestion('How can I apply for admission?')">
                    🎓 Admission details
                </button>

                <button onclick="askQuestion('How can I pay my fees?')">
                    💳 Fee information
                </button>

                <button onclick="askQuestion('When are the exams?')">
                    📝 Exam timetable
                </button>

                <button onclick="askQuestion('Is hostel facility available?')">
                    🏠 Hostel facilities
                </button>

            </div>

        </div>

    `;

    userInput.value = "";
}
