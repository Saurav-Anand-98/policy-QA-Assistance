"""
Display Module
Function: displayInformation()
Purpose: Format and display answers with references
"""

from typing import List, Tuple, Dict


class DisplayManager:
    """
    Handle display and formatting of information
    """
    
    @staticmethod
    def display_information(answer: str, references: List[str]):
        """Display answer with references"""
        print("\n" + "=" * 70)
        print("✨ Answer:")
        print("-" * 70)
        print(answer)
        print("=" * 70)
        
        if references:
            print("\n📚 Referenced Sections:")
            for ref in references:
                print(f"   • {ref}")
        print()
    
    @staticmethod
    def display_search_results(results: List[Tuple[str, str, float]]):
        """Display search results"""
        if not results:
            print("\n❌ No results found")
            print("💡 Tip: Try keywords like 'coverage', 'claim', 'waiting', 'premium'\n")
            return
        
        print(f"\n✨ Found {len(results)} results:\n")
        for i, (section, snippet, score) in enumerate(results, 1):
            print(f"{i}. {section} (Score: {int(score)})")
            print(f"   {snippet[:200]}...\n")
    
    @staticmethod
    def display_classification(classification: Dict[str, int]):
        """Display coverage classification"""
        if not classification:
            print("\n❌ No coverage types identified\n")
            return
        
        print("\n✨ Coverage Analysis:\n")
        for category, count in classification.items():
            bar = "█" * min(count // 5, 20)
            print(f"   {category:25s} {bar} {count}")
        print()
    
    @staticmethod
    def display_metadata(metadata: Dict):
        """Display document metadata"""
        print(f"   Sections: {metadata['total_sections']}")
        print(f"   Characters: {metadata['total_chars']:,}")
    
    @staticmethod
    def display_sections(sections: Dict[str, str]):
        """Display list of sections"""
        print(f"Total sections: {len(sections)}\n")
        for i, name in enumerate(sections.keys(), 1):
            print(f"{i}. {name}")
        print()
    
    @staticmethod
    def display_menu_multi():
        """Display main menu with multi-document support"""
        print("\n" + "=" * 70)
        print("📄 PolicyQA - Multi-Document Assistant")
        print("=" * 70)
        print("📁 Document Management:")
        print("  1. Load New Document (PDF/TXT)")
        print("  2. List Loaded Documents")
        print("  3. Select Active Document")
        print()
        print("🔍 Query & Analysis:")
        print("  4. Search Terms")
        print("  5. Classify Coverage")
        print("  6. Summarize Sections")
        print("  7. Ask Question (with document selection)")
        print("  8. List Sections")
        print("  9. Remove Document")
        print()
        print(" 10. Exit")
        print("=" * 70)
