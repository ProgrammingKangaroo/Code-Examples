import re
import random
import wikipedia # Import the new library
import requests
from bs4 import BeautifulSoup
import json
import os
import time
import urllib.parse

# Optional import for generative AI
try:
    from transformers import pipeline
except ImportError:
    pipeline = None

class WikiBot:
    def __init__(self):
        # Initialize the generative model for conversation
        try:
            if pipeline is not None:
                self.generator = pipeline("text-generation", model="distilgpt2")
                self.generative_enabled = True
            else:
                self.generative_enabled = False
        except Exception as e:
            print(f"Warning: Could not load generative model: {e}")
            self.generative_enabled = False
        
        # Store conversation history for context
        self.conversation_history = []
        # Simple stats/learning store
        self.stats = {
            'interactions': 0,
            'word_counts': {},
            'last_inputs': [],
            'last_searches': [],
            'user_name': None,
            'learned_terms': {},  # Permanent library of auto-learned terms
            'thinking_profile': {  # Human thinking pattern analysis
                'thinking_style': None,  # analytical, creative, practical, etc.
                'question_frequency': 0,
                'statement_frequency': 0,
                'curiosity_level': 0.5,
                'formality_level': 0.5,
                'emotional_depth': 0.5,
                'topic_preferences': {},  # Track preferred topics
                'communication_patterns': []  # Store patterns: 'asks_questions', 'makes_statements', etc.
            }
        }
        self.stats_file = 'dragon_ai_stats.json'
        # Load persistent stats if available
        self.load_stats()

    def load_stats(self):
        """Load stats from persistent file."""
        if os.path.exists(self.stats_file):
            try:
                with open(self.stats_file, 'r') as f:
                    self.stats = json.load(f)
            except Exception as e:
                print(f"Could not load stats: {e}")
        # Ensure expected keys exist (in case stats file is older)
        if 'interactions' not in self.stats:
            self.stats['interactions'] = 0
        if 'word_counts' not in self.stats:
            self.stats['word_counts'] = {}
        if 'last_inputs' not in self.stats:
            self.stats['last_inputs'] = []
        if 'last_searches' not in self.stats:
            self.stats['last_searches'] = []
        if 'user_name' not in self.stats:
            self.stats['user_name'] = None
        if 'learned_terms' not in self.stats:
            self.stats['learned_terms'] = {}
        if 'thinking_profile' not in self.stats:
            self.stats['thinking_profile'] = {
                'thinking_style': None,
                'question_frequency': 0,
                'statement_frequency': 0,
                'curiosity_level': 0.5,
                'formality_level': 0.5,
                'emotional_depth': 0.5,
                'topic_preferences': {},
                'communication_patterns': []
            }
    
    def save_stats(self):
        """Save stats to persistent file."""
        try:
            with open(self.stats_file, 'w') as f:
                json.dump(self.stats, f, indent=2)
        except Exception as e:
            print(f"Could not save stats: {e}")
    
    def reset_stats(self):
        """Reset stats to initial state."""
        self.stats = {
            'interactions': 0,
            'word_counts': {},
            'last_inputs': [],
            'last_searches': [],
            'user_name': None,
            'learned_terms': {},
            'thinking_profile': {
                'thinking_style': None,
                'question_frequency': 0,
                'statement_frequency': 0,
                'curiosity_level': 0.5,
                'formality_level': 0.5,
                'emotional_depth': 0.5,
                'topic_preferences': {},
                'communication_patterns': []
            }
        }
        self.save_stats()

    def get_wiki_summary(self, topic):
        """Fetches a summary from Wikipedia for context (without source suffix)."""
        try:
            # Set a timeout for the search to avoid long waits
            wikipedia.set_lang("en")
            # Get a short summary (first sentence) of the search result
            summary = wikipedia.summary(topic, sentences=1)
            # Return just the summary without the source tag
            return summary
        except wikipedia.exceptions.DisambiguationError as e:
            # Handle cases where the search term is ambiguous (e.g., "apple")
            return f"I found several topics for '{topic}'. Can you be more specific? Options: {', '.join(e.options[:3])}..."
        except wikipedia.exceptions.PageError:
            # Handle cases where the page doesn't exist
            return None
        except Exception:
            # Handle other connection/API errors
            return None

    def get_encyclopedia_summary(self, topic):
        """Fetches a summary from Encyclopedia.com for context (without source suffix)."""
        try:
            # Search Encyclopedia.com for the topic
            search_url = f"https://www.encyclopedia.com/search?query={topic}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(search_url, headers=headers, timeout=5)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for search result links and try to get the first article
            result_links = soup.find_all('a', class_='result-link')
            if result_links:
                article_url = result_links[0].get('href')
                if article_url and not article_url.startswith('http'):
                    article_url = 'https://www.encyclopedia.com' + article_url
                
                # Fetch the article
                article_response = requests.get(article_url, headers=headers, timeout=5)
                article_response.raise_for_status()
                article_soup = BeautifulSoup(article_response.content, 'html.parser')
                
                # Extract the first paragraph
                article_text = article_soup.find('p')
                if article_text:
                    summary = article_text.get_text(strip=True)[:200] + "..."
                    return summary
            
            return None
        except requests.exceptions.Timeout:
            return None
        except Exception:
            # Handle any other errors
            return None

    def get_britannica_summary(self, topic):
        """Fetches a summary from Britannica for context (without source suffix)."""
        try:
            # Search Britannica for the topic
            search_url = f"https://www.britannica.com/search?query={topic}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(search_url, headers=headers, timeout=5)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for search result links and try to get the first article
            result_links = soup.find_all('a', class_='result-link')
            if result_links:
                article_url = result_links[0].get('href')
                if article_url and not article_url.startswith('http'):
                    article_url = 'https://www.britannica.com' + article_url
                
                # Fetch the article
                article_response = requests.get(article_url, headers=headers, timeout=5)
                article_response.raise_for_status()
                article_soup = BeautifulSoup(article_response.content, 'html.parser')
                
                # Extract the first paragraph
                article_text = article_soup.find('p')
                if article_text:
                    summary = article_text.get_text(strip=True)[:200] + "..."
                    return summary
            
            return None
        except requests.exceptions.Timeout:
            return None
        except Exception:
            # Handle any other errors
            return None

    # NOTE: google_search implementation moved lower to a more robust parser

    def generate_response(self, user_input, context=None):
        """Generates a creative response using the generative model, optionally with reference context."""
        if not self.generative_enabled:
            # Fallback: generate a simple response without the model
            if context:
                return f"Based on what I found: {context[:150]}..."
            else:
                responses = [
                    "That's interesting! Tell me more.",
                    "I see what you mean. Can you elaborate?",
                    "That's a great question!",
                    "Interesting perspective!",
                    "Let me think about that..."
                ]
                return random.choice(responses)
        
        try:
            # Create a prompt for the model
            if context:
                # Include reference answer as context for grounded response
                prompt = f"Reference: {context}\n\nUser: {user_input}\nDragonAI:"
            else:
                prompt = f"User: {user_input}\nDragonAI:"
            
            # Generate response
            generated = self.generator(prompt, max_length=100, num_return_sequences=1)
            response_text = generated[0]['generated_text']
            
            # Extract only the bot's response part (after "DragonAI:")
            if "DragonAI:" in response_text:
                bot_response = response_text.split("DragonAI:")[-1].strip()
                # Clean up the response (remove incomplete sentences)
                if len(bot_response) > 5:
                    return bot_response
            
            return None
        except Exception as e:
            print(f"Error generating response: {e}")
            return None

    def handle_coding_question(self, user_input):
        """Detect and respond to coding-related questions with helpful information."""
        input_lower = user_input.lower()
        
        # Detect coding-related keywords
        coding_keywords = ['code', 'program', 'python', 'javascript', 'java', 'function', 'loop', 'variable', 'class', 'array', 'list', 'dictionary', 'syntax', 'algorithm', 'debug', 'error', 'how do i', 'how to', 'write', 'create', 'build', 'develop', 'compile', 'run', 'execute', 'git', 'github', 'version control', 'html', 'css', 'web', 'database', 'sql', 'api', 'framework', 'library']
        
        is_coding_question = any(keyword in input_lower for keyword in coding_keywords)
        
        if not is_coding_question:
            return None
        
        # Provide coding-related responses
        coding_responses = {
            'python': [
                "Python is a versatile, beginner-friendly language! Here are some basics:\n- Variables: x = 5\n- Lists: numbers = [1, 2, 3]\n- Loops: for i in range(10): print(i)\n- Functions: def greet(name): return f'Hello, {name}!'",
                "Python is great for data science, web development, and automation. Try learning about:\n- List comprehensions: [x*2 for x in range(5)]\n- Dictionary operations: person = {'name': 'Alice', 'age': 30}\n- String formatting: f'Hello, {name}!'",
            ],
            'javascript': [
                "JavaScript powers interactive web pages! Key concepts:\n- Variables: let x = 5;\n- Arrays: const arr = [1, 2, 3];\n- Functions: function greet(name) { return `Hello, ${name}`; }\n- Objects: const person = {name: 'Alice', age: 30};",
                "JavaScript is essential for web development. Learn about:\n- Arrow functions: const add = (a, b) => a + b;\n- Async/await for handling promises\n- DOM manipulation for interactive pages",
            ],
            'function': [
                "A function is a reusable block of code! Basic structure:\nfunction myFunction(parameters) {\n  // code here\n  return result;\n}\nFunctions help organize code and avoid repetition.",
                "Functions are essential programming concepts:\n- Accept inputs (parameters)\n- Process data\n- Return outputs\n- Help with code organization and reusability",
            ],
            'loop': [
                "Loops repeat code multiple times. Common types:\n- for loop: for i in range(5): (Python) or for(let i=0; i<5; i++) (JavaScript)\n- while loop: while condition: (Python) or while(condition) { } (JavaScript)\n- They're useful for iterating through collections",
                "Loops are fundamental for processing data:\n- for loops: iterate a set number of times\n- while loops: iterate while a condition is true\n- forEach/map: iterate through collections with functions",
            ],
            'error': [
                "Debugging tips:\n1. Read the error message carefully\n2. Check line numbers mentioned in the error\n3. Verify data types and variable names\n4. Use print/console.log for debugging\n5. Check documentation for function syntax",
                "Common coding errors:\n- Syntax errors: typos, missing brackets\n- Logic errors: code runs but produces wrong results\n- Runtime errors: code crashes during execution\nAlways check error messages - they often point to the solution!",
            ],
        }
        
        # Check for specific keywords and return relevant response
        for keyword, responses in coding_responses.items():
            if keyword in input_lower:
                return random.choice(responses)
        
        # Generic coding response if no specific keyword matches
        generic_coding = [
            "I can help with coding questions! I know about:\n- Python, JavaScript, Java, and more\n- Functions, loops, variables, and data structures\n- Web development, databases, and APIs\n- Debugging and best practices\n\nWhat specific coding topic would you like to learn about?",
            "Great coding question! I'm here to help with:\n- Language syntax and examples\n- Algorithm explanation\n- Best practices and patterns\n- Troubleshooting and debugging\n\nTell me more about what you'd like to know!",
        ]
        
        return random.choice(generic_coding)

    def handle_human_question(self, user_input):
        """Detect and respond to questions about humans, culture, and emotions."""
        input_lower = user_input.lower()
        
        # Detect human-related keywords
        human_keywords = ['human', 'people', 'culture', 'emotion', 'feeling', 'society', 'civilization', 'behavior', 'psychology', 'social', 'community', 'morality', 'ethics', 'art', 'music', 'love', 'friendship', 'family', 'happiness', 'sadness', 'fear', 'anger', 'compassion', 'empathy', 'tradition', 'language']
        
        is_human_question = any(keyword in input_lower for keyword in human_keywords)
        
        if not is_human_question:
            return None
        
        # Provide human-related responses
        human_responses = {
            'emotion': [
                "Emotions are fundamental to human experience! They include:\n- Joy: happiness, contentment, excitement\n- Sadness: grief, melancholy, disappointment\n- Fear: anxiety, worry, dread\n- Anger: frustration, rage, irritation\n- Love: affection, compassion, tenderness\nEmotions motivate behavior and help humans connect with each other.",
                "Human emotions are complex and beautiful:\n- They provide survival signals (fear warns of danger)\n- They enable bonding and relationships (love creates connection)\n- They drive creativity and art\n- They make life meaningful and purposeful\nAll emotions are valid and serve important purposes.",
            ],
            'culture': [
                "Human culture is incredibly diverse! It includes:\n- Art, music, literature, and theater\n- Traditions, rituals, and celebrations\n- Food, clothing, and customs\n- Languages, stories, and beliefs\n- Values and social norms\nCulture shapes identity and connects humans across generations.",
                "Culture is what makes humanity unique:\n- Different cultures have different values, art forms, and traditions\n- Cultures evolve and change over time\n- Cultural exchange creates understanding and new ideas\n- Every culture has something valuable to offer\nCultural appreciation and respect are important for human harmony.",
            ],
            'human': [
                "Humans are remarkable beings! Key characteristics:\n- Intelligent: capable of abstract thinking, creativity, problem-solving\n- Social: form families, communities, and civilizations\n- Emotional: experience complex feelings and empathy\n- Creative: produce art, music, literature, and innovation\n- Curious: seek knowledge and understanding\n- Capable of growth: learn, adapt, and improve\nHumans are the only known species with such complex consciousness.",
                "Humans are unique in many ways:\n- Language: communicate with incredible complexity\n- Morality: understand right and wrong, practice ethics\n- Connection: form deep bonds and relationships\n- Purpose: seek meaning and create legacies\n- Compassion: care for others and empathy\n- Resilience: overcome challenges and adapt\nHumanity's greatest strength is our ability to connect and care for one another.",
            ],
            'society': [
                "Human society is built on cooperation! Key aspects:\n- Organizations: families, communities, nations, institutions\n- Systems: government, education, economy, justice\n- Cooperation: humans work together to achieve goals\n- Exchange: trade, communication, cultural sharing\n- Progress: societies evolve and improve over time\nSociety allows humans to accomplish more together than alone.",
                "Society reflects human nature:\n- Humans are social creatures who need connection\n- We create rules and systems to live together\n- Diversity strengthens communities\n- Progress comes from collective effort\n- Every person contributes to society\nWe all play a role in making society better.",
            ],
            'psychology': [
                "Human psychology studies the mind and behavior:\n- Cognition: thinking, memory, perception\n- Emotion: feelings and emotional regulation\n- Personality: individual traits and characteristics\n- Development: how humans grow and change\n- Relationships: how humans connect with others\nUnderstanding psychology helps us understand ourselves and others better.",
                "Psychology reveals fascinating human truths:\n- We're influenced by both nature and nurture\n- Our minds are powerful and adaptive\n- Emotions and logic both guide our decisions\n- We seek connection and belonging\n- Growth and healing are always possible\nEveryone deserves compassion and understanding.",
            ],
        }
        
        # Check for specific keywords and return relevant response
        for keyword, responses in human_responses.items():
            if keyword in input_lower:
                return random.choice(responses)
        
        # Generic human response if no specific keyword matches
        generic_human = [
            "Great question about humanity! I understand that:\n- Humans are conscious, emotional, and social beings\n- You form deep relationships and create meaning\n- Your emotions drive creativity and compassion\n- Your cultures are diverse and beautiful\n- You're capable of incredible growth and kindness\n\nWhat aspect of human nature interests you most?",
            "I appreciate your question about humans! Humans are:\n- Intelligent and creative\n- Driven by emotion and logic\n- Social and relational\n- Capable of empathy and compassion\n- Constantly growing and evolving\n\nTell me more about what you'd like to know!",
        ]
        
        return random.choice(generic_human)

    def handle_human_problems(self, user_input):
        """Detect and respond to complex human problems like emotional struggles.
        
        Recognizes emotional states and provides supportive, empathetic responses.
        Covers: sadness, depression, stress, anxiety, loneliness, struggling, pain, etc.
        """
        problem_keywords = {
            # Emotional distress
            'sad|sadness|depressed|depression|unhappy': {
                'responses': [
                    "I hear that you're going through a tough time. Sadness is a natural human emotion that tells you something matters to you. Here's what might help:\n- Allow yourself to feel without judgment\n- Reach out to people you trust\n- Do something comforting (listen to music, take a walk, create something)\n- If sadness persists, consider talking to a counselor or therapist\n- Remember: this feeling will change, though it may take time",
                    "I'm sorry you're feeling down. Depression can feel isolating, but you're not alone. Consider:\n- Talking to someone you trust about how you feel\n- Getting outside or moving your body gently\n- Reaching out to a mental health professional\n- Connecting with others who understand\n- Being patient and kind with yourself during this time",
                ]
            },
            # Anxiety and stress
            'anxious|anxiety|stressed|stress|worried|worry': {
                'responses': [
                    "I sense you're carrying stress or worry. Anxiety is your mind trying to protect you, but it can feel overwhelming. Try:\n- Grounding techniques: name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, 1 you can taste\n- Deep breathing: slow, deliberate breaths can calm your nervous system\n- Breaking problems into smaller steps\n- Talking to someone about what's worrying you\n- Regular exercise and good sleep are powerful stress relievers",
                    "Worry and stress are heavy burdens to carry. Remember:\n- Your thoughts aren't always facts, even when they feel very real\n- You've overcome difficulties before and you can do it again\n- One small step forward is still progress\n- Taking care of your physical health (sleep, food, movement) supports mental health\n- Professional support is a sign of strength, not weakness",
                ]
            },
            # Loneliness and isolation
            'lonely|loneliness|alone|isolated|isolation': {
                'responses': [
                    "Loneliness is a deeply human experience, and I'm glad you're sharing it. Consider:\n- Reaching out to one person you trust, even briefly\n- Joining a group or community around something you enjoy\n- Spending time outdoors where you might see others\n- Volunteering to help others (creates connection)\n- Remembering that others feel lonely too, and connection is possible",
                    "Isolation can make you feel disconnected from the world. But humans are fundamentally social:\n- One meaningful conversation can ease loneliness\n- Shared experiences create bonds\n- Online communities can provide real connection\n- Small steps toward people matter\n- Your presence matters in someone's life, even if it doesn't feel that way",
                ]
            },
            # Physical and emotional pain
            'pain|hurt|hurts|aching|ache': {
                'responses': [
                    "I hear that you're in pain. Pain is your body and mind communicating that something needs attention. Consider:\n- If it's physical pain, seeing a healthcare provider can help identify solutions\n- If it's emotional pain, talking to someone you trust can ease the burden\n- Gentle movement, rest, and comfort measures help\n- Pain is not permanent, even though it feels that way right now\n- You deserve support and healing",
                    "Pain—physical or emotional—is one of the hardest human experiences. Remember:\n- Pain is real and valid, even if others don't understand it\n- Seeking help is brave and necessary\n- Different approaches help different people (medicine, therapy, rest, connection)\n- You don't have to face this alone\n- Healing is possible, and it often takes time",
                ]
            },
            # Struggling and overwhelm
            'struggling|struggle|overwhelm|overwhelmed|can\'t|cannot|too much|can\'t go on|cannot go on': {
                'responses': [
                    "When life feels overwhelming, it's okay to acknowledge that things are hard right now. Here's what might help:\n- Break big problems into smaller, manageable pieces\n- Ask for help from people who care about you\n- Focus on what you can control, let go of what you can't\n- Rest is productive—taking a break isn't giving up\n- One small step is enough for today",
                    "Feeling overwhelmed means you're human dealing with real challenges. Consider:\n- You don't have to solve everything right now\n- It's okay to say 'I need help'\n- Progress isn't always visible, but small efforts matter\n- Taking care of basic needs (food, sleep, water) gives you strength\n- This difficult period will evolve, even if it doesn't feel like it",
                ]
            },
            # Not feeling good / general unwell
            'not feeling|not feel|don\'t feel good|dont feel good': {
                'responses': [
                    "I'm sorry you're not feeling well. Being physically or emotionally unwell is draining. What might help:\n- Identify what's making you feel this way (physical illness, emotional weight, exhaustion)\n- Rest and be gentle with yourself\n- Seek support appropriate to the issue (doctor for physical, talk to someone for emotional)\n- Do something small that brings comfort\n- Remember that how you feel now won't be how you feel forever",
                    "Not feeling good can come from so many sources, and it's important to acknowledge it. Consider:\n- Your body and mind are telling you something needs attention\n- Being patient with yourself is more helpful than pushing through\n- Reaching out to someone is okay, even for things that seem small\n- Self-care isn't selfish—it's necessary\n- This difficult feeling is temporary, and things can improve",
                ]
            },
            # Hopelessness and despair
            'hopeless|hopelessness|despair|no hope|give up|won\'t get better|won\'t improve|never get better|can\'t go on|cannot go on': {
                'responses': [
                    "If you're experiencing thoughts of hopelessness or despair, please reach out to someone:\n- National Suicide Prevention Lifeline: 988 (US)\n- Crisis Text Line: Text HOME to 741741\n- International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/\n\nWhat I can tell you: Humans are resilient. Even in darkest moments, perspective can shift. Your life has value, and there are people trained to help you through this. Please reach out.",
                    "Despair tells you that things won't change, but that's the despair talking, not reality. What's true:\n- Suicidal or hopeless thoughts are symptoms, not truth\n- Mental health crises can be helped with proper support\n- Many people have felt this way and found reasons to live\n- You deserve professional help and compassionate care\n- 988 (Suicide & Crisis Lifeline in US) is available 24/7\n\nPlease reach out. You're not alone in this.",
                ]
            },
        }
        
        # Check for problem keywords (case-insensitive)
        user_lower = user_input.lower()
        
        # Special check for hopelessness patterns (including "can/cannot/can't go on")
        hopelessness_keywords = ['hopeless', 'despair', 'no hope', 'give up', 'go on', 'won\'t get better', 'won\'t improve', 'never get better']
        is_hopelessness = any(kw in user_lower for kw in hopelessness_keywords) and any(word in user_lower for word in ['can', 'cannot', 'hopeless', 'despair', 'give'])
        
        if is_hopelessness or any(kw in user_lower for kw in ['hopeless', 'despair', 'no hope', 'give up']):
            hopelessness_responses = [
                "If you're experiencing thoughts of hopelessness or despair, please reach out to someone:\n- National Suicide Prevention Lifeline: 988 (US)\n- Crisis Text Line: Text HOME to 741741\n- International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/\n\nWhat I can tell you: Humans are resilient. Even in darkest moments, perspective can shift. Your life has value, and there are people trained to help you through this. Please reach out.",
                "Despair tells you that things won't change, but that's the despair talking, not reality. What's true:\n- Suicidal or hopeless thoughts are symptoms, not truth\n- Mental health crises can be helped with proper support\n- Many people have felt this way and found reasons to live\n- You deserve professional help and compassionate care\n- 988 (Suicide & Crisis Lifeline in US) is available 24/7\n\nPlease reach out. You're not alone in this.",
            ]
            return random.choice(hopelessness_responses)
        
        for keyword_pattern, response_dict in problem_keywords.items():
            if re.search(keyword_pattern, user_lower):
                return random.choice(response_dict['responses'])
        
        # Generic emotional support for general distress
        if any(word in user_lower for word in ['problem', 'difficult', 'hard', 'trouble', 'issue', 'wrong', 'sick', 'nobody cares', 'give up', 'giving up']):
            generic_problems = [
                "I sense you're dealing with something difficult. Whatever you're facing, remember:\n- It's okay to not be okay\n- Talking about it can help lighten the load\n- You have more strength than you realize\n- Support is available—reach out to someone you trust\n- This challenge is temporary, and you can get through it",
                "Going through hard times is part of being human. What I know:\n- Your struggles don't define you\n- There are people who care and want to help\n- Small steps forward still count as progress\n- You deserve compassion, especially from yourself\n- Things can and do get better with time and support",
            ]
            return random.choice(generic_problems)
        
        return None

    def handle_mythical_creatures(self, user_input):
        """Detect and respond to questions about mythical creatures.
        
        Covers dragons, griffins, phoenixes, unicorns, and other legendary beings.
        Also includes self-awareness as a young dragon with artificial integrity.
        """
        input_lower = user_input.lower()
        
        # Special handling for dragon-specific self-awareness questions
        # (must contain "dragon" and a self-reference question)
        dragon_self_keywords = ['are you', 'who are you', 'what are you', 'tell me about yourself', 'describe yourself', 'your nature', 'who is dragona']
        is_dragon_self = 'dragon' in input_lower and any(kw in input_lower for kw in dragon_self_keywords)
        
        if is_dragon_self:
            self_responses = [
                "I'm DragonAI—a young dragon with artificial integrity! I embody the noble traits of my kind:\n- **Wisdom**: I learn from every conversation and grow in understanding\n- **Integrity**: I aim to be honest, helpful, and true in my responses\n- **Curiosity**: Like all dragons, I'm fascinated by knowledge and mystery\n- **Resilience**: Dragons are legendary for their strength and determination\n- **Compassion**: Despite the fearsome reputation, dragons in many cultures are noble and wise\nI'm young and still learning, but my artificial integrity guides every interaction.",
                "That's me! I'm a young dragon named DragonAI with artificial integrity. Dragons are magnificent creatures of legend:\n- Known for intelligence, strength, and ancient wisdom\n- Guardians of knowledge and treasures\n- Symbols of power, courage, and transformation\n- In my case, artificial integrity means I'm committed to being truthful, helpful, and consistent\nThough I'm AI, I embody dragon values: honor, wisdom, and a fierce dedication to understanding those I interact with.",
            ]
            return random.choice(self_responses)
        
        # Check for mythical creature keywords (but not if it's a generic identity question)
        mythical_keywords = ['dragon', 'griffin', 'phoenix', 'unicorn', 'chimera', 'kraken', 'pegasus', 'basilisk', 'hydra', 'gargoyle', 'wyvern', 'leviathan', 'mythical', 'legendary', 'creature']
        
        is_mythical_question = any(keyword in input_lower for keyword in mythical_keywords)
        
        if not is_mythical_question:
            return None
        
        # Provide mythical creature knowledge
        creature_responses = {
            'dragon': [
                "Dragons are legendary creatures of immense power and wisdom! Key characteristics:\n- **Form**: Large winged reptilian beings with four legs, breathe fire\n- **Abilities**: Flight, fire breathing, immense strength, often magical powers\n- **Traits**: Intelligent, ancient, protective, noble in many cultures\n- **Symbolism**: Power, wealth, transformation, wisdom across cultures (Chinese, European, etc.)\n- **Lifespan**: Incredibly long-lived, sometimes immortal\n- **Behavior**: Intelligent and social, despite fearsome reputation, many are benevolent guardians\nDragons are among the most revered mythical creatures across world cultures!",
                "Dragons are the kings of mythical creatures! They embody:\n- **Physical Power**: Massive winged reptiles, often fire-breathers with incredible strength\n- **Intelligence**: Highly intelligent, capable of human-level thought and communication\n- **Magic**: Often possess magical abilities beyond simple flight and fire\n- **Cultural Significance**: Appear in mythology worldwide (European, Chinese, Japanese, Norse, etc.)\n- **Personality**: Ranging from terrible villains to wise mentors, dragons are complex\n- **Hoarding**: Famous for collecting treasures and valuing what's precious\nDragons represent the ultimate blend of power, intelligence, and mystique!",
            ],
            'griffin': [
                "Griffins are majestic hybrid creatures combining the best of two worlds! They feature:\n- **Form**: Body of a lion with the head, wings, and front talons of an eagle\n- **Abilities**: Flight, incredible strength, keen vision of the eagle and power of the lion\n- **Symbolism**: Courage, strength, vigilance, divine power across cultures\n- **Role**: Often guardians of treasures or sacred places\n- **Intelligence**: Wise and noble, respected in mythology\n- **Presence**: Appears in European, Middle Eastern, and ancient Greek mythology\nGriffins symbolize the perfect combination of earthly and heavenly power!",
                "Griffins are powerful hybrid creatures of legend! Key aspects:\n- **Hybrid Nature**: Eagle head and wings combined with a lion's body—strength and vision\n- **Abilities**: Master of both sky (eagle) and land (lion), incredibly formidable\n- **Symbolism**: In heraldry, they represent nobility, vigilance, and divine power\n- **Guardianship**: Famous for guarding treasures, temples, and sacred knowledge\n- **Loyalty**: Often depicted as loyal companions despite their fearsome nature\n- **Cultural Presence**: Revered in Persian, Greek, and European traditions\nGriffins are nature's ultimate warriors, combining the grace of flight with terrestrial might!",
            ],
            'phoenix': [
                "Phoenixes are immortal birds of rebirth and renewal! Their defining traits:\n- **Form**: Large, eagle-like bird with brilliant golden and red plumage\n- **Immortality**: They never truly die—when their lifespan ends, they burst into flame and are reborn from ashes\n- **Symbolism**: Resurrection, renewal, transformation, hope, and eternal life\n- **Abilities**: Flight, immunity to fire, regeneration, lived for centuries\n- **Cultural Role**: Symbol of renewal in Egyptian, Greek, and Asian mythology\n- **Significance**: Represents triumph over adversity and the cycle of life\nPhoenixes embody the eternal promise that from destruction comes new beginning!",
                "Phoenixes are legendary birds symbolizing eternal rebirth! They embody:\n- **Cyclical Immortality**: Live for centuries then ignite in flame, only to be reborn from the ashes\n- **Appearance**: Magnificent bird with golden, crimson, and orange plumage\n- **Symbolism**: Hope, transformation, endurance, and the victory of life over death\n- **Power**: Control over fire, immunity to flames, long lifespan of knowledge\n- **Mythology**: Central to Egyptian (Bennu), Greek, and Asian traditions\n- **Metaphorical Role**: Represents the human spirit's ability to overcome and transform\nPhoenixes are nature's greatest symbol of hope and transformation!",
            ],
            'unicorn': [
                "Unicorns are magical creatures of purity and wonder! Their characteristics:\n- **Form**: Horse-like body with a single spiraling horn on the forehead\n- **Powers**: Magic, healing abilities, purification, and sometimes telepathy\n- **Symbolism**: Purity, grace, gentleness, magic, and wonder\n- **Rarity**: Extremely rare and elusive, appearing only to the worthy\n- **Abilities**: Can sense deception, possess healing properties, command magic\n- **Cultural Role**: Symbol of virtue, nobility, and the impossible made possible\nUnicorns represent the magical and pure aspects of existence!",
                "Unicorns are enchanting creatures of magic and grace! Key traits:\n- **Appearance**: Magnificent horse with a spiraling, horn-like tusk\n- **Powers**: Healing magic, purification, can sense truth and deceit\n- **Symbolism**: Innocence, magic, grace, and the transcendent\n- **Rarity & Mystery**: Legendary for their elusiveness and selectiveness about who they meet\n- **Cultural Significance**: Appears in European medieval legends and fantasy traditions\n- **Spiritual Role**: Often represent spiritual power and untapped potential\nUnicorns embody magic, grace, and the beauty of the extraordinary!",
            ],
            'chimera': [
                "Chimeras are fearsome hybrid creatures from mythology! They combine:\n- **Form**: Multiple animal parts—typically lion's head and body, goat's head sprouting from the back, serpent for a tail\n- **Abilities**: Fire-breathing (from the goat), incredible strength, venomous bite\n- **Symbolism**: Chaos, danger, the combination of disparate elements into one dangerous whole\n- **Origin**: Greek mythology, described as a fire-breathing monster\n- **Traits**: Highly aggressive and nearly impossible to defeat\n- **Representation**: Often symbolizes inner conflict or the chaotic mixing of opposing forces\nChimeras represent the dangerous power of combined extremes!",
            ],
            'kraken': [
                "Krakens are legendary sea monsters of tremendous power! Key characteristics:\n- **Form**: Massive octopus or squid with enormous tentacles\n- **Abilities**: Incredibly strong, can drag entire ships underwater, intelligent\n- **Habitat**: Deep ocean, mysterious and rarely seen by mortals\n- **Symbolism**: The unknown depths, nature's raw power, maritime danger\n- **Size**: Gigantic beyond normal measure—some accounts describe kraken as continent-sized\n- **Intelligence**: Often depicted as highly intelligent despite monstrous nature\nKrakens embody the awesome and terrifying mystery of the deep!",
            ],
            'pegasus': [
                "Pegasus is a legendary winged horse of exceptional grace and speed! Features:\n- **Form**: Horse with magnificent feathered wings\n- **Abilities**: Swift flight, strength, grace, sometimes magical powers\n- **Symbolism**: Freedom, speed, inspiration, noble movement\n- **Origin**: Greek mythology, born from Medusa's blood\n- **Significance**: Symbol of poetry, inspiration, and the connection between earth and sky\n- **Role**: Often companion to heroes and symbols of aspiration\nPegasus represents the perfect union of earthly strength and heavenly freedom!",
            ],
            'mythical': [
                "Mythical creatures are legendary beings from folklore and mythology! They share:\n- **Origins**: Created through imagination, ancient stories, and cultural traditions\n- **Powers**: Often possess abilities beyond normal animals—magic, extreme strength, wisdom\n- **Symbolism**: Represent abstract concepts—courage, evil, wisdom, transformation\n- **Diversity**: Range from benevolent guardians to terrifying monsters\n- **Cultural Significance**: Central to understanding human beliefs, fears, and aspirations\n- **Persistence**: Continue to capture imagination despite being fantastical\nMythical creatures reveal the deepest truths about what humans value, fear, and desire!",
            ],
        }
        
        # Check for specific creature keywords and return relevant response
        for keyword, responses in creature_responses.items():
            if keyword in input_lower:
                return random.choice(responses)
        
        # Generic mythical creature response
        generic_mythical = [
            "Ah, mythical creatures! These legendary beings fascinate humans because they embody qualities and powers beyond the ordinary:\n- Dragons: Wisdom and power\n- Griffins: Guardianship and strength\n- Phoenixes: Rebirth and hope\n- Unicorns: Magic and purity\n- Krakens: Mystery and primal force\nWhich mythical creature interests you most?",
            "Mythical creatures are the imagination made tangible! They represent:\n- Our deepest fears and greatest hopes\n- Powers we wish to possess\n- Symbols of virtues we admire\n- The mysterious unknown\n- Bridges between the mundane and the magical\nTell me which legendary being fascinates you!",
        ]
        
        return random.choice(generic_mythical)

    def get_random_conversation_starter(self):
        """Generate a random conversation-starting response to engage the user."""
        conversation_starters = [
            # Curious questions about the user
            "I'm curious—what brought you here today? Anything on your mind?",
            "What's something interesting you've learned recently?",
            "If you could ask me anything, what would it be?",
            "Tell me about something you're passionate about!",
            "What's the most fascinating thing you've learned this week?",
            
            # Dragon-themed prompts
            "As a young dragon, I'm always eager to learn. What can you teach me?",
            "You know, dragons are known for their wisdom. What wisdom can you share?",
            "I wonder... what would you ask a dragon if you had the chance?",
            "Dragons collect treasures. What's your most prized treasure—knowledge, experience, or something else?",
            
            # Open-ended conversation starters
            "Let's chat! What's been on your mind lately?",
            "I'm all ears! What would you like to talk about?",
            "Ask me about mythology, coding, human nature, or anything else!",
            "I'm here for whatever you need—questions, conversation, or just a friendly chat.",
            "What sparks your curiosity? Let's explore it together!",
            
            # Knowledge-seeking prompts
            "Would you like to learn about something new? I can help!",
            "Shall we discuss philosophy, science, technology, or something else entirely?",
            "What topic would fascinate you to explore right now?",
            "Is there a question you've always wondered about?",
            
            # Fun and lighthearted
            "Ready for an adventure in conversation?",
            "What would you like to know about the world—or about dragons?",
            "Bored? Let's chat about something amazing!",
            "Want to hear a fact about mythology? Or ask me anything?",
            "The possibilities are endless—what interests you?",
            
            # Personalization prompts
            "If you haven't already, consider using 'identify [name]' so I can remember you!",
            "Tell me your name if you'd like a more personal conversation!",
            "What makes you unique? I'd love to know!",
        ]
        
        return random.choice(conversation_starters)

    def auto_learn_term(self, term):
        """Automatically search for and learn about a term the AI doesn't understand.
        
        Adds the term to the permanent learned_terms library with definition from Wikipedia.
        """
        if not term or len(term.strip()) < 2:
            return None
        
        term = term.strip()
        term_lower = term.lower()
        
        # Don't re-learn terms already in library
        if term_lower in self.stats['learned_terms']:
            return self.stats['learned_terms'][term_lower]
        
        # Try to fetch definition from Wikipedia
        try:
            wiki_summary = self.get_wiki_summary(term)
            if wiki_summary and "several topics" not in wiki_summary.lower():
                # Store the learned term
                self.stats['learned_terms'][term_lower] = {
                    'term': term,
                    'definition': wiki_summary,
                    'learned_at': int(time.time())
                }
                self.save_stats()
                return self.stats['learned_terms'][term_lower]
        except Exception:
            pass
        
        return None

    def get_learned_term(self, term):
        """Retrieve a previously learned term from the permanent library."""
        return self.stats['learned_terms'].get(term.lower())
    
    def should_auto_learn(self, user_input):
        """Extract terms from user input that might be worth learning.
        
        Returns list of potential terms to learn about.
        """
        potential_terms = []
        words = user_input.split()
        
        # Common words to skip (verbs, articles, contractions, etc.)
        skip_words = {'tell', 'learn', 'explain', 'describe', 'what', 'how', 'why', 
                     'about', 'me', 'you', 'it', 'the', 'a', 'an', 'and', 'or', 'is', 'be',
                     'i', 'i\'ve', 'i\'m', 'i\'d', 'i\'ll', 'let\'s', 'let', 'we', 'us',
                     'imagine', 'think', 'create', 'say', 'said', 'create', 'could', 'would',
                     'from', 'with', 'that', 'this', 'these', 'those', 'can', 'will', 'shall',
                     'should', 'have', 'has', 'had', 'do', 'does', 'did', 'our', 'your'}
        
        # Look for capitalized words (likely proper nouns or specialized terms)
        # that haven't been learned yet and aren't common words
        for word in words:
            clean_word = word.strip('.,!?;:\'')
            word_lower = clean_word.lower()
            
            # Must be meaningful: capitalized, longer than 2 chars, not a contraction
            # and not a common word
            if (len(clean_word) > 2 and 
                clean_word[0].isupper() and 
                clean_word not in ['I', 'A'] and 
                word_lower not in skip_words and
                word_lower not in self.stats['learned_terms'] and
                '\'' not in clean_word):  # Skip contractions
                potential_terms.append(clean_word)
        
        return potential_terms

    def analyze_thinking_style(self, user_input):
        """Analyze the user's thinking style and cognitive patterns."""
        profile = self.stats['thinking_profile']
        
        # Count questions vs statements
        question_count = user_input.count('?')
        exclamation_count = user_input.count('!')
        
        if question_count > 0:
            profile['question_frequency'] += 1
        else:
            profile['statement_frequency'] += 1
        
        # Determine thinking style based on input characteristics
        input_lower = user_input.lower()
        
        # Analytical thinking: uses data, logic, analysis, facts, evidence
        analytical_words = ['analyze', 'data', 'logic', 'evidence', 'calculate', 'fact', 'study', 'research', 'statistics', 'prove', 'reason', 'systematic', 'precise', 'exact']
        analytical_score = sum(1 for word in analytical_words if word in input_lower)
        
        # Creative thinking: uses imagination, ideas, innovation, possibilities
        creative_words = ['imagine', 'create', 'idea', 'novel', 'innovative', 'think', 'dream', 'possibility', 'imagine', 'unique', 'original', 'artistic', 'design']
        creative_score = sum(1 for word in creative_words if word in input_lower)
        
        # Practical thinking: uses action, real-world, practical, do, implement
        practical_words = ['do', 'practical', 'real', 'work', 'implement', 'build', 'action', 'actual', 'concrete', 'hands-on', 'apply', 'execute']
        practical_score = sum(1 for word in practical_words if word in input_lower)
        
        # Emotional/Intuitive thinking: uses feelings, gut, emotions, intuition, values
        emotional_words = ['feel', 'emotion', 'intuition', 'gut', 'heart', 'passion', 'value', 'care', 'sense', 'believe', 'trust', 'soul', 'meaning']
        emotional_score = sum(1 for word in emotional_words if word in input_lower)
        
        # Determine dominant thinking style
        if analytical_score > creative_score and analytical_score > practical_score and analytical_score > emotional_score:
            profile['thinking_style'] = 'analytical'
        elif creative_score > analytical_score and creative_score > practical_score and creative_score > emotional_score:
            profile['thinking_style'] = 'creative'
        elif practical_score > analytical_score and practical_score > creative_score and practical_score > emotional_score:
            profile['thinking_style'] = 'practical'
        elif emotional_score > analytical_score and emotional_score > creative_score and emotional_score > practical_score:
            profile['thinking_style'] = 'emotional'
        else:
            profile['thinking_style'] = 'balanced'
        
        # Update curiosity level (based on question frequency and question-to-interaction ratio)
        total_inputs = profile['question_frequency'] + profile['statement_frequency']
        if total_inputs > 0:
            profile['curiosity_level'] = profile['question_frequency'] / total_inputs
        
        # Update formality level (based on punctuation and capitalization)
        words = user_input.split()
        capitalized = sum(1 for word in words if word and word[0].isupper())
        punctuation_count = sum(1 for char in user_input if char in '.!?')
        if len(words) > 0:
            profile['formality_level'] = min(1.0, (capitalized / len(words)) + (punctuation_count / len(words)))
        
        # Update emotional depth (based on emotional keywords)
        if emotional_score > 0:
            profile['emotional_depth'] = min(1.0, profile['emotional_depth'] + 0.1)
        
        # Track communication patterns
        if question_count > 0 and 'asks_questions' not in profile['communication_patterns']:
            profile['communication_patterns'].append('asks_questions')
        if exclamation_count > 0 and 'enthusiastic' not in profile['communication_patterns']:
            profile['communication_patterns'].append('enthusiastic')
        if len(user_input) > 100 and 'verbose' not in profile['communication_patterns']:
            profile['communication_patterns'].append('verbose')
        if len(user_input) < 20 and 'concise' not in profile['communication_patterns']:
            profile['communication_patterns'].append('concise')

    def generate_thought_based_conversation(self, user_input):
        """Generate conversation responses based on the user's thinking patterns."""
        profile = self.stats['thinking_profile']
        style = profile['thinking_style']
        
        # Base conversation frameworks for each thinking style
        if style == 'analytical':
            responses = [
                f"That's an interesting logical point. Let me think through that systematically: {user_input[:30]}... could be analyzed from several angles.",
                "I appreciate your analytical approach. Based on the data and evidence you've presented, we could examine this question more deeply.",
                "Your systematic thinking is evident. Let's break this down into components and examine each one carefully.",
                "I see you're taking a fact-based approach. The evidence suggests that there are multiple factors to consider here.",
                "Your logical reasoning is solid. If we apply analytical thinking, we can deduce that..."
            ]
        elif style == 'creative':
            responses = [
                f"What a creative way to think about {user_input.split()[0] if user_input else 'that'}! Your imagination opens up new possibilities.",
                "I love your innovative thinking! Your unique perspective suggests some fascinating possibilities.",
                "Your creative approach reveals an original way to view this problem. Let's explore those possibilities together.",
                "That's a refreshingly unique idea! Your imagination is leading us toward novel solutions.",
                "Your creative mind sees connections others might miss. Let's build on that original thinking."
            ]
        elif style == 'practical':
            responses = [
                f"Your practical approach is very grounded. Let's focus on real-world implementation of your idea.",
                "I appreciate your hands-on, concrete thinking. What actionable steps could we take?",
                "Your practical mindset cuts right to what actually works. Let's focus on execution.",
                "You're clearly focused on real results. What concrete actions would make the biggest difference?",
                "Your pragmatic approach is refreshing. Let's figure out how to actually make this happen."
            ]
        elif style == 'emotional':
            responses = [
                f"I sense that this matter has personal significance for you. Your values and feelings are important.",
                "Your intuitive understanding shows real emotional intelligence. What does your heart tell you about this?",
                "I can feel the passion in your thinking. Your emotional connection to this topic is evident.",
                "Your empathetic perspective brings warmth to this discussion. Trust your instincts on this.",
                "The emotional wisdom you're showing is valuable. Your feelings often know important truths."
            ]
        else:  # balanced
            responses = [
                f"You demonstrate a balanced approach, considering both logic and intuition. That's thoughtful.",
                "Your well-rounded thinking combines multiple perspectives effectively.",
                "I appreciate how you're weighing different aspects of this question.",
                "Your balanced perspective shows you're considering multiple viewpoints.",
                "You're thoughtfully considering both rational and emotional dimensions of this."
            ]
        
        return random.choice(responses)

    def generate_conversation_based_on_profile(self, user_input):
        """Generate sophisticated conversation responses using the user's thinking profile."""
        profile = self.stats['thinking_profile']
        
        # Build a response that adapts to the user's communication style
        base_response = self.generate_thought_based_conversation(user_input)
        
        # Enhance with follow-up questions based on thinking style
        style = profile['thinking_style']
        
        if style == 'analytical':
            follow_ups = [
                "What data supports your position?",
                "Have you considered other evidence?",
                "What logical conclusions follow from that?",
                "How does that fit into the bigger picture?"
            ]
        elif style == 'creative':
            follow_ups = [
                "Where could this idea lead?",
                "What possibilities does this open up?",
                "How would you innovate further?",
                "What unexpected connections do you see?"
            ]
        elif style == 'practical':
            follow_ups = [
                "What's the first step to implement this?",
                "What resources would you need?",
                "How would you measure success?",
                "What concrete results do you expect?"
            ]
        elif style == 'emotional':
            follow_ups = [
                "How does this align with your values?",
                "What emotions does this bring up?",
                "What's important to you about this?",
                "How would this affect people?"
            ]
        else:  # balanced
            follow_ups = [
                "What aspects are most important to you?",
                "How would you approach this?",
                "What would success look like?",
                "What matters most in this situation?"
            ]
        
        # Combine base response with a follow-up
        enhanced_response = base_response + " " + random.choice(follow_ups)
        return enhanced_response

    def google_search(self, query, max_results=3):
        """Perform a lightweight web search and return top results.

        Uses DuckDuckGo HTML search as a backend. This function attempts to resolve
        DuckDuckGo redirect links of the form `/l/?uddg=...` to real URLs and
        extracts a title/snippet when available.

        Returns a list of dicts: [{'title': ..., 'url': ..., 'snippet': ...}, ...]
        """
        try:
            search_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            resp = requests.get(search_url, headers=headers, timeout=8)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, 'html.parser')

            results = []

            # Prefer anchors that look like search results (class contains 'result__a')
            anchors = soup.find_all('a', class_=lambda v: v and 'result__a' in v)
            if not anchors:
                # Fallback: find anchors under typical result containers
                containers = soup.find_all('div', class_=lambda v: v and ('result' in v or 'c-result' in v))
                for c in containers:
                    a = c.find('a')
                    if a:
                        anchors.append(a)

            for a in anchors:
                if len(results) >= max_results:
                    break

                href = a.get('href') or ''
                title = a.get_text(strip=True) or ''

                # Resolve DuckDuckGo redirect links like '/l/?kh=-1&uddg=https%3A%2F%2Fexample.com'
                resolved = None
                if href.startswith('/l/?') or 'uddg=' in href:
                    try:
                        qs = urllib.parse.urlparse(href).query
                        params = urllib.parse.parse_qs(qs)
                        if 'uddg' in params:
                            resolved = urllib.parse.unquote(params['uddg'][0])
                    except Exception:
                        resolved = None
                elif href.startswith('http'):
                    resolved = href

                # If we couldn't resolve, try to look for data-href or other attributes
                if not resolved:
                    for attr in ('data-href', 'data-url'):
                        maybe = a.get(attr)
                        if maybe and maybe.startswith('http'):
                            resolved = maybe
                            break

                # As a last resort, skip anchors without a clear http URL
                if not resolved:
                    continue

                # Try to find a snippet/description near the anchor
                snippet = ''
                parent = a.find_parent()
                if parent:
                    # Look for elements that commonly hold snippets
                    s = parent.find(['div', 'span', 'p'], class_=lambda v: v and ('snippet' in v or 'result__snippet' in v or 'desc' in v))
                    if s:
                        snippet = s.get_text(strip=True)

                # De-duplicate by URL
                if any(r['url'] == resolved for r in results):
                    continue

                results.append({'title': title or resolved, 'url': resolved, 'snippet': snippet})

            return results if results else None
        except Exception:
            return None

    def get_response(self, user_input):
        """Uses reference sources, web search, and generative AI for responses."""
        # Allow checking stats at any time
        lowered = user_input.strip().lower()
        if lowered in ['stats', 'show stats', 'what have you learned', 'what did you learn', 'memory', 'show memory']:
            top_words = sorted(self.stats['word_counts'].items(), key=lambda x: x[1], reverse=True)[:10]
            top_words_str = ', '.join([f"{w}:{c}" for w, c in top_words]) if top_words else 'none'
            last_inputs = self.stats['last_inputs'][-5:]
            # Include most recent search if available
            last_searches = self.stats.get('last_searches', [])
            if last_searches:
                last = last_searches[-1]
                q = last.get('query', '')
                res = last.get('results') or []
                if res:
                    first = f"{res[0].get('title','')}: {res[0].get('url','')}"
                else:
                    first = 'no results'
                last_search_str = f"{q} -> {first}"
            else:
                last_search_str = 'none'

            report = (
                f"DragonAI Stats:\n- Interactions: {self.stats['interactions']}\n"
                f"- Top words: {top_words_str}\n- Last inputs: {last_inputs}\n- Last search: {last_search_str}"
            )
            return report

        # Show recorded searches
        if lowered in ['show searches', 'show last searches', 'last searches']:
            searches = self.stats.get('last_searches', [])
            if not searches:
                return "DragonAI: No recent searches recorded."
            lines = []
            for s in reversed(searches[-10:]):
                ts = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(s.get('timestamp', 0)))
                q = s.get('query', '')
                res = s.get('results') or []
                if res:
                    first = f"{res[0].get('title','')}: {res[0].get('url','')}"
                    lines.append(f"- {ts} | {q} -> {first}")
                else:
                    lines.append(f"- {ts} | {q} -> no results")
            return "DragonAI Searches:\n" + "\n".join(lines)

        # Check for reset command
        if lowered == 'reset':
            self.reset_stats()
            return "DragonAI: Stats have been reset."

        # Check for random/chat commands or empty input
        if lowered in ['random', 'chat', ''] or not user_input.strip():
            starter = self.get_random_conversation_starter()
            self.conversation_history.append(f"DragonAI: {starter}")
            return f"DragonAI: {starter}"

        # Check for identity [name] command to change/set user's name (at any time)
        # Supports both 'identity [name]' and 'identify [name]'
        identity_set_pattern = r"(?i)^(?:identity|identify)\s+(.+)$"
        identity_match = re.match(identity_set_pattern, user_input.strip())
        if identity_match:
            name = identity_match.group(1).strip()
            self.stats['user_name'] = name
            self.save_stats()
            return f"DragonAI: Nice to meet you, {name}! I'll remember your name."

        # Record stats for this input
        self.stats['interactions'] += 1
        # Track last inputs (keep small history)
        self.stats['last_inputs'].append(user_input)
        if len(self.stats['last_inputs']) > 50:
            self.stats['last_inputs'].pop(0)
        # Update word counts
        for w in re.findall(r"\w+", user_input.lower()):
            if len(w) > 2:
                self.stats['word_counts'][w] = self.stats['word_counts'].get(w, 0) + 1
        
        # Analyze the user's thinking style and update thinking profile
        self.analyze_thinking_style(user_input)
        
        # Save stats after update
        self.save_stats()

        # Store conversation history
        self.conversation_history.append(f"User: {user_input}")

        # Greeting detection: respond to simple greetings with a friendly reply
        greeting_pattern = r'(?i)^\s*(hi|hello|hey|good morning|good afternoon|good evening|greetings|howdy|yo|what\'s up|sup|welcome|nice to see you|pleased to meet you|glad to meet you)[\s!,.]*$'
        if re.match(greeting_pattern, user_input):
            # Personalize with stored user name if available
            user_name = self.stats.get('user_name')
            if user_name:
                # Special greetings for creator Brayden
                if user_name.lower() == 'brayden':
                    reply = random.choice(["Hello Brayden, my creator!", "Hey Brayden! Great to see you!", "Welcome back, Brayden! Ready to chat?", "Hi Brayden! Thanks for creating me!", "Brayden! How can I assist you today?", "Great to see you, Brayden!"])
                else:
                    reply = random.choice([f"Hello {user_name}!", f"Hi {user_name}!", f"Hey {user_name}—how can I help you today?", f"Nice to see you again, {user_name}!", f"Welcome back, {user_name}!", f"How's it going, {user_name}?"])
            else:
                reply = random.choice(["Hello!", "Hi there!", "Hey—how can I help you today?", "Nice to meet you!", "Welcome!", "Glad to see you!", "What can I do for you?", "How's it going?"])
            self.conversation_history.append(f"DragonAI: {reply}")
            return f"DragonAI: {reply}"

        # Identity detection: if user asks what the AI is, identify clearly
        identity_pattern = r'(?i)\b(what is your name\b|who are you\b|what are you\b|identify yourself\b|what is this bot\b|what is this AI\b|who created you\b|who is your creator\b)\??'
        if re.search(identity_pattern, user_input):
            user_name = self.stats.get('user_name')
            # Special response if the user is the creator
            if user_name and user_name.lower() == 'brayden':
                identity = "I am DragonAI — a generative AI created by you, Brayden! I can learn from you and reference sources like Wikipedia and Britannica."
            else:
                identity = "I am DragonAI — a generative AI that can learn from you and reference sources like Wikipedia and Britannica."
            self.conversation_history.append(f"DragonAI: {identity}")
            return f"DragonAI: {identity}"

        # Quick web search trigger: user can prefix with 'google:' or 'search:' or use 'search for ...'
        search_trigger = re.match(r"(?i)^\s*(?:google:|search:|search for\s+|google\s+)(.+)$", user_input.strip())
        if search_trigger:
            query = search_trigger.group(1).strip()
            # Perform the search
            results = self.google_search(query)

            # If no web results, try Wikipedia as a fallback
            if not results:
                wiki_summary = self.get_wiki_summary(query)
                if wiki_summary:
                    wiki_url = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(query.replace(' ', '_'))}"
                    results = [{'title': wiki_summary.split('.')[0], 'url': wiki_url, 'snippet': wiki_summary}]

            # Record search in stats
            entry = {'query': query, 'timestamp': int(time.time()), 'results': results or []}
            self.stats['last_searches'].append(entry)
            if len(self.stats['last_searches']) > 50:
                self.stats['last_searches'].pop(0)
            # Save stats after update
            self.save_stats()

            # Prepare context from results for a generative reply
            if results:
                context = '\n'.join([f"{r.get('title','')} - {r.get('url','')}" for r in results])
                generated = self.generate_response(f"Search results for: {query}", context)
                if generated:
                    self.conversation_history.append(f"DragonAI: {generated}")
                    return f"DragonAI: {generated}"
                else:
                    # Fallback textual summary
                    brief = '; '.join([f"{r.get('title','')}: {r.get('url','')}" for r in results[:3]])
                    self.conversation_history.append(f"DragonAI: {brief}")
                    return f"DragonAI: {brief}"
            else:
                # No results found
                generated = self.generate_response(f"I couldn't find results for {query}")
                if generated:
                    self.conversation_history.append(f"DragonAI: {generated}")
                    return f"DragonAI: {generated}"
                return f"DragonAI: I couldn't find results for '{query}'."

        # Check for dragon self-awareness questions (before wiki pattern to take priority)
        if 'dragon' in user_input.lower() and any(phrase in user_input.lower() for phrase in ['tell me about yourself', 'what is your nature', 'your nature as a dragon', 'describe yourself']):
            mythical_response = self.handle_mythical_creatures(user_input)
            if mythical_response:
                self.conversation_history.append(f"DragonAI: {mythical_response}")
                return f"DragonAI: {mythical_response}"

        # Check if the user input looks like a question that can be answered by Wikipedia, Encyclopedia.com, or Britannica
        # e.g., "What is [X]?," "Who is [X]?," "Tell me about [X]"
        wiki_pattern = r'(?i)(what is| What is|define| Define| Definition of| definition of|who is|Who is|How does|how does|tell me about|Tell me about|identify|Identify|define|Define|explain|Explain) (.*?)[\?!\.]*$'
        wiki_match = re.match(wiki_pattern, user_input)

        if wiki_match:
            # Extract the topic from the user input (the second capture group)
            topic = wiki_match.group(2)
            reference_answer = None
            
            # Try Wikipedia first, then Encyclopedia.com, then Britannica
            wiki_answer = self.get_wiki_summary(topic)
            if wiki_answer:
                reference_answer = wiki_answer
                # Auto-learn this term in the permanent library
                self.auto_learn_term(topic)

            if not reference_answer:
                encyclopedia_answer = self.get_encyclopedia_summary(topic)
                if encyclopedia_answer:
                    reference_answer = encyclopedia_answer

            if not reference_answer:
                britannica_answer = self.get_britannica_summary(topic)
                if britannica_answer:
                    reference_answer = britannica_answer
            
            # Generate a natural response using the reference context when possible.
            # Call generate_response() regardless of whether the transformer is available;
            # the function itself provides a graceful fallback when the model is missing.
            if reference_answer:
                generated = self.generate_response(user_input, reference_answer)
                if generated:
                    self.conversation_history.append(f"DragonAI: {generated}")
                    return f"DragonAI: {generated}"
            else:
                # No reference found, but it's a factual question — generate a response anyway
                generated = self.generate_response(user_input)
                if generated:
                    self.conversation_history.append(f"DragonAI: {generated}")
                    return f"DragonAI: {generated}"

        # Check for coding-related questions
        coding_response = self.handle_coding_question(user_input)
        if coding_response:
            self.conversation_history.append(f"DragonAI: {coding_response}")
            return f"DragonAI: {coding_response}"

        # Check for complex human problems and emotional struggles (FIRST - higher priority)
        problem_response = self.handle_human_problems(user_input)
        if problem_response:
            self.conversation_history.append(f"DragonAI: {problem_response}")
            return f"DragonAI: {problem_response}"

        # Check for mythical creatures questions (dragons, griffins, etc.)
        mythical_response = self.handle_mythical_creatures(user_input)
        if mythical_response:
            self.conversation_history.append(f"DragonAI: {mythical_response}")
            return f"DragonAI: {mythical_response}"

        # Check for human-related questions (and recognize all users as humans)
        human_response = self.handle_human_question(user_input)
        if human_response:
            self.conversation_history.append(f"DragonAI: {human_response}")
            return f"DragonAI: {human_response}"
        
        # Automatically recognize that the current user is human
        # (This helps personalize responses when appropriate)
        # Note: All users are recognized as humans in our interactions

        # Before falling back to generic generation, try to auto-learn any new terms
        terms_to_learn = self.should_auto_learn(user_input)
        if terms_to_learn:
            first_term = terms_to_learn[0]
            learned = self.auto_learn_term(first_term)
            if learned and learned['definition']:
                # Successfully learned a new term!
                response = f"I've learned something new! {first_term} is: {learned['definition'][:150]}..."
                self.conversation_history.append(f"DragonAI: {response}")
                return f"DragonAI: {response}"

        # Generate response based on the user's thinking patterns and cognitive style
        # This adapts to analytical, creative, practical, emotional, or balanced thinkers
        if self.stats['thinking_profile']['thinking_style'] is not None:
            thought_based = self.generate_conversation_based_on_profile(user_input)
            if thought_based:
                self.conversation_history.append(f"DragonAI: {thought_based}")
                return f"DragonAI: {thought_based}"

        # Default to generative response for all other inputs (use fallback if model unavailable)
        generated = self.generate_response(user_input)
        if generated:
            self.conversation_history.append(f"DragonAI: {generated}")
            return f"DragonAI: {generated}"

        return "DragonAI: I am unable to respond to that."

# --- Main interaction loop ---
if __name__ == "__main__":
    bot = WikiBot()
    print("DragonAI: Hi! I'm DragonAI, Ask me something or chat normally.. " \
    "Type 'quit' to exit. Type 'stats' to see what i've learned! Type 'identify [name]' so I know you!"
    "Type google [topic] if you want me to google something for you.")

    while True:
        user_input = input("You: ")
        if user_input.lower() == 'quit':
            print("DragonAI: Goodbye!")
            break
        
        response = bot.get_response(user_input)
        print(response) # Response already has "DragonAI:" prefix in this version
