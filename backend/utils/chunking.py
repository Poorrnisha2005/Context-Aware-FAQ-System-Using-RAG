import re

def clean_text(text: str) -> str:
    """Removes extra whitespaces and newlines from the text."""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def chunk_text(text: str, chunk_size_words: int = 250, overlap_words: int = 50) -> list[str]:
    """
    Splits text into chunks of `chunk_size_words` with an overlap of `overlap_words`.
    """
    text = clean_text(text)
    words = text.split()
    
    chunks = []
    if not words:
        return chunks

    i = 0
    while i < len(words):
        chunk = words[i : i + chunk_size_words]
        chunks.append(" ".join(chunk))
        
        # Move forward by chunk_size_words - overlap_words
        step = chunk_size_words - overlap_words
        if step <= 0:
            step = chunk_size_words # Fallback if overlap is somehow >= chunk_size
        
        i += step
        
        # Stop if we've reached the end
        if i >= len(words):
            break
            
    return chunks
