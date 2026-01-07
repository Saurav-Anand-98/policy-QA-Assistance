"""
PolicyQA - Main Entry Point
Complete multi-document assistant with casual conversation
"""

import os
import sys
from typing import Dict, List
from config import Config
from parser import PolicyParser
from search import SemanticSearchEngine
from classifier import CoverageClassifier
from summarizer import SectionSummarizer
from display import DisplayManager
from groq_api import GroqAPI


class PolicyQA:
    """Main PolicyQA Application"""
    
    def __init__(self):
        # Initialize configuration
        self.config = Config()
        
        if not self.config.validate():
            sys.exit(1)
        
        # Multi-document storage
        self.documents: Dict[str, Dict] = {}
        self.active_document: str = None
        
        # Initialize components
        self.classifier = CoverageClassifier()
        self.summarizer = SectionSummarizer(self.config)
        self.display = DisplayManager()
        self.groq_api = GroqAPI(self.config)
        
        # Casual responses
        self.casual_greetings = {
            'hi': "Hey! 👋 Kaise help kar sakta hoon? Policy ke baare mein kuch puchho!",
            'hello': "Hello! 😊 Batao, kya jaanna hai policy ke baare mein?",
            'hey': "Hey there! 🙋‍♂️ Policy questions pucho freely!",
            'hii': "Hii! 👋 Main ready hoon help karne ke liye. Kya pucho ge?",
            'namaste': "Namaste! 🙏 Batao kaise help kar sakta hoon?",
            'thanks': "You're welcome yaar! 😊 Aur kuch help chahiye?",
            'thank you': "Arre no problem! 🎉 Koi aur doubt?",
            'ok': "Cool! 👍 Koi aur question?",
            'okay': "Theek hai! 😊 Aur kya puchna hai?",
            'good': "Great! 😊 Kuch aur help chahiye?",
        }
    
    def load_document(self, filepath: str) -> bool:
        """Load and parse policy document"""
        print("📂 Loading document...")
        
        if not os.path.exists(filepath):
            print(f"❌ File not found: {filepath}")
            return False
        
        doc_name = os.path.basename(filepath)
        
        if doc_name in self.documents:
            print(f"⚠️  '{doc_name}' already loaded!")
            choice = input("Reload? (y/n): ").strip().lower()
            if choice != 'y':
                return False
        
        parser = PolicyParser(filepath)
        
        if not parser.parse_text():
            print("❌ Failed to parse document")
            return False
        
        sections = parser.get_sections()
        raw_text = parser.get_raw_text()
        search_engine = SemanticSearchEngine(sections, raw_text, self.config)
        
        self.documents[doc_name] = {
            'parser': parser,
            'search_engine': search_engine,
            'raw_text': raw_text,
            'sections': sections
        }
        
        self.active_document = doc_name
        
        print(f"\n✅ Loaded: {doc_name}")
        self.display.display_metadata(parser.get_metadata())
        print(f"📌 Active: {doc_name}\n")
        
        return True
    
    def list_loaded_documents(self):
        """List all loaded documents"""
        if not self.documents:
            print("\n❌ No documents loaded!\n")
            return
        
        print("\n" + "="*70)
        print("📚 Loaded Documents:")
        print("="*70)
        
        for i, (doc_name, doc_data) in enumerate(self.documents.items(), 1):
            marker = "✅ ACTIVE" if doc_name == self.active_document else "  "
            meta = doc_data['parser'].get_metadata()
            print(f"{i}. {doc_name} {marker}")
            print(f"   Sections: {meta['total_sections']}, Characters: {meta['total_chars']:,}")
        print()
    
    def select_document(self):
        """Select active document"""
        if not self.documents:
            print("\n❌ No documents loaded!\n")
            return
        
        if len(self.documents) == 1:
            print(f"\n✅ Only one document: {self.active_document}\n")
            return
        
        doc_list = list(self.documents.keys())
        print("\n📄 Select Active Document:")
        for i, doc_name in enumerate(doc_list, 1):
            marker = "✅" if doc_name == self.active_document else "  "
            print(f"{marker} {i}. {doc_name}")
        
        choice = input("\nSelect number: ").strip()
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(doc_list):
                self.active_document = doc_list[idx]
                print(f"\n✅ Active: {self.active_document}\n")
        except:
            print("❌ Invalid!")
    
    def get_active_doc_data(self):
        """Get active document data"""
        if not self.active_document or self.active_document not in self.documents:
            return None
        return self.documents[self.active_document]
    
    def search_terms(self):
        """Search for specific terms"""
        doc_data = self.get_active_doc_data()
        if not doc_data:
            print("❌ No active document! Load a document first.\n")
            return
        
        print(f"🔍 Searching in: {self.active_document}\n")
        
        query = input("Search: ").strip()
        if not query:
            return
        
        print("⏳ Searching...")
        results = doc_data['search_engine'].search_text(query)
        self.display.display_search_results(results)
    
    def classify_coverage(self):
        """Classify coverage types"""
        doc_data = self.get_active_doc_data()
        if not doc_data:
            print("❌ No active document!\n")
            return
        
        print(f"📊 Analyzing: {self.active_document}\n")
        classification = self.classifier.classify_text(doc_data['raw_text'])
        self.display.display_classification(classification)
    
    def summarize_sections(self):
        """Summarize sections"""
        doc_data = self.get_active_doc_data()
        if not doc_data:
            print("❌ No active document!\n")
            return
        
        sections = doc_data['sections']
        print(f"\n📝 Summarizing from: {self.active_document}")
        print(f"Total sections: {len(sections)}\n")
        
        # Show section names
        for i, name in enumerate(sections.keys(), 1):
            print(f"{i}. {name}")
        
        choice = input("\nWhich section? (number or 'all'): ").strip()
        
        if choice.lower() == 'all':
            print("\n⏳ Summarizing sections...")
            summaries = self.summarizer.summarize_multiple(sections)
            
            for section_name, summary in summaries.items():
                print(f"\n📌 {section_name}")
                print(f"   {summary}")
        else:
            try:
                idx = int(choice) - 1
                section_name = list(sections.keys())[idx]
                content = sections[section_name]
                
                print(f"\n⏳ Summarizing: {section_name}...")
                summary = self.summarizer.summarize_text(content)
                print(f"\n✨ Summary:\n{summary}")
            except:
                print("❌ Invalid choice")
    
    def ask_question(self):
        """Ask question with document selection - Continuous mode"""
        if not self.documents:
            print("❌ No documents loaded!\n")
            return
        
        # Select document target once
        target_doc = self._select_question_target()
        
        print("\n" + "="*70)
        print("💬 Q&A Session Started")
        print("="*70)
        print(f"📄 Querying: {target_doc}")
        print("💡 Commands:")
        print("   • Ask questions naturally (any language)")
        print("   • 'change policy' - Switch document")
        print("   • 'exit', 'quit', 'back' - Return to menu")
        print("="*70 + "\n")
        
        question_count = 0
        
        # Continuous Q&A loop
        while True:
            question = input("❓ Question: ").strip()
            
            if not question:
                continue
            
            # Exit commands
            if question.lower() in ['exit', 'quit', 'back', 'menu', 'bye']:
                print(f"\n✅ Asked {question_count} questions. Returning to menu...\n")
                break
            
            # Handle casual greetings
            if self._handle_casual_input(question):
                continue
            
            # Handle policy switching
            if question.lower() in ['change policy', 'switch policy', 'select policy', 
                                   'another policy', 'select another policy']:
                target_doc = self._switch_policy_in_session()
                continue
            
            question_count += 1
            
            # Process question
            print("🔍 Searching...")
            
            try:
                # Search based on target
                if target_doc == "ALL":
                    results = self._search_all_documents(question)
                else:
                    doc_data = self.documents[target_doc]
                    results = doc_data['search_engine'].search_text(question, top_k=3)
                    results = [(f"{target_doc} → {section}", snippet, score) 
                              for section, snippet, score in results]
                
                if not results:
                    print("❌ No relevant information found. Try different keywords.\n")
                    continue
                
                # Build context
                context_parts = []
                references = []
                max_context = self.config.MAX_CONTEXT_SIZE
                current_size = 0
                
                for section_title, snippet, _ in results:
                    if current_size + len(snippet) > max_context:
                        break
                    context_parts.append(f"[{section_title}]\n{snippet}")
                    references.append(section_title)
                    current_size += len(snippet)
                
                context = "\n\n".join(context_parts)
                
                # Get answer
                print("💬 Getting answer...")
                answer = self._get_answer(question, context)
                
                # Display using display manager
                self.display.display_information(answer, references)
                
            except Exception as e:
                print(f"❌ Error: {e}\n")
                continue
    
    def _select_question_target(self) -> str:
        """Select which document(s) to query"""
        if len(self.documents) == 1:
            return self.active_document
        
        print("\n📄 Which policy document to query?")
        doc_list = list(self.documents.keys())
        
        for i, doc_name in enumerate(doc_list, 1):
            marker = "✅" if doc_name == self.active_document else "  "
            print(f"{marker} {i}. {doc_name}")
        
        print(f"  {len(doc_list) + 1}. All documents (search across all)")
        
        choice = input("\nSelect (Enter for active document): ").strip()
        
        if not choice:
            return self.active_document
        
        try:
            idx = int(choice) - 1
            if idx == len(doc_list):
                return "ALL"
            elif 0 <= idx < len(doc_list):
                return doc_list[idx]
        except:
            pass
        
        return self.active_document
    
    def _switch_policy_in_session(self) -> str:
        """Switch policy during Q&A session"""
        if len(self.documents) <= 1:
            print("\n⚠️  Only one document loaded.\n")
            return self.active_document
        
        doc_list = list(self.documents.keys())
        print("\n📄 Switch to:")
        for i, doc_name in enumerate(doc_list, 1):
            marker = "✅" if doc_name == self.active_document else "  "
            print(f"{marker} {i}. {doc_name}")
        
        print(f"  {len(doc_list) + 1}. All documents")
        
        choice = input("\nSelect: ").strip()
        
        try:
            idx = int(choice) - 1
            if idx == len(doc_list):
                print("\n✅ Switched to: All documents\n")
                return "ALL"
            elif 0 <= idx < len(doc_list):
                new_doc = doc_list[idx]
                self.active_document = new_doc
                print(f"\n✅ Switched to: {new_doc}\n")
                return new_doc
        except:
            print("❌ Invalid choice!\n")
        
        return self.active_document
    
    def _handle_casual_input(self, text: str) -> bool:
        """Handle casual greetings - returns True if handled"""
        text_lower = text.lower().strip()
        
        if text_lower in self.casual_greetings:
            print(f"\n{self.casual_greetings[text_lower]}\n")
            return True
        
        return False
    
    def _search_all_documents(self, query: str):
        """Search across all loaded documents"""
        all_results = []
        
        for doc_name, doc_data in self.documents.items():
            results = doc_data['search_engine'].search_text(query, top_k=2)
            for section, snippet, score in results:
                all_results.append((f"{doc_name} → {section}", snippet, score))
        
        all_results.sort(key=lambda x: x[2], reverse=True)
        return all_results[:5]
    
    def _get_answer(self, question: str, context: str) -> str:
        """Get answer from Groq AI with casual tone"""
        system_prompt = """
You are a friendly policy expert who loves helping people understand their policies.
You explain things in a casual, conversational way - like talking to a knowledgeable friend.

Your style:
- Warm and approachable
- Clear explanations without jargon
- Natural conversation flow
- Show empathy and understanding
- Reference policy sections naturally
- Keep it concise but thorough (3-5 sentences max)
"""
        
        user_prompt = f"""
Here's what I found in the policy document:

{context}

User asked: {question}

Now explain this to them in a friendly, casual way. Talk like you're chatting with a friend 
who wants to understand their policy better. Be helpful and conversational!
"""
        
        return self.groq_api.chat(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            user_query=question
        )
    
    def list_sections(self):
        """List all sections of active document"""
        doc_data = self.get_active_doc_data()
        if not doc_data:
            print("❌ No active document!\n")
            return
        
        print(f"\n📚 Sections in: {self.active_document}")
        self.display.display_sections(doc_data['sections'])
    
    def remove_document(self):
        """Remove a loaded document"""
        if not self.documents:
            print("\n❌ No documents to remove!\n")
            return
        
        print("\n" + "="*70)
        print("🗑️  Remove Document:")
        print("="*70)
        
        doc_list = list(self.documents.keys())
        for i, doc_name in enumerate(doc_list, 1):
            marker = "✅" if doc_name == self.active_document else "  "
            print(f"{marker} {i}. {doc_name}")
        
        choice = input("\nWhich document to remove? (number): ").strip()
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(doc_list):
                doc_to_remove = doc_list[idx]
                del self.documents[doc_to_remove]
                print(f"\n✅ Removed: {doc_to_remove}")
                
                # Update active document
                if doc_to_remove == self.active_document:
                    if self.documents:
                        self.active_document = list(self.documents.keys())[0]
                        print(f"📌 New active document: {self.active_document}")
                    else:
                        self.active_document = None
                        print("📭 No documents loaded now")
                print()
            else:
                print("❌ Invalid number!")
        except:
            print("❌ Invalid input!")
    
    def run(self):
        """Main application loop"""
        print("\n" + "="*70)
        print("🚀 PolicyQA - Smart Policy Assistant")
        print("="*70)
        print("💡 Chat naturally! Ask anything about your policies")
        print("💡 Multi-language support: English, Hindi, Hinglish")
        print("💡 Continuous Q&A mode - Ask unlimited questions!")
        print("="*70 + "\n")
        
        # Auto-load files if exist
        auto_files = ["policy.pdf", "demo_policy.txt", "policy.txt"]
        for filename in auto_files:
            if os.path.exists(filename):
                print(f"📁 Auto-loading: {filename}")
                self.load_document(filename)
        
        # Main menu loop
        while True:
            self.display.display_menu_multi()
            choice = input("Option: ").strip()
            
            if choice == '1':
                path = input("File path: ").strip()
                self.load_document(path)
            
            elif choice == '2':
                self.list_loaded_documents()
            
            elif choice == '3':
                self.select_document()
            
            elif choice == '4':
                self.search_terms()
            
            elif choice == '5':
                self.classify_coverage()
            
            elif choice == '6':
                self.summarize_sections()
            
            elif choice == '7':
                # Main Q&A feature with document selection
                self.ask_question()
            
            elif choice == '8':
                self.list_sections()
            
            elif choice == '9':
                self.remove_document()
            
            elif choice in ['10', 'exit', 'quit', 'bye']:
                print("\n👋 Thank you for using PolicyQA! Goodbye! 🙂\n")
                break
            
            else:
                print("❌ Invalid option! Choose 1-10\n")


if __name__ == "__main__":
    app = PolicyQA()
    app.run()
