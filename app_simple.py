"""
University Chatbot with Ollama
High accuracy RAG system using local Ollama
"""

from flask import Flask, render_template, request, jsonify
import json
import numpy as np
from sentence_transformers import SentenceTransformer
import pickle
import os
import requests

app = Flask(__name__)

class UniversityChatbot:
    def __init__(self):
        print("=" * 60)
        print("INITIALIZING UNIVERSITY CHATBOT WITH OLLAMA")
        print("=" * 60)
        
        # Check Ollama
        self.check_ollama()
        
        # Initialize embedding model
        print("\n[1/3] Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✓ Embedding model loaded")
        
        # Storage
        self.documents = []
        self.embeddings = None
        self.metadata = []
        
        # Load or create embeddings
        print("\n[2/3] Loading knowledge base...")
        
        # Check if we need to reload data
        need_reload = False
        if os.path.exists('embeddings.pkl'):
            # Check if university_data.json is newer than cache
            cache_time = os.path.getmtime('embeddings.pkl')
            if os.path.exists('university_data.json'):
                data_time = os.path.getmtime('university_data.json')
                if data_time > cache_time:
                    print("⚠ university_data.json has been updated!")
                    need_reload = True
        else:
            need_reload = True
        
        if need_reload:
            print("Creating new embeddings...")
            self.load_data()
            self.save_embeddings()
        else:
            print("Loading cached embeddings...")
            self.load_embeddings()
        
        print(f"✓ Loaded {len(self.documents)} documents")
        
        print("\n[3/3] System ready!")
        print("=" * 60)
        print(f"✓ Ollama: {'Connected' if self.ollama_available else 'Not available'}")
        print(f"✓ Documents: {len(self.documents)}")
        print(f"✓ Model: llama2")
        print("=" * 60)
    
    def check_ollama(self):
        """Check if Ollama is running"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m['name'] for m in models]
                print(f"✓ Ollama is running")
                print(f"  Available models: {', '.join(model_names)}")
                
                if any('llama2' in m for m in model_names):
                    self.ollama_available = True
                    print("  ✓ llama2 model found")
                else:
                    print("  ⚠ llama2 not found. Run: ollama pull llama2")
                    self.ollama_available = False
            else:
                print("✗ Ollama not responding")
                self.ollama_available = False
        except:
            print("✗ Ollama not running. Please start Ollama first.")
            self.ollama_available = False
    
    def load_data(self):
        """Load data from all JSON files"""
        print("Loading training data...")
        
        # Separate storage for questions and full documents
        self.questions = []
        self.answers = []
        
        # Load university_data.json FIRST (most important!)
        try:
            with open('university_data.json', 'r', encoding='utf-8') as f:
                uni_data = json.load(f)
                
                # Process university info
                uni = uni_data.get('university', {})
                uni_name = uni.get('name', '')
                uni_website = uni.get('website', '')
                uni_text = f"University: {uni_name} ({uni.get('short_name')}). Location: {uni.get('location')}. Established: {uni.get('established')}. Website: {uni_website}."
                self.documents.append(uni_text)
                self.metadata.append({'source': 'university_data', 'type': 'university_info'})
                
                # Add specific questions for website
                website_text = f"The official website of {uni_name} is {uni_website}"
                self.questions.append("What is the website of AAU?")
                self.answers.append(website_text)
                self.questions.append("official website of AAU")
                self.answers.append(website_text)
                self.questions.append("AAU website")
                self.answers.append(website_text)
                self.questions.append("website url of AAU")
                self.answers.append(website_text)
                self.questions.append("AAU official website")
                self.answers.append(website_text)
                
                # Process colleges and faculty
                for college in uni_data.get('colleges', []):
                    college_name = college.get('name', '')
                    college_short = college.get('short_name', '')
                    
                    # College info
                    college_text = f"College: {college_name} ({college_short}). Location: {college.get('location')}. Established: {college.get('established')}. Description: {college.get('description')}"
                    self.documents.append(college_text)
                    self.metadata.append({'source': 'university_data', 'type': 'college_info', 'college': college_short})
                    
                    # Collect all faculty names for this college
                    faculty_names = []
                    
                    # Principal info
                    principal = college.get('current_principal', {})
                    if principal:
                        p_name = principal.get('name', '')
                        faculty_names.append(p_name)
                        p_contact = principal.get('contact', {})
                        p_text = f"{p_name} is {principal.get('designation', '')} of {college_name}. Contact: Email: {p_contact.get('email', '')}, Phone: {p_contact.get('phone_office', '')}, Mobile: {p_contact.get('mobile', '')}"
                        self.documents.append(p_text)
                        self.metadata.append({'source': 'university_data', 'type': 'faculty', 'name': p_name, 'college': college_short})
                        
                        # Add question variations
                        self.questions.append(f"Who is the principal of {college_short}?")
                        self.answers.append(p_text)
                        self.questions.append(f"{p_name} contact")
                        self.answers.append(p_text)
                        self.questions.append(f"{p_name} email")
                        self.answers.append(p_text)
                    
                    # Faculty members
                    for faculty in college.get('faculty', {}).get('members', []):
                        f_name = faculty.get('name', '')
                        faculty_names.append(f_name)
                        f_name = faculty.get('name', '')
                        f_contact = faculty.get('contact', {})
                        f_roles = ', '.join(faculty.get('additional_roles', []))
                        f_text = f"{f_name} is {faculty.get('designation', '')}, {faculty.get('department', '')}, {college_name}. Additional roles: {f_roles}. Contact: Email: {f_contact.get('email', '')}"
                        if f_contact.get('phone_office'):
                            f_text += f", Phone: {f_contact.get('phone_office')}"
                        if f_contact.get('mobile'):
                            f_text += f", Mobile: {f_contact.get('mobile')}"
                        
                        self.documents.append(f_text)
                        self.metadata.append({'source': 'university_data', 'type': 'faculty', 'name': f_name, 'college': college_short})
                        
                        # Add question variations for EVERY faculty member
                        self.questions.append(f"Who is {f_name}?")
                        self.answers.append(f_text)
                        self.questions.append(f"{f_name} contact")
                        self.answers.append(f_text)
                        self.questions.append(f"{f_name} email")
                        self.answers.append(f_text)
                        self.questions.append(f"{f_name} phone")
                        self.answers.append(f_text)
                        
                        # Add role-based questions
                        if f_roles:
                            for role in faculty.get('additional_roles', []):
                                self.questions.append(f"Who is the {role} of {college_short}?")
                                self.answers.append(f_text)
                    
                    # Create faculty name list for this college
                    if faculty_names:
                        faculty_list_text = f"Faculty members of {college_name} ({college_short}): {', '.join(faculty_names)}"
                        self.documents.append(faculty_list_text)
                        self.metadata.append({'source': 'university_data', 'type': 'faculty_list', 'college': college_short})
                        
                        # Add question variations for faculty name lists
                        self.questions.append(f"list of all faculty name only of {college_short}")
                        self.answers.append(faculty_list_text)
                        self.questions.append(f"all faculty names of {college_short}")
                        self.answers.append(faculty_list_text)
                        self.questions.append(f"faculty name of {college_short}")
                        self.answers.append(faculty_list_text)
                        self.questions.append(f"faculty members of {college_short}")
                        self.answers.append(faculty_list_text)
                        self.questions.append(f"who are the faculty of {college_short}")
                        self.answers.append(faculty_list_text)
                        self.questions.append(f"{college_short} faculty list")
                        self.answers.append(faculty_list_text)
                        self.questions.append(f"all faculty of {college_short}")
                        self.answers.append(faculty_list_text)
                
                # Process research stations
                research_stations = uni_data.get('research_stations', [])
                if research_stations:
                    # Create a comprehensive list
                    station_names = [rs.get('name', '') for rs in research_stations]
                    station_list_text = "Research stations of Anand Agricultural University: " + "; ".join(station_names)
                    self.documents.append(station_list_text)
                    self.metadata.append({'source': 'university_data', 'type': 'research_stations_list'})
                    
                    # Add question variations for the list
                    self.questions.append("What are all the research stations of AAU?")
                    self.answers.append(station_list_text)
                    self.questions.append("List all research stations")
                    self.answers.append(station_list_text)
                    self.questions.append("Research stations of AAU")
                    self.answers.append(station_list_text)
                    self.questions.append("All research stations")
                    self.answers.append(station_list_text)
                    
                    # Process each research station individually
                    for station in research_stations:
                        s_name = station.get('name', '')
                        s_location = station.get('location', '')
                        s_text = f"Research Station: {s_name}. Location: {s_location}"
                        
                        self.documents.append(s_text)
                        self.metadata.append({'source': 'university_data', 'type': 'research_station', 'name': s_name})
                        
                        # Add question variations
                        self.questions.append(f"Where is {s_name}?")
                        self.answers.append(s_text)
                        self.questions.append(f"Tell me about {s_name}")
                        self.answers.append(s_text)
                    
                    print(f"Loaded {len(research_stations)} research stations")
                
                # Process KVKs (Krishi Vigyan Kendras)
                kvks = uni_data.get('kvks', [])
                if kvks:
                    # Create a comprehensive list
                    kvk_names = [kvk.get('name', '') for kvk in kvks]
                    kvk_list_text = "Krishi Vigyan Kendras (KVKs) of Anand Agricultural University: " + "; ".join(kvk_names)
                    self.documents.append(kvk_list_text)
                    self.metadata.append({'source': 'university_data', 'type': 'kvks_list'})
                    
                    # Add question variations for the list
                    self.questions.append("What are all the KVKs of AAU?")
                    self.answers.append(kvk_list_text)
                    self.questions.append("List all KVKs")
                    self.answers.append(kvk_list_text)
                    self.questions.append("KVKs of AAU")
                    self.answers.append(kvk_list_text)
                    self.questions.append("All KVKs")
                    self.answers.append(kvk_list_text)
                    self.questions.append("Krishi Vigyan Kendra list")
                    self.answers.append(kvk_list_text)
                    self.questions.append("list of all KVK of AAU")
                    self.answers.append(kvk_list_text)
                    
                    # Process each KVK individually
                    for kvk in kvks:
                        k_name = kvk.get('name', '')
                        k_location = kvk.get('location', '')
                        k_host = kvk.get('host', '')
                        k_text = f"KVK: {k_name}. Location: {k_location}. Host: {k_host}"
                        
                        self.documents.append(k_text)
                        self.metadata.append({'source': 'university_data', 'type': 'kvk', 'name': k_name})
                        
                        # Add question variations
                        self.questions.append(f"Where is {k_name}?")
                        self.answers.append(k_text)
                        self.questions.append(f"Tell me about {k_name}")
                        self.answers.append(k_text)
                        self.questions.append(f"{k_name} location")
                        self.answers.append(k_text)
                    
                    print(f"Loaded {len(kvks)} KVKs")
                
            print(f"Loaded university_data.json with faculty contacts, research stations, and KVKs")
        except Exception as e:
            print(f"Error loading university_data.json: {e}")
        
        # Load JSONL file - Extract better questions
        try:
            with open('train_data.jsonl', 'r', encoding='utf-8') as f:
                for line in f:
                    data = json.loads(line)
                    messages = data['messages']
                    for i in range(len(messages) - 1):
                        if messages[i]['role'] == 'user' and messages[i+1]['role'] == 'assistant':
                            original_q = messages[i]['content']
                            answer = messages[i+1]['content']
                            
                            # Clean question - remove "Summarize this webpage:"
                            question = original_q.replace("Summarize this webpage:", "").strip()
                            question = original_q.replace("Summarize this webpage", "").strip()
                            
                            # If question is just a title, make it better
                            if "|" in question:
                                # Extract main topic
                                topic = question.split("|")[0].strip()
                                question = f"Tell me about {topic}"
                            
                            # Store for embedding
                            self.questions.append(question)
                            self.answers.append(answer)
                            
                            # Also store answer content for better matching
                            # Extract key phrases from answer
                            if "Vice Chancellor" in answer:
                                self.questions.append("Who is the Vice Chancellor?")
                                self.answers.append(answer)
                            if "Director of Extension Education" in answer:
                                self.questions.append("Who is the Director of Extension Education?")
                                self.answers.append(answer)
                            if "Dr. Y. R. Ghodasara" in answer:
                                self.questions.append("Who is Dr. Y. R. Ghodasara?")
                                self.answers.append(answer)
                            
                            # Store full Q&A
                            combined_text = f"Question: {question}\nAnswer: {answer}"
                            self.documents.append(combined_text)
                            self.metadata.append({
                                'source': 'train_data',
                                'type': 'qa_pair',
                                'question': question,
                                'answer': answer
                            })
            print(f"Loaded {len(self.questions)} Q&A pairs (with variations)")
        except Exception as e:
            print(f"Error loading train_data.jsonl: {e}")
        
        # Load JSON file
        try:
            with open('AAU_All_Scraped_Data.json', 'r', encoding='utf-8') as f:
                scraped_data = json.load(f)
                for item in scraped_data:
                    title = item.get('title', '')
                    content = item.get('content', '')
                    
                    # Store title for better matching
                    self.questions.append(title)
                    self.answers.append(content)
                    
                    doc_text = f"Title: {title}\nContent: {content}"
                    self.documents.append(doc_text)
                    self.metadata.append({
                        'source': 'web_scrape',
                        'type': item.get('type', 'webpage'),
                        'title': title,
                        'url': item.get('url', ''),
                        'content': content
                    })
            print(f"Loaded {len(scraped_data)} web documents")
        except Exception as e:
            print(f"Error loading AAU_All_Scraped_Data.json: {e}")
        
        # Generate embeddings on QUESTIONS only (much better matching!)
        print("Generating embeddings on questions for better accuracy...")
        self.embeddings = self.embedding_model.encode(self.questions, show_progress_bar=True)
        print(f"Created embeddings for {len(self.documents)} documents")
    
    def save_embeddings(self):
        """Save embeddings to disk"""
        print("Saving embeddings...")
        with open('embeddings.pkl', 'wb') as f:
            pickle.dump({
                'documents': self.documents,
                'embeddings': self.embeddings,
                'metadata': self.metadata,
                'questions': self.questions,
                'answers': self.answers
            }, f)
        print("Embeddings saved!")
    
    def load_embeddings(self):
        """Load embeddings from disk"""
        with open('embeddings.pkl', 'rb') as f:
            data = pickle.load(f)
            self.documents = data['documents']
            self.embeddings = data['embeddings']
            self.metadata = data['metadata']
            self.questions = data.get('questions', [])
            self.answers = data.get('answers', [])
        print(f"Loaded {len(self.documents)} documents from cache")
    

    
    def retrieve_context(self, query, top_k=5):
        """Retrieve relevant documents using cosine similarity"""
        # Generate query embedding
        query_embedding = self.embedding_model.encode(query)
        
        # Calculate cosine similarity
        similarities = np.dot(self.embeddings, query_embedding) / (
            np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(query_embedding)
        )
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        # Return results
        results = {
            'documents': [[self.documents[i] for i in top_indices]],
            'metadatas': [[self.metadata[i] for i in top_indices]],
            'distances': [[1 - similarities[i] for i in top_indices]]
        }
        
        return results
    
    def extract_specific_answer(self, content, query):
        """Extract specific answer from content based on query"""
        query_lower = query.lower()
        
        # Check if asking for faculty list/names only
        if ("faculty" in query_lower or "member" in query_lower) and ("list" in query_lower or "name" in query_lower or "all" in query_lower):
            # If content starts with "Faculty members of", return it directly
            if content.startswith("Faculty members of"):
                return content
        
        # Check what user is asking for
        if "vice chancellor" in query_lower:
            # Look for Vice Chancellor name
            if "Dr. K. B. Kathiria" in content:
                return "Dr. K. B. Kathiria is the Vice Chancellor of Anand Agricultural University, Anand."
        
        if "dr. y.r.ghodasara" in query_lower or "dr. y. r. ghodasara" in query_lower or "ghodasara" in query_lower:
            # Look for his role
            if "Dean" in content and "Agricultural Information Technology" in content:
                return "Dr. Y. R. Ghodasara is the Dean of College of Agricultural Information Technology, A.A.U., Anand."
            if "Librarian" in content:
                return "Dr. Y. R. Ghodasara is the Librarian (I/c) at Dr. M. D. Patel Regional e-Library, A.A.U., Anand."
        
        if "director of extension" in query_lower or "dr. j. k. patel" in query_lower:
            if "Dr. J. K. Patel" in content:
                return "Dr. J. K. Patel is the Director of Extension Education at Anand Agricultural University, Anand. Contact: Mobile 09998009962, Phone +91-2692-262316, Email: dee@aau.in"
        
        # Try to find the person mentioned in query
        import re
        dr_match = re.search(r'Dr\.?\s+([A-Z]\.\s*[A-Z]\.\s*[A-Za-z]+|[A-Z][a-z]+\s+[A-Z]\.\s*[A-Za-z]+)', query, re.IGNORECASE)
        if dr_match:
            name = dr_match.group(0)
            # Search for this name in content
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if name in line:
                    # Get this line and next 2 lines
                    context_lines = lines[i:min(i+3, len(lines))]
                    return ' '.join(context_lines).strip()[:300]
        
        return None
    
    def generate_with_ollama(self, context, question):
        """Generate answer using Ollama"""
        try:
            prompt = f"""You are answering questions about Anand Agricultural University. 
Extract the specific answer to the question from the information provided. 
Be direct and concise - give ONLY the answer, not explanations.
IMPORTANT: If the information contains URLs, emails, phone numbers, or contact details, include them in your answer.

Information:
{context}

Question: {question}

Direct Answer (1-2 sentences, include URLs/contact details if present):"""
            
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "llama2",
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 80,
                        "top_p": 0.9
                    }
                },
                timeout=30
            )
            
            if response.status_code == 200:
                answer = response.json()['response'].strip()
                # Clean up answer
                answer = answer.replace('\n\n', ' ').replace('\n', ' ')
                # Remove common prefixes
                answer = answer.replace("Based on the information provided, ", "")
                answer = answer.replace("According to the information, ", "")
                return answer
        except Exception as e:
            print(f"Ollama error: {e}")
        
        return None
    
    def clean_answer(self, answer):
        """Clean and extract relevant answer"""
        # Remove navigation/menu text
        bad_phrases = [
            "Home Education Programme",
            "Search this site",
            "SCREEN READER ACCESS",
            "Contact Us",
            "Copyright ©",
            "All Rights Reserved",
            "Notifications Academic Council",
            "Board of Management"
        ]
        
        for phrase in bad_phrases:
            if phrase in answer:
                # Try to extract content before navigation
                parts = answer.split(phrase)
                if parts[0].strip():
                    answer = parts[0].strip()
                    break
        
        # Extract meaningful content
        lines = answer.split('\n')
        good_lines = []
        
        for line in lines:
            line = line.strip()
            # Skip navigation/menu lines
            if len(line) < 10:
                continue
            if line.count('|') > 2:  # Menu separator
                continue
            if "Search" in line and len(line) < 30:
                continue
            if line.isupper() and len(line) < 50:  # Headers
                continue
            
            good_lines.append(line)
        
        if good_lines:
            answer = ' '.join(good_lines[:5])  # First 5 meaningful lines
        
        # Clean whitespace
        answer = ' '.join(answer.split())
        
        return answer
    
    def generate_answer(self, query):
        """Generate answer with maximum accuracy"""
        # Encode query
        query_embedding = self.embedding_model.encode(query)
        
        # Calculate similarities
        similarities = np.dot(self.embeddings, query_embedding) / (
            np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(query_embedding)
        )
        
        # Get top 5 matches
        top_5_indices = np.argsort(similarities)[-5:][::-1]
        top_5_scores = similarities[top_5_indices]
        
        best_idx = top_5_indices[0]
        best_score = top_5_scores[0]
        confidence = best_score * 100
        
        # Get metadata
        best_meta = self.metadata[best_idx] if best_idx < len(self.metadata) else {}
        
        # Get raw answer
        if best_idx < len(self.answers):
            raw_answer = self.answers[best_idx]
        else:
            return {
                'answer': "I couldn't find a relevant answer. Please try rephrasing your question.",
                'confidence': 0,
                'sources': []
            }
        
        # Try to extract specific answer first
        specific_answer = self.extract_specific_answer(raw_answer, query)
        
        if specific_answer:
            answer = specific_answer
        
        # STRATEGY 1: Very high confidence (>80%) - Use Ollama for extraction
        elif best_score > 0.8 and self.ollama_available:
            context = self.clean_answer(raw_answer)[:800]
            answer = self.generate_with_ollama(context, query)
            
            if not answer or len(answer) < 20:
                answer = self.clean_answer(raw_answer)[:400]
        
        # STRATEGY 2: High confidence (60-80%) - Use Ollama
        elif best_score > 0.6 and self.ollama_available:
            context = self.clean_answer(raw_answer)[:600]
            answer = self.generate_with_ollama(context, query)
            
            if not answer or len(answer) < 20:
                answer = self.clean_answer(raw_answer)[:400]
        
        # STRATEGY 3: Medium confidence (40-60%) - Use Ollama with multiple sources
        elif best_score > 0.4 and self.ollama_available:
            # Combine top 3 cleaned answers
            context_parts = []
            for idx in top_5_indices[:3]:
                if idx < len(self.answers):
                    cleaned = self.clean_answer(self.answers[idx])
                    if len(cleaned) > 50:
                        context_parts.append(cleaned[:300])
            
            context = "\n\n".join(context_parts)
            answer = self.generate_with_ollama(context, query)
            
            if not answer or len(answer) < 20:
                answer = self.clean_answer(raw_answer)[:400]
        
        # STRATEGY 4: Low confidence - Direct cleaned answer
        else:
            answer = self.clean_answer(raw_answer)
            if len(answer) > 400:
                answer = answer[:400] + "..."
        
        # Final cleanup
        answer = answer.strip()
        
        # If answer is too short or looks like navigation
        if len(answer) < 30 or "Home Education" in answer:
            answer = "I found some information but it may not be complete. Please try asking more specifically."
        
        # Limit length
        if len(answer) > 600:
            sentences = answer[:600].split('.')
            if len(sentences) > 1:
                answer = '.'.join(sentences[:-1]) + '.'
            else:
                answer = answer[:600] + "..."
        
        # Extract sources
        sources = []
        if best_meta.get('url'):
            sources.append({
                'title': best_meta.get('title', 'Unknown')[:80],
                'url': best_meta['url']
            })
        
        return {
            'answer': answer,
            'confidence': round(confidence, 2),
            'sources': sources
        }

# Initialize chatbot
chatbot = UniversityChatbot()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    data = request.json
    question = data.get('question', '')
    
    if not question:
        return jsonify({'error': 'No question provided'}), 400
    
    result = chatbot.generate_answer(question)
    return jsonify(result)

@app.route('/stats', methods=['GET'])
def stats():
    return jsonify({
        'total_documents': len(chatbot.documents),
        'status': 'ready'
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
