"""Text cleaning and PII sanitization utilities for MatchLens."""
import re
from typing import List

# Precompile PII scrubbing patterns
EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b', re.IGNORECASE)
PHONE_PATTERN = re.compile(
    r'(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,5}[-.\s]?\d{4,5}\b'
)
URL_PATTERN = re.compile(
    r'https?://[^\s]+|www\.[^\s]+|(?:linkedin\.com|github\.com|gitlab\.com)/[A-Za-z0-9._/-]+',
    re.IGNORECASE
)

# Bullet points and clean breaks
BULLET_PREFIX_PATTERN = re.compile(r'^\s*(?:[-*•–—►▪◦]+|(?:\(?\d+\)?[\.\)]))\s*')

def scrub_pii(text: str) -> str:
    """
    Scrubs contact details (emails, phone numbers, profile URLs) from text
    to ensure scoring models and feature representations remain invariant to PII.
    """
    if not text:
        return ""
    
    # Redact URLs first to prevent phone regex from matching URL digits
    cleaned = URL_PATTERN.sub("[LINK_REDACTED]", text)
    cleaned = EMAIL_PATTERN.sub("[EMAIL_REDACTED]", cleaned)
    cleaned = PHONE_PATTERN.sub("[PHONE_REDACTED]", cleaned)
    
    # Strip explicit Name/Contact header lines if present (e.g., "Name: ...", "Phone: ...")
    cleaned = re.sub(r'^(?:Name|Candidate Name|Contact|Phone|Email|Address)\s*:\s*.*$', '', cleaned, flags=re.MULTILINE | re.IGNORECASE)
    
    return cleaned


def normalize_text(text: str) -> str:
    """
    Standardizes whitespace, bullet markers, and Unicode punctuation,
    while carefully preserving programming language punctuation (C++, C#, .NET).
    """
    if not text:
        return ""

    # Normalize special dashes and quotes
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = text.replace("–", "-").replace("—", "-")
    text = text.replace("\xa0", " ") # non-breaking space
    
    # Standardize bullet symbols
    text = BULLET_PREFIX_PATTERN.sub("- ", text)
    
    # Normalize multiple whitespace except newlines
    lines = [re.sub(r'[ \t]+', ' ', line).strip() for line in text.splitlines()]
    # Remove excessive blank lines
    filtered_lines = []
    blank_run = 0
    for line in lines:
        if not line:
            blank_run += 1
            if blank_run <= 1:
                filtered_lines.append("")
        else:
            blank_run = 0
            filtered_lines.append(line)
            
    return "\n".join(filtered_lines).strip()


def split_into_clauses_and_sentences(text: str) -> List[str]:
    """
    Splits job descriptions or resumes into distinct requirement clauses or statements.
    Preserves technical terms like 'Node.js', 'v1.2', 'e.g.', 'i.e.'.
    """
    if not text:
        return []

    lines = [l.strip() for l in text.splitlines() if l.strip()]
    segments = []

    for line in lines:
        # If line starts with a bullet marker or list number (e.g. '1.' or '-'), clean the prefix
        line = BULLET_PREFIX_PATTERN.sub('', line).strip()
        if not line:
            continue
            
        # Protect abbreviations and known technical dots
        protected = line
        # Protect dots inside parentheses (e.g. (B.E./B.Tech, BCA, B.Sc. in CS))
        protected = re.sub(r'\([^)]*\)', lambda m: m.group(0).replace('.', '§'), protected)
        # Protect degree abbreviations
        protected = re.sub(r'\b(B\.?Sc|M\.?Sc|Ph\.?D|B\.?Tech|M\.?Tech|B\.?E|M\.?E|M\.?S|B\.?S|B\.?A|M\.?A|B\.?Com)\.?', 
                           lambda m: m.group(0).replace('.', '§'), protected, flags=re.IGNORECASE)
        # Protect common abbreviations
        protected = re.sub(r'\b(e\.g\.|i\.e\.|etc\.|vs\.|approx\.|dept\.|inc\.|corp\.|ltd\.)', 
                           lambda m: m.group(0).replace('.', '§'), protected, flags=re.IGNORECASE)
        protected = re.sub(r'\b([A-Za-z0-9]+)\.([A-Za-z0-9]+)\b', r'\1§\2', protected) # e.g. Node.js -> Node§js
        
        # Split on sentence enders (; or . followed by space or newline)
        raw_parts = re.split(r'[;\n]+|(?<=[.!?])\s+', protected)
        
        for part in raw_parts:
            # Restore protected dots
            restored = part.replace('§', '.').strip()
            if len(restored) > 2:
                segments.append(restored)

    return segments
