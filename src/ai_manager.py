from pypdf import PdfReader
import ollama
import re
import io


class AIManager:

    def __init__(self):
        self.model = "qwen3:1.7b"
        self.chunk_size = 3000

    # -------------------------------------------------
    # Extract text from PDF
    # -------------------------------------------------

    def extract_text(self, file_bytes):

        pdf_file = io.BytesIO(file_bytes)

        reader = PdfReader(pdf_file)

        text = ""

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        return text

    # -------------------------------------------------
    # Split document into chunks
    # -------------------------------------------------

    def split_into_chunks(self, text):

        chunks = []

        for i in range(
            0,
            len(text),
            self.chunk_size
        ):

            chunks.append(
                text[i:i + self.chunk_size]
            )

        return chunks

    # -------------------------------------------------
    # Extract keywords from question
    # -------------------------------------------------

    def get_keywords(self, question):

        words = re.findall(
            r"\b[a-zA-Z]{3,}\b",
            question.lower()
        )

        stop_words = {
            "what",
            "what's",
            "how",
            "why",
            "when",
            "where",
            "which",
            "who",
            "does",
            "about",
            "explain",
            "define",
            "tell",
            "give",
            "the",
            "and",
            "for",
            "from",
            "with",
            "this",
            "that",
            "are",
            "is"
        }

        keywords = [
            word
            for word in words
            if word not in stop_words
        ]

        return keywords

    # -------------------------------------------------
    # Find relevant chunks
    # -------------------------------------------------

    def find_relevant_chunks(
        self,
        chunks,
        question,
        top_k=2
    ):

        keywords = self.get_keywords(
            question
        )

        scored_chunks = []

        for chunk in chunks:

            chunk_lower = chunk.lower()

            score = 0

            for keyword in keywords:

                score += chunk_lower.count(
                    keyword
                )

            scored_chunks.append(
                (score, chunk)
            )

        scored_chunks.sort(
            key=lambda item: item[0],
            reverse=True
        )

        return [
            chunk
            for score, chunk in scored_chunks[:top_k]
            if score > 0
        ]

    # -------------------------------------------------
    # Answer question using Qwen
    # -------------------------------------------------

    def answer_question(
        self,
        question,
        relevant_chunks
    ):

        context = "\n\n".join(
            relevant_chunks
        )

        prompt = f"""
You are an academic study assistant.

Answer the student's question using the provided study material.

Rules:

- Use the study material as the primary source.
- Keep the answer simple and suitable for a college student.
- Do not intentionally invent information.
- Preserve technical terms from the study material.
- If the answer is not present in the study material,
  say:

"I could not find enough information about this topic
in your notes."

Study material:

{context}

Student question:

{question}

Answer:
"""

        response = ollama.chat(

            model=self.model,

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response[
            "message"
        ][
            "content"
        ]

    # -------------------------------------------------
    # Ask question about PDF
    # -------------------------------------------------

    def ask_question(
        self,
        file_bytes,
        question
    ):

        text = self.extract_text(
            file_bytes
        )

        if not text.strip():

            return (
                "This PDF does not contain "
                "readable text."
            )

        chunks = self.split_into_chunks(
            text
        )

        relevant_chunks = (
            self.find_relevant_chunks(
                chunks,
                question
            )
        )

        if not relevant_chunks:

            return (
                "I could not find enough "
                "information about this topic "
                "in your notes."
            )

        return self.answer_question(
            question,
            relevant_chunks
        )