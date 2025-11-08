# src/models/article.py
class Article:
    def __init__(self, title, authors, abstract, keywords, year, doi, source, citation_key=""):
        self.title = title
        self.authors = authors if authors else []
        self.abstract = abstract if abstract else ""
        self.keywords = keywords if keywords else []
        self.year = year if year else "Unknown"
        self.doi = doi if doi else ""
        self.source = source if source else "Unknown"
        self.citation_key = citation_key
    
    def __str__(self):
        authors_str = ", ".join(self.authors[:2]) + ("..." if len(self.authors) > 2 else "")
        return f"'{self.title[:50]}...' by {authors_str} ({self.year})"
    
    def to_dict(self):
        return {
            'title': self.title,
            'authors': self.authors,
            'abstract': self.abstract,
            'keywords': self.keywords,
            'year': self.year,
            'doi': self.doi,
            'source': self.source,
            'citation_key': self.citation_key
        }
    
    def get_short_info(self):
        """Información resumida para display"""
        return f"{self.title[:60]}... ({self.year}) - {self.source}"