"""
Paper Parser — extracts structured sections from PDF files or arXiv URLs.
"""

import re
import httpx


class PaperParser:
    SECTION_PATTERNS = {
        "abstract": r"(?i)abstract[\s\n:]+(.+?)(?=\n\s*\n|\d+\s+introduction|introduction)",
        "introduction": r"(?i)(?:\d+\.?\s+)?introduction[\s\n]+(.+?)(?=\n\s*\d+\.?\s+[A-Z]|\n\s*related work|\n\s*background)",
        "methodology": r"(?i)(?:\d+\.?\s+)?(?:method(?:ology)?|approach|proposed method|our method|framework)[\s\n]+(.+?)(?=\n\s*\d+\.?\s+[A-Z]|\n\s*experiment|\n\s*result)",
        "experiments": r"(?i)(?:\d+\.?\s+)?experiment[s]?[\s\n]+(.+?)(?=\n\s*\d+\.?\s+[A-Z]|\n\s*conclusion|\n\s*discussion)",
        "results": r"(?i)(?:\d+\.?\s+)?result[s]?[\s\n]+(.+?)(?=\n\s*\d+\.?\s+[A-Z]|\n\s*conclusion|\n\s*discussion)",
        "conclusion": r"(?i)(?:\d+\.?\s+)?conclusion[s]?[\s\n]+(.+?)(?=\n\s*reference[s]?|\n\s*acknowledgment|\Z)",
        "contributions": r"(?i)(?:our\s+)?(?:main\s+)?contribution[s]?[:\s\n]+(.+?)(?=\n\s*\n|\n\s*\d+\.?\s+[A-Z])",
    }
    
    def __init__(self):
        self._parse_cache = {}  # Cache parsed papers

    def parse(self, source: str) -> dict:
        """Parse a paper from PDF path or arXiv URL/ID."""
        # Check cache first
        cache_key = hash(source)
        if cache_key in self._parse_cache:
            return self._parse_cache[cache_key]
        
        if source.startswith("http") and "arxiv.org" in source:
            result = self._parse_arxiv(source)
        elif source.startswith("http"):
            result = self._parse_url(source)
        else:
            result = self._parse_pdf(source)
        
        # Cache the result
        self._parse_cache[cache_key] = result
        return result

    def _parse_pdf(self, path: str) -> dict:
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(path)
            full_text = ""
            # Only read first 5 pages for speed (usually contains abstract, intro, methods)
            max_pages = min(5, len(doc))
            for i in range(max_pages):
                full_text += doc[i].get_text()
            doc.close()
            return self._extract_sections(full_text, {"source": path})
        except ImportError:
            raise RuntimeError("PyMuPDF not installed. Run: pip install pymupdf")
        except Exception as e:
            raise RuntimeError(f"Failed to parse PDF: {e}")

    def _parse_arxiv(self, url: str) -> dict:
        arxiv_id = self._extract_arxiv_id(url)
        if not arxiv_id:
            raise ValueError(f"Could not extract arXiv ID from: {url}")

        meta = self._fetch_arxiv_meta(arxiv_id)
        abstract_text = meta.get("abstract", "")

        # Try to get full text via ar5iv
        full_text = self._fetch_ar5iv_text(arxiv_id) or ""

        paper = {
            "meta": meta,
            "abstract": abstract_text,
            "full_text": full_text,
        }

        if full_text:
            sections = self._extract_sections_from_text(full_text)
            paper.update(sections)
        else:
            paper["introduction"] = ""
            paper["methodology"] = ""
            paper["experiments"] = ""
            paper["conclusion"] = ""
            paper["contributions"] = ""

        return paper

    def _parse_url(self, url: str) -> dict:
        try:
            resp = httpx.get(url, timeout=10, follow_redirects=True)  # Reduced from 15s
            text = resp.text
            return self._extract_sections(text, {"source": url})
        except Exception as e:
            raise RuntimeError(f"Failed to fetch URL: {e}")

    def _extract_arxiv_id(self, url: str) -> str | None:
        patterns = [
            r"arxiv\.org/abs/(\d{4}\.\d{4,5}(?:v\d+)?)",
            r"arxiv\.org/pdf/(\d{4}\.\d{4,5}(?:v\d+)?)",
            r"^(\d{4}\.\d{4,5}(?:v\d+)?)$",
        ]
        for p in patterns:
            m = re.search(p, url)
            if m:
                return m.group(1)
        return None

    def _fetch_arxiv_meta(self, arxiv_id: str) -> dict:
        clean_id = re.sub(r"v\d+$", "", arxiv_id)
        api_url = f"http://export.arxiv.org/api/query?id_list={clean_id}"
        try:
            resp = httpx.get(api_url, timeout=10)  # Reduced from 15s
            text = resp.text
            title = re.search(r"<title>(.+?)</title>", text, re.DOTALL)
            abstract = re.search(r"<summary>(.+?)</summary>", text, re.DOTALL)
            authors_raw = re.findall(r"<name>(.+?)</name>", text)
            published = re.search(r"<published>(.+?)</published>", text)

            return {
                "arxiv_id": arxiv_id,
                "title": title.group(1).strip() if title else "Unknown",
                "abstract": abstract.group(1).strip() if abstract else "",
                "authors": authors_raw[:5],
                "year": published.group(1)[:4] if published else "",
                "url": f"https://arxiv.org/abs/{arxiv_id}",
            }
        except Exception:
            return {"arxiv_id": arxiv_id, "title": "Unknown", "abstract": "", "authors": []}

    def _fetch_ar5iv_text(self, arxiv_id: str) -> str | None:
        clean_id = re.sub(r"v\d+$", "", arxiv_id)
        url = f"https://ar5iv.labs.arxiv.org/html/{clean_id}"
        try:
            # Reduced timeout from 20s to 5s for faster fallback
            resp = httpx.get(url, timeout=5, follow_redirects=True)
            if resp.status_code == 200:
                from html.parser import HTMLParser

                class TextExtractor(HTMLParser):
                    def __init__(self):
                        super().__init__()
                        self.text_parts = []
                        self.skip = False
                        self.char_count = 0

                    def handle_starttag(self, tag, attrs):
                        if tag in ("script", "style", "nav", "header", "footer"):
                            self.skip = True

                    def handle_endtag(self, tag):
                        if tag in ("script", "style", "nav", "header", "footer"):
                            self.skip = False

                    def handle_data(self, data):
                        if not self.skip and self.char_count < 15000:  # Reduced from 20k
                            cleaned = data.strip()
                            if cleaned:
                                self.text_parts.append(cleaned)
                                self.char_count += len(cleaned)

                parser = TextExtractor()
                parser.feed(resp.text)
                return " ".join(parser.text_parts)[:15000]
        except Exception:
            # Silently fail and fall back to abstract parsing
            pass
        return None

    def _extract_sections(self, text: str, base_meta: dict) -> dict:
        # Guess title from first non-empty line
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        title_guess = lines[0][:120] if lines else "Unknown"

        meta = base_meta.copy()
        meta.setdefault("title", title_guess)

        paper = {"meta": meta, "full_text": text[:15000]}  # Reduced from 20k
        sections = self._extract_sections_from_text(text)
        paper.update(sections)
        return paper

    def _extract_sections_from_text(self, text: str) -> dict:
        out = {}
        for section, pattern in self.SECTION_PATTERNS.items():
            m = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            out[section] = m.group(1).strip()[:2000] if m else ""
        return out
