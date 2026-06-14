import re
import zipfile
from collections import Counter
from io import BytesIO
from typing import List
from xml.etree import ElementTree


STOP_WORDS = {
    "the", "and", "for", "with", "that", "this", "from", "were", "have",
    "대한", "통해", "위해", "이번", "진행", "관련", "업무", "결과", "현재",
}


def extract_text(file_name: str, content: bytes) -> str:
    suffix = file_name.lower().rsplit(".", 1)[-1] if "." in file_name else ""
    if suffix == "docx":
        return _extract_docx(content)
    if suffix in {"txt", "md"}:
        return content.decode("utf-8", errors="ignore")
    raise ValueError("지원하는 파일 형식은 .docx, .txt, .md 입니다.")


def _extract_docx(content: bytes) -> str:
    try:
        with zipfile.ZipFile(BytesIO(content)) as document:
            xml = document.read("word/document.xml")
    except (zipfile.BadZipFile, KeyError) as error:
        raise ValueError("올바른 Word(.docx) 파일이 아닙니다.") from error

    root = ElementTree.fromstring(xml)
    namespace = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    paragraphs = []
    for paragraph in root.iter(namespace + "p"):
        text = "".join(node.text or "" for node in paragraph.iter(namespace + "t"))
        if text.strip():
            paragraphs.append(text.strip())
    return "\n".join(paragraphs)


def summarize(text: str, max_sentences: int = 4) -> str:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return "요약할 내용이 없습니다."

    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?。])\s+|\n+", text)
        if sentence.strip()
    ]
    if len(sentences) <= max_sentences:
        return "\n".join(f"• {sentence}" for sentence in sentences)

    words = re.findall(r"[A-Za-z0-9가-힣]{2,}", normalized.lower())
    frequencies = Counter(word for word in words if word not in STOP_WORDS)

    ranked: List[tuple] = []
    for index, sentence in enumerate(sentences):
        sentence_words = re.findall(r"[A-Za-z0-9가-힣]{2,}", sentence.lower())
        score = sum(frequencies[word] for word in sentence_words)
        ranked.append((score / max(len(sentence_words), 1), index, sentence))

    selected = sorted(
        sorted(ranked, reverse=True)[:max_sentences],
        key=lambda item: item[1],
    )
    return "\n".join(f"• {item[2]}" for item in selected)
