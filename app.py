from pdf_search import search_pdf
from flask import Flask, request, jsonify, render_template
import json
import sqlite3
import os
import re
import unicodedata
import hmac

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "campus.db")
FAQ_FILE = os.path.join(BASE_DIR, "faqs.json")

# -------------------------------------------------
# DATABASE
# -------------------------------------------------

def get_db():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection



def initialize_database():

    with get_db() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS faqs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                questions TEXT NOT NULL,
                telugu_questions TEXT NOT NULL,
                keywords TEXT NOT NULL,
                answer TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                faq_id INTEGER,
                rating TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(faq_id) REFERENCES faqs(id)
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer_type TEXT NOT NULL,
                answered INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_analytics(question, answer_type, answered):

    with get_db() as db:
        db.execute("""
            INSERT INTO analytics (question, answer_type, answered)
            VALUES (?, ?, ?)
        """, (question, answer_type, answered))


        # Import existing JSON FAQs only once
        count = db.execute(
            "SELECT COUNT(*) FROM faqs"
        ).fetchone()[0]

        if count == 0 and os.path.exists(FAQ_FILE):

            with open(FAQ_FILE, encoding="utf-8") as file:
                items = json.load(file)

            for item in items:
                db.execute("""
                    INSERT INTO faqs
                    (category, questions, telugu_questions,
                     keywords, answer)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    item["category"],
                    json.dumps(item["questions"], ensure_ascii=False),
                    json.dumps(item["telugu_questions"], ensure_ascii=False),
                    json.dumps(item["keywords"], ensure_ascii=False),
                    item["answer"]
                ))


initialize_database()


# -------------------------------------------------
# FAQ RETRIEVAL
# -------------------------------------------------

def normalize(text):

    text = unicodedata.normalize("NFKC", text)
    text = text.casefold()
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def load_faqs():

    with get_db() as db:
        rows = db.execute(
            "SELECT * FROM faqs ORDER BY id"
        ).fetchall()

    return [dict(row) for row in rows]


def build_search_index(faqs):

    documents = []
    document_faq_ids = []

    for faq in faqs:

        questions = json.loads(faq["questions"])
        telugu = json.loads(faq["telugu_questions"])
        keywords = json.loads(faq["keywords"])

        # Keep each example separate for better matching
        examples = questions + telugu + keywords

        for example in examples:

            example = normalize(example)

            if example:
                documents.append(example)
                document_faq_ids.append(faq["id"])

    if not documents:
        return None, None

    vectorizer = TfidfVectorizer(
        analyzer="char",
        ngram_range=(2, 5),
        sublinear_tf=True
    )

    vectors = vectorizer.fit_transform(documents)

    return vectorizer, (vectors, document_faq_ids)


def find_answer(user_question):

    faqs = load_faqs()

    if not faqs:
        return {
            "answer": "The FAQ database is currently empty. Please contact the college office.",
            "category": "Unknown",
            "found": False,
            "faq_id": None
        }

    vectorizer, index = build_search_index(faqs)

    if vectorizer is None:
        return {
            "answer": "No FAQ information is available.",
            "category": "Unknown",
            "found": False,
            "faq_id": None
        }

    vectors, document_faq_ids = index

    question = normalize(user_question)

    # Compare the student's question with FAQ examples
    query_vector = vectorizer.transform([question])

    scores = cosine_similarity(query_vector, vectors)[0]

    # Find the best score for each FAQ
    faq_scores = {}

    for score, faq_id in zip(scores, document_faq_ids):

        faq_scores[faq_id] = max(
            faq_scores.get(faq_id, 0),
            float(score)
        )

    ranked = sorted(
        faq_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    best_id, best_score = ranked[0]

    second_score = ranked[1][1] if len(ranked) > 1 else 0

    # Conservative matching to reduce incorrect answers
    if best_score < 0.25 or (
        len(ranked) > 1 and best_score - second_score < 0.04
    ):

        return {
            "answer": (
                "Sorry, I couldn't confidently find an official answer. "
                "Please contact the college office."
            ),
            "category": "Unknown",
            "confidence": round(best_score, 3),
            "found": False,
            "faq_id": None
        }

    selected = next(
        faq for faq in faqs if faq["id"] == best_id
    )

    return {
        "answer": selected["answer"],
        "category": selected["category"],
        "confidence": round(best_score, 3),
        "found": True,
        "faq_id": selected["id"]
    }


# -------------------------------------------------
# HOME AND HEALTH
# -------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/admin")
def admin():
    return render_template("admin.html")


@app.route("/api/health")
def health():

    with get_db() as db:
        count = db.execute(
            "SELECT COUNT(*) FROM faqs"
        ).fetchone()[0]

    return jsonify({
        "status": "healthy",
        "total_faqs": count
    })


# -------------------------------------------------
# CHAT API
# -------------------------------------------------


@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}
    question = data.get("question", "")

    if not isinstance(question, str):
        return jsonify({"error": "Invalid question."}), 400

    question = question.strip()

    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    if len(question) > 500:
        return jsonify({"error": "Question is too long."}), 400

    # Search existing FAQs
    faq_result = find_answer(question)

    if faq_result.get("found"):

        save_analytics(question, "FAQ", 1)

        return jsonify(faq_result)

    # Search college PDF
    pdf_result = search_pdf(question)

    if pdf_result["score"] >= 0.20:

        answer = (
            pdf_result["text"]
            + "\n\nSource: "
            + pdf_result["filename"]
            + ", Page: "
            + str(pdf_result["page"])
        )

        save_analytics(question, "PDF", 1)

        return jsonify({
            "answer": answer,
            "category": "College Documents",
            "faq_id": None,
            "found": True
        })

    # No suitable answer found
    save_analytics(question, "Unanswered", 0)

    return jsonify(faq_result)


    # Search existing FAQs first
    faq_result = find_answer(question)

    if faq_result.get("found"):
        return jsonify(faq_result)

    # Search college PDF if FAQ is not found
    pdf_result = search_pdf(question)

    if pdf_result["score"] >= 0.10:

        answer = (
            pdf_result["text"]
            + "\n\nSource: "
            + pdf_result["filename"]
            + ", Page: "
            + str(pdf_result["page"])
        )

        return jsonify({
            "answer": answer,
            "category": "College Documents",
            "faq_id": None,
            "found": True
        })

    # No suitable result found
    return jsonify(faq_result)



# -------------------------------------------------
# FEEDBACK API
# -------------------------------------------------

@app.route("/api/feedback", methods=["POST"])
def save_feedback():

    data = request.get_json(silent=True) or {}

    rating = data.get("rating")
    faq_id = data.get("faq_id")

    if rating not in ["helpful", "not_helpful"]:
        return jsonify({"error": "Invalid feedback."}), 400

    if faq_id is not None and (
        not isinstance(faq_id, int) or isinstance(faq_id, bool)
    ):
        return jsonify({"error": "Invalid FAQ ID."}), 400

    with get_db() as db:

        if faq_id is not None:
            exists = db.execute(
                "SELECT id FROM faqs WHERE id = ?",
                (faq_id,)
            ).fetchone()

            if not exists:
                return jsonify({"error": "FAQ not found."}), 404

        db.execute("""
            INSERT INTO feedback (faq_id, rating)
            VALUES (?, ?)
        """, (faq_id, rating))

    return jsonify({"message": "Feedback saved successfully."})


# -------------------------------------------------
# ADMIN AUTHENTICATION
# -------------------------------------------------

def admin_authorized():

    expected = os.environ.get("ADMIN_PASSWORD")

    supplied = request.headers.get("X-Admin-Password", "")

    if not expected or not supplied:
        return False

    return hmac.compare_digest(expected, supplied)


def admin_required():

    if not os.environ.get("ADMIN_PASSWORD"):
        return jsonify({
            "error": "Admin password is not configured."
        }), 503

    if not admin_authorized():
        return jsonify({
            "error": "Admin authentication failed."
        }), 401

    return None


# -------------------------------------------------
# ADMIN FAQ MANAGEMENT
# -------------------------------------------------

def valid_faq(data):

    if not isinstance(data, dict):
        return False

    category = data.get("category")
    answer = data.get("answer")
    questions = data.get("questions", [])
    telugu = data.get("telugu_questions", [])
    keywords = data.get("keywords", [])

    if not isinstance(category, str) or not category.strip():
        return False

    if not isinstance(answer, str) or not answer.strip():
        return False

    for items in [questions, telugu, keywords]:

        if not isinstance(items, list):
            return False

        if any(
            not isinstance(item, str) or not item.strip()
            for item in items
        ):
            return False

    if not questions and not telugu and not keywords:
        return False

    if len(category) > 100 or len(answer) > 2000:
        return False

    if any(len(item) > 200 for item in questions + telugu + keywords):
        return False

    return True


@app.route("/api/admin/faqs", methods=["GET"])
def admin_get_faqs():

    error = admin_required()
    if error:
        return error

    return jsonify(load_faqs())


@app.route("/api/admin/faqs", methods=["POST"])
def admin_add_faq():

    error = admin_required()
    if error:
        return error

    data = request.get_json(silent=True) or {}

    if not valid_faq(data):
        return jsonify({"error": "Invalid FAQ details."}), 400

    with get_db() as db:

        cursor = db.execute("""
            INSERT INTO faqs
            (category, questions, telugu_questions, keywords, answer)
            VALUES (?, ?, ?, ?, ?)
        """, (
            data["category"].strip(),
            json.dumps(data.get("questions", []), ensure_ascii=False),
            json.dumps(data.get("telugu_questions", []), ensure_ascii=False),
            json.dumps(data.get("keywords", []), ensure_ascii=False),
            data["answer"].strip()
        ))

        new_id = cursor.lastrowid

    return jsonify({
        "message": "FAQ added successfully.",
        "id": new_id
    }), 201


@app.route("/api/admin/faqs/<int:faq_id>", methods=["PUT"])
def admin_update_faq(faq_id):

    error = admin_required()
    if error:
        return error

    data = request.get_json(silent=True) or {}

    if not valid_faq(data):
        return jsonify({"error": "Invalid FAQ details."}), 400

    with get_db() as db:

        cursor = db.execute("""
            UPDATE faqs
            SET category = ?,
                questions = ?,
                telugu_questions = ?,
                keywords = ?,
                answer = ?
            WHERE id = ?
        """, (
            data["category"].strip(),
            json.dumps(data.get("questions", []), ensure_ascii=False),
            json.dumps(data.get("telugu_questions", []), ensure_ascii=False),
            json.dumps(data.get("keywords", []), ensure_ascii=False),
            data["answer"].strip(),
            faq_id
        ))

        if cursor.rowcount == 0:
            return jsonify({"error": "FAQ not found."}), 404

    return jsonify({"message": "FAQ updated successfully."})


@app.route("/api/admin/faqs/<int:faq_id>", methods=["DELETE"])
def admin_delete_faq(faq_id):

    error = admin_required()
    if error:
        return error

    with get_db() as db:

        cursor = db.execute(
            "DELETE FROM faqs WHERE id = ?",
            (faq_id,)
        )

        if cursor.rowcount == 0:
            return jsonify({"error": "FAQ not found."}), 404

    return jsonify({"message": "FAQ deleted successfully."})


# -------------------------------------------------
# ADMIN FEEDBACK REPORT
# -------------------------------------------------

@app.route("/api/admin/feedback")
def admin_feedback():

    error = admin_required()
    if error:
        return error

    with get_db() as db:

        rows = db.execute("""
            SELECT feedback.id,
                   feedback.faq_id,
                   feedback.rating,
                   feedback.created_at,
                   faqs.category
            FROM feedback
            LEFT JOIN faqs ON feedback.faq_id = faqs.id
            ORDER BY feedback.id DESC
        """).fetchall()

    return jsonify([dict(row) for row in rows])


@app.route("/api/admin/analytics", methods=["GET"])
def get_analytics():

    with get_db() as db:

        total = db.execute(
            "SELECT COUNT(*) FROM analytics"
        ).fetchone()[0]

        faq_count = db.execute(
            "SELECT COUNT(*) FROM analytics WHERE answer_type = 'FAQ'"
        ).fetchone()[0]

        pdf_count = db.execute(
            "SELECT COUNT(*) FROM analytics WHERE answer_type = 'PDF'"
        ).fetchone()[0]

        unanswered = db.execute(
            "SELECT COUNT(*) FROM analytics WHERE answered = 0"
        ).fetchone()[0]

        popular = db.execute("""
            SELECT question, COUNT(*) AS count
            FROM analytics
            GROUP BY LOWER(question)
            ORDER BY count DESC
            LIMIT 5
        """).fetchall()

    return jsonify({
        "total_questions": total,
        "faq_answers": faq_count,
        "pdf_answers": pdf_count,
        "unanswered_questions": unanswered,
        "popular_questions": [
            {
                "question": row["question"],
                "count": row["count"]
            }
            for row in popular
        ]
    })



if __name__ == "__main__":
    app.run(debug=True)
