import os
import re
import requests
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# API Keys
gemini_key = os.getenv("GEMINI_API_KEY")
groq_key = os.getenv("GROQ_API_KEY")

if gemini_key:
    genai.configure(api_key=gemini_key)


def _is_skill_query(query: str) -> bool:
    """Returns True when the user query clearly asks for skills or technologies."""
    query_lower = query.lower()
    skill_keywords = [
        "skill",
        "skills",
        "technology",
        "technologies",
        "stack",
        "tool",
        "tools",
        "experience",
        "expertise",
        "framework",
        "library",
    ]
    return any(keyword in query_lower for keyword in skill_keywords)


def _parse_skill_items(text: str) -> list[str]:
    items = re.split(r"[,;•\n]+", text)
    skills = []
    seen = set()

    for item in items:
        normalized = item.strip(" .-–")
        if not normalized:
            continue

        lower = normalized.lower()
        if any(skip in lower for skip in ["certificate", "completed", "project", "application", "solution", "document", "question", "answer"]):
            continue

        if lower not in seen:
            seen.add(lower)
            skills.append(normalized)

    return skills


def _extract_skills_from_chunks(chunks: list[str]) -> list[str]:
    skill_entries = []
    seen = set()

    for chunk in chunks:
        # Extract explicit skill lists from headings and common resume sections.
        for match in re.findall(r"(?i)(?:Tech Stack|Tools|Non[ –-]*technical|Prompt Engineering|Query)\s*[:\-–]\s*(.+)", chunk):
            for skill in _parse_skill_items(match):
                if skill.lower() not in seen:
                    seen.add(skill.lower())
                    skill_entries.append(skill)

        for match in re.findall(r"(?i)Full stack\s*\(([^)]+)\)", chunk):
            for skill in _parse_skill_items(match):
                if skill.lower() not in seen:
                    seen.add(skill.lower())
                    skill_entries.append(skill)

        # Add obvious acronym-based stacks when mentioned directly.
        if re.search(r"\bMERN\b", chunk, flags=re.I) and "mern" not in seen:
            seen.add("mern")
            skill_entries.append("MERN")

    return skill_entries


def _extractive_answer_from_chunks(chunks: list[str]) -> str:
    """Return a simple extractive answer from the top retrieved chunks."""
    for chunk in chunks:
        sentences = re.split(r"(?<=[.!?])\s+", chunk.strip())
        if sentences:
            candidate = sentences[0].strip()
            if len(candidate) > 20:
                return candidate

    # fallback to the first chunk if no sentence-based answer was found
    if chunks:
        return " ".join(chunks[0].split()[:60]) + "..."

    return ""


def generate_answer(query: str, context_chunks: list[str]) -> dict:
    """
    Generates an answer using the provided context chunks.
    Tries Gemini first, then Groq as fallback.
    Returns a dict with 'answer' (str) and 'api_failed' (bool).
    """
    if not context_chunks:
        return {
            "answer": "Answer not found in the document.",
            "api_failed": False
        }

    # Combine the top chunks into a single context string
    context = "\n\n".join(context_chunks)

    prompt = f"""You are a document-based question answering system.
Answer ONLY from the given context below. Do not use any outside knowledge.
Give a clear, concise, and direct answer to the question.
If the answer is not found in the context, say 'Answer not found in the document.'

Context:
{context}

Question:
{query}

Answer:"""

    # Try Groq first (free & fast), then Gemini
    if groq_key:
        result = _try_groq(prompt)
        if result:
            # If the model explicitly says this, try an extractive fallback instead
            if result.strip().lower() in {"answer not found in the document.", "answer not found in the document"}:
                extracted = _extractive_answer_from_chunks(context_chunks)
                if extracted:
                    answer = f"Based on the document, {extracted}"
                    if answer[-1] not in ".!?":
                        answer += "."
                    answer += "\n\nℹ️ Note: Used the retrieved document passages after the model returned no direct answer."
                    return {"answer": answer, "api_failed": True}
            return {"answer": result, "api_failed": False}

    if gemini_key:
        result = _try_gemini(prompt)
        if result:
            if result.strip().lower() in {"answer not found in the document.", "answer not found in the document"}:
                extracted = _extractive_answer_from_chunks(context_chunks)
                if extracted:
                    answer = f"Based on the document, {extracted}"
                    if answer[-1] not in ".!?":
                        answer += "."
                    answer += "\n\nℹ️ Note: Used the retrieved document passages after the model returned no direct answer."
                    return {"answer": answer, "api_failed": True}
            return {"answer": result, "api_failed": False}

    # All APIs failed — if the question is skill-related, extract skills directly.
    if _is_skill_query(query):
        skills = _extract_skills_from_chunks(context_chunks)
        if skills:
            answer = "Skills found in the document:\n\n"
            answer += "\n".join(f"- {skill}" for skill in skills)
            answer += "\n\nℹ️ Note: Extracted skills directly from the relevant passages."
            return {
                "answer": answer,
                "api_failed": True
            }

    extracted = _extractive_answer_from_chunks(context_chunks)
    if extracted:
        answer = f"Based on the document, {extracted}"
        if answer[-1] not in ".!?":
            answer += "."
        answer += "\n\nℹ️ Note: Used the retrieved document passages because the LLM was unavailable."
        return {"answer": answer, "api_failed": True}

    return _fallback_answer(context_chunks)


def _try_groq(prompt: str) -> str | None:
    """Call Groq API (OpenAI-compatible) for answer generation."""
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {groq_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": "You are a precise document question answering assistant. Answer only from the provided context."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1,
                "max_tokens": 1024,
            },
            timeout=30,
        )
        if response.status_code == 200:
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        else:
            print(f"Groq API error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Groq API exception: {e}")
        return None


def _try_gemini(prompt: str) -> str | None:
    """Call Google Gemini API for answer generation."""
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(temperature=0.0)
        )
        return response.text.strip()
    except Exception as e:
        print(f"Gemini API error: {e}")
        return None


def _fallback_answer(chunks: list[str]) -> dict:
    """
    Builds a clean formatted answer from the retrieved chunks
    when no LLM API is available.
    """
    cleaned = []
    for chunk in chunks:
        text = " ".join(chunk.split())
        if len(text) > 500:
            text = text[:500] + "..."
        cleaned.append(text)

    answer = "Based on the document, here are the most relevant passages:\n\n"
    for i, text in enumerate(cleaned, 1):
        answer += f"📄 Passage {i}:\n{text}\n\n"

    answer += "ℹ️ Note: AI summarization is currently unavailable. Showing extracted passages directly."

    return {
        "answer": answer,
        "api_failed": True
    }
