
let adminPassword = "";

function adminHeaders() {
    return {
        "Content-Type": "application/json",
        "X-Admin-Password": adminPassword
    };
}


function showMessage(message) {
    document.getElementById("adminMessage").textContent = message;
}


async function loginAdmin() {

    const password = document.getElementById("adminPassword").value;

    adminPassword = password;

    try {

        const response = await fetch("/api/admin/faqs", {
            headers: adminHeaders()
        });

        if (!response.ok) {
            throw new Error("Invalid password or server configuration.");
        }

        document.getElementById("loginCard").hidden = true;
        document.getElementById("dashboard").hidden = false;

        showMessage("Admin login successful.");

        await loadFAQs();
await loadFeedback();
await loadAnalytics();

    } catch (error) {

        adminPassword = "";
        showMessage(error.message);

    }
}


function logoutAdmin() {

    adminPassword = "";

    document.getElementById("dashboard").hidden = true;
    document.getElementById("loginCard").hidden = false;

    document.getElementById("adminPassword").value = "";

    showMessage("Logged out.");
}


async function loadFAQs() {

    const response = await fetch("/api/admin/faqs", {
        headers: adminHeaders()
    });

    if (!response.ok) {
        showMessage("Unable to load FAQs.");
        return;
    }

    const faqs = await response.json();

    const list = document.getElementById("faqList");

    list.replaceChildren();

    faqs.forEach(faq => {

        const item = document.createElement("div");
        item.className = "faq-item";

        const heading = document.createElement("h3");
        heading.textContent = faq.category;

        const description = document.createElement("p");
        description.textContent = faq.answer;

        const editButton = document.createElement("button");
        editButton.className = "admin-button";
        editButton.textContent = "Edit";

        editButton.addEventListener("click", () => {
            editFAQ(faq);
        });

        const deleteButton = document.createElement("button");
        deleteButton.className = "admin-button delete-button";
        deleteButton.textContent = "Delete";

        deleteButton.addEventListener("click", () => {
            deleteFAQ(faq.id);
        });

        item.append(
            heading,
            description,
            editButton,
            deleteButton
        );

        list.appendChild(item);

    });
}


function editFAQ(faq) {

    document.getElementById("faqId").value = faq.id;
    document.getElementById("category").value = faq.category;

    document.getElementById("questions").value =
        JSON.parse(faq.questions).join("\n");

    document.getElementById("telugu").value =
        JSON.parse(faq.telugu_questions).join("\n");

    document.getElementById("keywords").value =
        JSON.parse(faq.keywords).join("\n");

    document.getElementById("answer").value = faq.answer;

    window.scrollTo({ top: 0, behavior: "smooth" });
}


function getFormData() {

    const lines = id => document.getElementById(id).value
        .split("\n")
        .map(value => value.trim())
        .filter(Boolean);

    return {
        category: document.getElementById("category").value.trim(),
        questions: lines("questions"),
        telugu_questions: lines("telugu"),
        keywords: lines("keywords"),
        answer: document.getElementById("answer").value.trim()
    };
}


async function saveFAQ() {

    const id = document.getElementById("faqId").value;

    const method = id ? "PUT" : "POST";

    const url = id
        ? `/api/admin/faqs/${id}`
        : "/api/admin/faqs";

    try {

        const response = await fetch(url, {
            method: method,
            headers: adminHeaders(),
            body: JSON.stringify(getFormData())
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Unable to save FAQ.");
        }

        showMessage(result.message);

        resetForm();
        await loadFAQs();

    } catch (error) {

        showMessage(error.message);

    }
}


async function deleteFAQ(id) {

    if (!confirm("Are you sure you want to delete this FAQ?")) {
        return;
    }

    const response = await fetch(`/api/admin/faqs/${id}`, {
        method: "DELETE",
        headers: adminHeaders()
    });

    const result = await response.json();

    showMessage(result.message || result.error);

    if (response.ok) {
        await loadFAQs();
    }
}


function resetForm() {

    ["faqId", "category", "questions", "telugu",
     "keywords", "answer"].forEach(id => {

        document.getElementById(id).value = "";

    });
}


async function loadFeedback() {

    const response = await fetch("/api/admin/feedback", {
        headers: adminHeaders()
    });

    if (!response.ok) return;

    const feedback = await response.json();

    const list = document.getElementById("feedbackList");

    list.replaceChildren();

    if (feedback.length === 0) {
        list.textContent = "No feedback received yet.";
        return;
    }

    feedback.forEach(item => {

        const entry = document.createElement("p");

        entry.textContent =
            `FAQ: ${item.faq_id ?? "Unknown"} | ` +
            `${item.category || "Deleted FAQ"} | ` +
            `${item.rating} | ${item.created_at}`;

        list.appendChild(entry);

    });
}

async function loadAnalytics() {

    try {

        const response = await fetch("/api/admin/analytics", {
            headers: adminHeaders()
        });

        if (!response.ok) {
            throw new Error("Unable to load analytics.");
        }

        const data = await response.json();

        document.getElementById("totalQuestions").textContent =
            data.total_questions;

        document.getElementById("faqAnswers").textContent =
            data.faq_answers;

        document.getElementById("pdfAnswers").textContent =
            data.pdf_answers;

        document.getElementById("unansweredQuestions").textContent =
            data.unanswered_questions;

        const popularList =
            document.getElementById("popularQuestions");

        popularList.replaceChildren();

        if (data.popular_questions.length === 0) {

            popularList.textContent = "No questions recorded yet.";

        } else {

            data.popular_questions.forEach((item, index) => {

                const entry = document.createElement("p");

                entry.textContent =
                    `${index + 1}. ${item.question} — Asked ${item.count} times`;

                popularList.appendChild(entry);

            });

        }

        showMessage("Analytics updated successfully.");

    } catch (error) {

        showMessage(error.message);

    }
}
