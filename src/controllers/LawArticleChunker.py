"""Law article chunker: one chunk per article (long articles in parts), with law/article metadata and a report."""
import re
from dataclasses import dataclass, field
from typing import Any

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.helpers.Constants import (
    ARTICLE_EXTRA_DIGITS, ARTICLE_HEADING_PATTERN, ARTICLE_HEADING_PREFIX_PATTERN, ARTICLE_PART_OVERLAP_CHARACTERS,
    ARTICLE_REPEAT_WORD, ARTICLE_WESTERN_DIGITS, CHAPTER_HEADING_PATTERN, CHAPTER_LEVEL_SEPARATOR,
    CHAPTER_LEVEL_WORDS, CHAPTER_TITLE_SEPARATOR, LAW_SECTION_ISSUANCE, LAW_SECTION_LAW,
)

DIGITS_TRANSLATION = str.maketrans(ARTICLE_EXTRA_DIGITS, ARTICLE_WESTERN_DIGITS)


@dataclass
class LawInfo:
    """
    Purpose: Which law a file is; comes from the /process request so the same code works for any law.
    """

    law_name: str
    law_number: str
    law_year: int


@dataclass
class LawArticle:
    """
    Purpose: One article found in the text: its heading, where it sits and its body lines.
    """

    number: int
    label: str
    heading: str
    line_no: int
    section_index: int
    chapter: str | None
    body_lines: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        """
        Purpose: The article as stored: heading line, then the body.
        Returns:
            Heading and body joined by a new line, without surrounding blank lines.
        """
        body = "\n".join(self.body_lines).strip()
        return f"{self.heading}\n{body}" if body else self.heading


@dataclass
class LawChunkingResult:
    """
    Purpose: Output of LawArticleChunker.split: the chunks and the quality report.
    """

    chunks: list[Document]
    report: dict[str, Any]


def to_western_digits(text: str) -> str:
    """
    Purpose: Read Arabic-Indic and Persian digits as Western digits.
    Args:
        text: any text.
    Returns:
        The same text with ٠-٩ and ۰-۹ replaced by 0-9.
    """
    return text.translate(DIGITS_TRANSLATION)


def build_article_label(number: int, repeat: str | None) -> str:
    """
    Purpose: Build the label shown for an article, e.g. "5" or "5 مكرر" or "5 مكرر 2".
    Args:
        number: article number.
        repeat: the "مكرر" part of the heading, or None.
    Returns:
        The label.
    """
    if not repeat:
        return str(number)
    repeat_number = re.sub(r"\D", "", to_western_digits(repeat))
    suffix = f"{ARTICLE_REPEAT_WORD} {repeat_number}" if repeat_number else ARTICLE_REPEAT_WORD
    return f"{number} {suffix}"


class LawTextParser:
    """
    Purpose: Walk a law's lines once and collect its articles, chapters and the unused heading lines.
    """

    def __init__(self) -> None:
        """
        Purpose: Compile the patterns from Constants and start with an empty state.
        """
        self.heading_pattern = re.compile(ARTICLE_HEADING_PATTERN)
        self.heading_prefix_pattern = re.compile(ARTICLE_HEADING_PREFIX_PATTERN)
        self.chapter_pattern = re.compile(CHAPTER_HEADING_PATTERN)
        self.articles: list[LawArticle] = []
        self.unused_headings: list[dict[str, Any]] = []
        self.chapters: dict[str, list[str]] = {}
        self.reading_chapter_title = False

    def parse(self, text: str) -> list[LawArticle]:
        """
        Purpose: Split the text into articles.
        Args:
            text: the whole law text.
        Returns:
            Articles in text order; empty when no line is a heading. unused_headings is filled on the way.
        """
        for line_no, line in enumerate(text.splitlines(), start=1):
            self.read_line(line=line, line_no=line_no)
        return self.articles

    def read_line(self, line: str, line_no: int) -> None:
        """
        Purpose: Decide whether one line is an article heading, a chapter heading, a chapter title or article body.
        Args:
            line: the line text.
            line_no: 1-based line number (for the report).
        """
        heading = self.heading_pattern.match(line)
        if heading:
            self.start_article(heading=heading, line=line, line_no=line_no)
            return
        chapter = self.chapter_pattern.match(line)
        if chapter:
            self.start_chapter(chapter=chapter)
            return
        if self.heading_prefix_pattern.match(line):
            self.unused_headings.append({"line": line_no, "text": line.strip()})
        if self.reading_chapter_title:
            if line.strip():
                self.chapters[next(reversed(self.chapters))].append(line.strip())
            return
        if self.articles:
            self.articles[-1].body_lines.append(line)

    def start_article(self, heading: re.Match, line: str, line_no: int) -> None:
        """
        Purpose: Open a new article; plain article 1 after any other article opens a new section.
        Args:
            heading: match of ARTICLE_HEADING_PATTERN.
            line: the heading line.
            line_no: 1-based line number.
        """
        number = int(to_western_digits(heading.group("number")))
        repeat = heading.group("repeat")
        section_index = self.articles[-1].section_index if self.articles else 1
        if self.articles and number == 1 and not repeat:
            section_index += 1
        self.reading_chapter_title = False
        self.articles.append(LawArticle(
            number=number, label=build_article_label(number=number, repeat=repeat), heading=line.strip(),
            line_no=line_no, section_index=section_index, chapter=self.current_chapter(),
        ))

    def start_chapter(self, chapter: re.Match) -> None:
        """
        Purpose: Open a chapter heading; it clears the lower levels (a new "الباب" clears "الفصل").
        Args:
            chapter: match of CHAPTER_HEADING_PATTERN.
        """
        level = chapter.group("level")
        lower_levels = CHAPTER_LEVEL_WORDS[CHAPTER_LEVEL_WORDS.index(level):]
        self.chapters = {name: parts for name, parts in self.chapters.items() if name not in lower_levels}
        title = chapter.group("title")
        self.chapters[level] = [f"{level} {chapter.group('ordinal')}"] + ([title.strip()] if title else [])
        self.reading_chapter_title = True

    def current_chapter(self) -> str | None:
        """
        Purpose: The chapter path the next article belongs to.
        Returns:
            e.g. "الباب الأول: أحكام عامة / الفصل الثاني", or None before any chapter heading.
        """
        if not self.chapters:
            return None
        parts = [
            parts[0] + (CHAPTER_TITLE_SEPARATOR + " ".join(parts[1:]) if len(parts) > 1 else "")
            for parts in self.chapters.values()
        ]
        return CHAPTER_LEVEL_SEPARATOR.join(parts)


class LawArticleChunker:
    """
    Purpose: Turn a law's text into chunks, one per article, split further only when an article is too long.
    """

    def __init__(self, max_characters: int, overlap_characters: int = ARTICLE_PART_OVERLAP_CHARACTERS) -> None:
        """
        Purpose: Keep the size limit of one chunk.
        Args:
            max_characters: longest chunk allowed (the embedding model's limit).
            overlap_characters: characters shared between parts of one long article.
        """
        self.max_characters = max_characters
        self.overlap_characters = overlap_characters

    def split(self, text: str, law: LawInfo) -> LawChunkingResult:
        """
        Purpose: Chunk a law text by article and report what was found.
        Args:
            text: the whole law text.
            law: law name, number and year for the metadata.
        Returns:
            LawChunkingResult; chunks is empty (report["articles_found"] == 0) when no heading was found.
        """
        parser = LawTextParser()
        articles = parser.parse(text=text)
        sections_count = max((article.section_index for article in articles), default=0)
        chunks = [
            chunk
            for article in articles
            for chunk in self.build_article_chunks(article=article, law=law, sections_count=sections_count)
        ]
        report = build_report(articles=articles, unused_headings=parser.unused_headings, sections_count=sections_count)
        report["chunks"] = len(chunks)
        return LawChunkingResult(chunks=chunks, report=report)

    def build_article_chunks(self, article: LawArticle, law: LawInfo, sections_count: int) -> list[Document]:
        """
        Purpose: Make the chunk(s) of one article; every part starts with the heading and has the same metadata.
        Args:
            article: the article.
            law: law name, number and year.
            sections_count: how many numbered parts the law has (decides the section name).
        Returns:
            One Document, or several when the article is longer than max_characters.
        """
        parts = self.split_article_text(article=article)
        metadata = {
            "law_name": law.law_name,
            "law_number": law.law_number,
            "law_year": law.law_year,
            "article_number": article.number,
            "article_label": article.label,
            "section": section_name(section_index=article.section_index, sections_count=sections_count),
            "section_index": article.section_index,
            "chapter": article.chapter,
            "chunk_count": len(parts),
        }
        return [
            Document(page_content=part, metadata={**metadata, "chunk_index": index})
            for index, part in enumerate(parts, start=1)
        ]

    def split_article_text(self, article: LawArticle) -> list[str]:
        """
        Purpose: Keep a short article whole; cut a long one into parts that each repeat the heading line.
        Args:
            article: the article.
        Returns:
            Texts no longer than max_characters (unless the heading alone is longer).
        """
        if len(article.text) <= self.max_characters:
            return [article.text]
        body_size = max(self.max_characters - len(article.heading) - 1, 1)
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=body_size,
            chunk_overlap=min(self.overlap_characters, body_size // 2),
            length_function=len,
        )
        body = "\n".join(article.body_lines).strip()
        return [f"{article.heading}\n{part}" for part in splitter.split_text(body)]


def section_name(section_index: int, sections_count: int) -> str:
    """
    Purpose: Name a numbered part: one sequence is "law"; with more, the first is "issuance" and the rest "law".
    Args:
        section_index: 1-based part number.
        sections_count: how many parts the text has.
    Returns:
        LAW_SECTION_ISSUANCE or LAW_SECTION_LAW.
    """
    if sections_count > 1 and section_index == 1:
        return LAW_SECTION_ISSUANCE
    return LAW_SECTION_LAW


def build_report(articles: list[LawArticle], unused_headings: list[dict[str, Any]],
                 sections_count: int) -> dict[str, Any]:
    """
    Purpose: Summarise the split so a person can check it against the real law.
    Args:
        articles: parsed articles.
        unused_headings: lines that start like a heading but were not used as one.
        sections_count: how many numbered parts the text has.
    Returns:
        {"articles_found", "sections": [{section_index, section, articles, missing_numbers, duplicates}],
         "longest_article": {article_label, section_index, characters} or None, "unused_headings"}.
    """
    sections = [
        section_report(
            articles=[article for article in articles if article.section_index == index],
            section_index=index, sections_count=sections_count,
        )
        for index in range(1, sections_count + 1)
    ]
    longest = max(articles, key=lambda article: len(article.text), default=None)
    return {
        "articles_found": len(articles),
        "sections": sections,
        "longest_article": None if longest is None else {
            "article_label": longest.label, "section_index": longest.section_index, "characters": len(longest.text),
        },
        "unused_headings": unused_headings,
    }


def section_report(articles: list[LawArticle], section_index: int, sections_count: int) -> dict[str, Any]:
    """
    Purpose: Report one numbered part: missing plain numbers from 1 to the highest, and repeated labels.
    Args:
        articles: the part's articles.
        section_index: 1-based part number.
        sections_count: how many parts the text has.
    Returns:
        {section_index, section, articles, missing_numbers, duplicates}.
    """
    numbers = {article.number for article in articles if article.label == str(article.number)}
    labels = [article.label for article in articles]
    return {
        "section_index": section_index,
        "section": section_name(section_index=section_index, sections_count=sections_count),
        "articles": len(articles),
        "missing_numbers": sorted(set(range(1, max(numbers, default=0) + 1)) - numbers),
        "duplicates": sorted({label for label in labels if labels.count(label) > 1}),
    }
