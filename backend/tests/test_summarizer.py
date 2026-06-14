import io
import unittest
import zipfile

from app.summarizer import extract_text, summarize


class SummarizerTest(unittest.TestCase):
    def test_text_summary_uses_bullets(self):
        result = summarize(
            "수율 분석을 완료했습니다. 주요 원인을 확인했습니다. "
            "개선안을 현장에 적용했습니다. 다음 주 효과를 확인합니다."
        )
        self.assertTrue(result.startswith("• "))
        self.assertIn("수율", result)

    def test_extracts_text_from_docx(self):
        document_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
          <w:body>
            <w:p><w:r><w:t>첫 번째 문장</w:t></w:r></w:p>
            <w:p><w:r><w:t>두 번째 문장</w:t></w:r></w:p>
          </w:body>
        </w:document>
        """
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("word/document.xml", document_xml)

        result = extract_text("report.docx", buffer.getvalue())
        self.assertEqual(result, "첫 번째 문장\n두 번째 문장")


if __name__ == "__main__":
    unittest.main()
