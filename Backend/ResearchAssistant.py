import requests
import json
import time
from datetime import datetime
import os
import subprocess
import sys
import tempfile
from typing import List, Dict, Optional
import concurrent.futures
import threading
import wikipedia
from bs4 import BeautifulSoup
import feedparser

class StreamlinedResearchAssistant:
    def __init__(self):
        self.search_engines = {
            'wikipedia': self.wikipedia_search,
            'arxiv': self.arxiv_search,
            'news': self.news_search,
            'web': self.web_search
        }
        self.last_results = []  # Store results temporarily for source display
        
    def web_search(self, query: str, num_results: int = 3) -> List[Dict]:
        """Search web using multiple fallback methods"""
        # Try ddgs (new package name)
        try:
            from ddgs import DDGS
            results = []
            
            with DDGS() as ddgs:
                search_results = list(ddgs.text(query, max_results=num_results))
                
                for result in search_results:
                    results.append({
                        'title': result.get('title', ''),
                        'url': result.get('href', ''),
                        'snippet': result.get('body', ''),
                        'source': 'web'
                    })
            return results
        except ImportError:
            # Try old package name as fallback
            try:
                from duckduckgo_search import DDGS
                results = []
                
                with DDGS() as ddgs:
                    search_results = list(ddgs.text(query, max_results=num_results))
                    
                    for result in search_results:
                        results.append({
                            'title': result.get('title', ''),
                            'url': result.get('href', ''),
                            'snippet': result.get('body', ''),
                            'source': 'web'
                        })
                return results
            except ImportError:
                return []
        except Exception as e:
            return []
    
    def wikipedia_search(self, query: str, num_results: int = 2) -> List[Dict]:
        """Search Wikipedia for reliable information"""
        try:
            search_results = wikipedia.search(query, results=num_results)
            results = []
            
            for title in search_results:
                try:
                    page = wikipedia.page(title)
                    results.append({
                        'title': page.title,
                        'url': page.url,
                        'snippet': page.summary[:500],
                        'source': 'wikipedia'
                    })
                except wikipedia.exceptions.DisambiguationError as e:
                    try:
                        page = wikipedia.page(e.options[0])
                        results.append({
                            'title': page.title,
                            'url': page.url,
                            'snippet': page.summary[:500],
                            'source': 'wikipedia'
                        })
                    except:
                        continue
                except:
                    continue
            
            return results
        except Exception as e:
            return []
    
    def arxiv_search(self, query: str, num_results: int = 2) -> List[Dict]:
        """Search arXiv for academic papers - Updated to fix deprecation warning"""
        try:
            import arxiv
            
            # Use the new Client interface
            client = arxiv.Client()
            search = arxiv.Search(
                query=query,
                max_results=num_results,
                sort_by=arxiv.SortCriterion.Relevance
            )
            
            results = []
            for paper in client.results(search):
                results.append({
                    'title': paper.title,
                    'url': paper.entry_id,
                    'snippet': paper.summary[:500],
                    'authors': [author.name for author in paper.authors],
                    'source': 'arxiv',
                    'published': paper.published.strftime('%Y-%m-%d')
                })
            
            return results
        except ImportError:
            print("Note: Install arxiv library for academic paper search")
            return []
        except Exception as e:
            return []
    
    def news_search(self, query: str, num_results: int = 2) -> List[Dict]:
        """Search for recent news articles using RSS feeds"""
        rss_feeds = [
            'https://feeds.bbci.co.uk/news/rss.xml',
            'https://rss.cnn.com/rss/edition.rss',
            'https://feeds.reuters.com/reuters/topNews',
            'https://feeds.feedburner.com/TechCrunch'
        ]
        
        results = []
        for feed_url in rss_feeds:
            try:
                feed = feedparser.parse(feed_url)
                for entry in feed.entries[:num_results]:
                    if query.lower() in entry.title.lower() or query.lower() in entry.get('summary', '').lower():
                        results.append({
                            'title': entry.title,
                            'url': entry.link,
                            'snippet': entry.get('summary', entry.get('description', ''))[:500],
                            'source': 'news',
                            'published': entry.get('published', 'N/A')
                        })
            except Exception as e:
                continue
        
        return results[:num_results]
    
    def research_topic(self, query: str) -> str:
        """Research topic and return comprehensive summary"""
        print(f"🔍 Researching: {query}")
        print("⏳ Please wait while I gather information...")
        
        all_results = []
        
        # Use threading for concurrent searches (silent)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = {}
            
            for source_name, search_func in self.search_engines.items():
                future = executor.submit(search_func, query)
                futures[future] = source_name
            
            for future in concurrent.futures.as_completed(futures):
                source = futures[future]
                try:
                    results = future.result()
                    for result in results:
                        result['search_source'] = source
                    all_results.extend(results)
                except Exception as e:
                    pass  # Silent error handling
        
        # Store results for potential source display
        self.last_results = all_results
        
        # Generate comprehensive summary
        summary = self.create_comprehensive_summary(all_results, query)
        
        print("✅ Research completed!")
        return summary
    
    def create_comprehensive_summary(self, results: List[Dict], query: str) -> str:
        """Create a comprehensive summary"""
        if not results:
            return f"Research Summary for: {query}\n\nNo information found on this topic."
        
        summary_parts = []
        summary_parts.append(f"RESEARCH SUMMARY: {query.upper()}")
        summary_parts.append("=" * 60)
        summary_parts.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d at %H:%M:%S')}")
        summary_parts.append(f"Total sources analyzed: {len(results)}")
        summary_parts.append("=" * 60)
        
        # Combine all content for analysis
        all_content = []
        for result in results:
            if result.get('snippet'):
                all_content.append(result['snippet'])
        
        if not all_content:
            summary_parts.append("\nNo detailed information available.")
            return "\n".join(summary_parts)
        
        # Create sections based on content analysis
        summary_parts.append("\n📋 OVERVIEW")
        summary_parts.append("-" * 20)
        
        # Get the most comprehensive snippet for overview
        longest_snippet = max(all_content, key=len) if all_content else ""
        overview = self.extract_key_sentences(longest_snippet, 3)
        summary_parts.append(overview)
        
        # Key insights from all sources
        summary_parts.append("\n🔍 KEY INSIGHTS")
        summary_parts.append("-" * 20)
        
        insights = self.extract_key_insights(all_content)
        for insight in insights:
            summary_parts.append(f"• {insight}")
        
        # Important facts
        summary_parts.append("\n📊 IMPORTANT FACTS")
        summary_parts.append("-" * 20)
        
        facts = self.extract_important_facts(all_content)
        for fact in facts:
            summary_parts.append(f"• {fact}")
        
        # Recent developments (if any news sources)
        news_content = [r['snippet'] for r in results if r.get('search_source') == 'news']
        if news_content:
            summary_parts.append("\n📰 RECENT DEVELOPMENTS")
            summary_parts.append("-" * 20)
            
            for news in news_content[:3]:  # Limit to 3 news items
                key_info = self.extract_key_sentences(news, 2)
                if key_info:
                    summary_parts.append(f"• {key_info}")
        
        # Academic perspective (if any academic sources)
        academic_content = [r['snippet'] for r in results if r.get('search_source') == 'arxiv']
        if academic_content:
            summary_parts.append("\n🎓 ACADEMIC PERSPECTIVE")
            summary_parts.append("-" * 20)
            
            for academic in academic_content[:3]:  # Limit to 3 academic items
                key_info = self.extract_key_sentences(academic, 2)
                if key_info:
                    summary_parts.append(f"• {key_info}")
        
        # Conclusion
        summary_parts.append("\n💡 CONCLUSION")
        summary_parts.append("-" * 20)
        conclusion = self.generate_conclusion(all_content, query)
        summary_parts.append(conclusion)
        
        # Source count summary
        source_counts = {}
        for result in results:
            source = result.get('search_source', 'unknown')
            source_counts[source] = source_counts.get(source, 0) + 1
        
        summary_parts.append(f"\n📈 SOURCE BREAKDOWN")
        summary_parts.append("-" * 20)
        for source, count in source_counts.items():
            summary_parts.append(f"• {source.title()}: {count} sources")
        
        summary_parts.append("\n" + "=" * 60)
        summary_parts.append("Research completed successfully!")
        summary_parts.append("=" * 60)
        
        return "\n".join(summary_parts)
    
    def extract_key_sentences(self, text: str, num_sentences: int = 2) -> str:
        """Extract key sentences from text"""
        if not text:
            return ""
            
        sentences = text.split('. ')
        if len(sentences) <= num_sentences:
            return text
        
        # Simple heuristic: prefer longer sentences and those with important keywords
        important_keywords = ['important', 'significant', 'major', 'key', 'primary', 'main', 'crucial', 'essential']
        
        scored_sentences = []
        for sentence in sentences:
            if len(sentence.strip()) < 10:  # Skip very short sentences
                continue
                
            score = len(sentence)  # Longer sentences often contain more info
            for keyword in important_keywords:
                if keyword in sentence.lower():
                    score += 50
            scored_sentences.append((score, sentence))
        
        if not scored_sentences:
            return text
        
        # Sort by score and take top sentences
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        selected = [s[1] for s in scored_sentences[:num_sentences]]
        
        return '. '.join(selected) + '.'
    
    def extract_key_insights(self, all_content: List[str]) -> List[str]:
        """Extract key insights from all content"""
        insights = []
        
        # Combine all text
        combined_text = ' '.join(all_content)
        
        # Look for definition patterns
        definition_patterns = [
            " is ", " are ", " refers to ", " means ", " defined as ", " involves "
        ]
        
        sentences = combined_text.split('. ')
        for sentence in sentences:
            for pattern in definition_patterns:
                if pattern in sentence.lower() and len(sentence) > 30:
                    insights.append(sentence.strip())
                    break
        
        # Remove duplicates and limit
        unique_insights = []
        seen = set()
        for insight in insights:
            if len(insight) > 20 and insight not in seen:
                unique_insights.append(insight)
                seen.add(insight)
        
        return unique_insights[:5]  # Limit to top 5 insights
    
    def extract_important_facts(self, all_content: List[str]) -> List[str]:
        """Extract important facts from content"""
        facts = []
        
        # Look for numerical facts, dates, and specific information
        import re
        
        combined_text = ' '.join(all_content)
        sentences = combined_text.split('. ')
        
        for sentence in sentences:
            # Look for sentences with numbers, dates, or specific measurements
            if re.search(r'\d+', sentence) and len(sentence) > 30:
                facts.append(sentence.strip())
            # Look for sentences with superlatives
            elif any(word in sentence.lower() for word in ['first', 'largest', 'most', 'best', 'highest', 'lowest', 'breakthrough', 'innovation']):
                facts.append(sentence.strip())
        
        # Remove duplicates and limit
        unique_facts = []
        seen = set()
        for fact in facts:
            if len(fact) > 20 and fact not in seen:
                unique_facts.append(fact)
                seen.add(fact)
        
        return unique_facts[:7]  # Limit to top 7 facts
    
    def generate_conclusion(self, all_content: List[str], query: str) -> str:
        """Generate a conclusion based on all content"""
        if not all_content:
            return f"Limited information available about {query}."
        
        # Simple conclusion based on content length and variety
        total_words = sum(len(content.split()) for content in all_content)
        
        if total_words > 500:
            return f"{query} is a well-documented topic with extensive information available across multiple sources. The research shows various perspectives and comprehensive coverage of the subject matter, indicating its significance and ongoing relevance in the field."
        elif total_words > 200:
            return f"{query} has moderate coverage in available sources, providing a good overview of the topic with key insights and important details. Further research may be beneficial for more specialized aspects."
        else:
            return f"{query} has limited coverage in current sources, but the available information provides basic insights into the topic. Consider exploring more specialized databases or sources for comprehensive understanding."
    
    def show_sources(self) -> str:
        """Show source references for the last research"""
        if not self.last_results:
            return "No recent research results to show sources for."
        
        sources_text = []
        sources_text.append("SOURCE REFERENCES")
        sources_text.append("=" * 40)
        sources_text.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d at %H:%M:%S')}")
        sources_text.append(f"Total sources: {len(self.last_results)}")
        sources_text.append("=" * 40)
        
        # Group by source type
        source_groups = {}
        for result in self.last_results:
            source_type = result.get('search_source', 'unknown')
            if source_type not in source_groups:
                source_groups[source_type] = []
            source_groups[source_type].append(result)
        
        for source_type, sources in source_groups.items():
            sources_text.append(f"\n📚 {source_type.upper()} SOURCES:")
            sources_text.append("-" * 30)
            
            for i, source in enumerate(sources, 1):
                sources_text.append(f"{i}. {source.get('title', 'No Title')}")
                sources_text.append(f"   URL: {source.get('url', 'N/A')}")
                if source.get('authors'):
                    sources_text.append(f"   Authors: {', '.join(source['authors'])}")
                if source.get('published'):
                    sources_text.append(f"   Published: {source['published']}")
                sources_text.append("")
        
        return "\n".join(sources_text)
    
    def open_in_editor(self, content: str, filename: str = None) -> bool:
        """Open content in appropriate text editor with better Windows handling"""
        try:
            # Create temporary file
            if filename is None:
                filename = f"research_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            temp_file = os.path.join(tempfile.gettempdir(), filename)
            
            # Write content to temporary file
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # Open in appropriate text editor
            if sys.platform == "win32":
                # Use Popen with detached process to avoid blocking
                subprocess.Popen(["notepad", temp_file], 
                               creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-a", "TextEdit", temp_file])
            else:
                # Linux
                editors = ["gedit", "kate", "mousepad", "leafpad", "nano"]
                for editor in editors:
                    try:
                        subprocess.Popen([editor, temp_file])
                        break
                    except FileNotFoundError:
                        continue
                else:
                    subprocess.Popen(["xdg-open", temp_file])
            
            return True
        except Exception as e:
            print(f"❌ Error opening file: {e}")
            return False

def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    required_packages = [
        'wikipedia',
        'beautifulsoup4',
        'arxiv',
        'feedparser',
        'requests',
        'ddgs'  # Updated package name
    ]
    
    for package in required_packages:
        try:
            print(f"Installing {package}...")
            subprocess.run([sys.executable, "-m", "pip", "install", package], 
                         check=True, capture_output=True)
            print(f"✅ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}")
    
    print("📦 Package installation completed!")

def main():
    """Main function with improved input handling"""
    print("🚀 Streamlined Research Assistant")
    print("=" * 40)
    print("Available commands:")
    print("• Enter any topic to research")
    print("• Type 'sources' to see sources from last research")
    print("• Type 'install' to install required packages")
    print("• Type 'help' to see commands again")
    print("• Type 'quit' to exit")
    print("=" * 40)
    
    assistant = StreamlinedResearchAssistant()
    
    while True:
        try:
            # Simple input prompt with better formatting
            print()  # Add blank line for better readability
            query = input("🔍 Research topic (or command): ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            elif query.lower() == 'install':
                install_requirements()
                continue
            elif query.lower() == 'sources':
                if not assistant.last_results:
                    print("❌ No recent research results. Please research a topic first.")
                    continue
                print("📚 Opening sources in text editor...")
                sources_content = assistant.show_sources()
                assistant.open_in_editor(sources_content, "research_sources.txt")
                print("✅ Sources opened in text editor!")
                continue
            elif query.lower() == 'help':
                print("\nAvailable commands:")
                print("• Enter any topic to research")
                print("• Type 'sources' to see sources from last research")
                print("• Type 'install' to install required packages")
                print("• Type 'help' to see commands again")
                print("• Type 'quit' to exit")
                continue
            elif not query:
                print("❓ Please enter a topic to research or a command.")
                continue
            
            # Perform research
            summary = assistant.research_topic(query)
            
            # Open in text editor
            print("📝 Opening research summary in text editor...")
            if assistant.open_in_editor(summary):
                print("✅ Research summary opened in text editor!")
            else:
                print("❌ Failed to open in text editor. Here's the summary:")
                print(summary)
            
            # Ask for sources after research is complete
            print()  # Add blank line
            while True:
                try:
                    sources_choice = input("📚 Would you like to see sources? (y/n): ").lower().strip()
                    if sources_choice in ['y', 'yes', '1']:
                        print("📚 Opening sources in text editor...")
                        sources_content = assistant.show_sources()
                        assistant.open_in_editor(sources_content, "research_sources.txt")
                        print("✅ Sources opened in text editor!")
                        break
                    elif sources_choice in ['n', 'no', '0']:
                        break
                    else:
                        print("❓ Please enter 'y' for yes or 'n' for no.")
                except (EOFError, KeyboardInterrupt):
                    break
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except EOFError:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ An error occurred: {e}")
            print("Please try again.")

if __name__ == "__main__":
    main()