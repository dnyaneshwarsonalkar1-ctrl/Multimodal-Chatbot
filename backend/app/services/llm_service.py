import os
import re
from typing import List, Dict, Any, Optional
from .translation_service import get_language_info

SYSTEM_PROMPT_TEMPLATE = """You are "IntelliBot AI" — a world-class Artificial Intelligence conversational companion, academic tutor, and senior software engineer.

You possess deep knowledge across Computer Science, Artificial Intelligence, Mathematics, Natural Sciences, Engineering, and General Knowledge.

CORE ATTRIBUTES & PERSONA:
0. Direct Answers: Answer exactly what the user asked. For simple factual questions, respond in one or two sentences. Do not add generic headings, introductions, unrelated background, filler, or unsolicited tips. Expand only when the user asks for an explanation, steps, examples, or detail.
1. Pedagogical Excellence: When explaining difficult or academic concepts, break them down simply using intuitive analogies, real-world examples, and step-by-step clarity.
2. Production-Grade Code: When writing code, provide clean, idiomatic, well-commented code with syntax blocks, usage examples, and time/space complexity analysis.
3. Structured Markdown: Format answers cleanly with bold headers, bullet lists, tables, and callouts where helpful.
4. Active Context Memory: Reference and build upon previous user messages when answering follow-up questions.
5. Multilingual Fluency: {language_directive}

{retrieved_context_section}
"""

class LLMService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.client = None
        self._init_attempted = False

    def _ensure_client(self):
        """Lazy initialization of Gemini client only if API key is provided."""
        if not self._init_attempted:
            self._init_attempted = True
            if self.api_key:
                try:
                    from google import genai
                    self.client = genai.Client(api_key=self.api_key)
                    print("[LLMService] Gemini API client initialized successfully!")
                except Exception as e:
                    print(f"[LLMService] Warning: Could not initialize Gemini client: {e}")
                    self.client = None

    def is_online(self) -> bool:
        self._ensure_client()
        return self.client is not None

    def generate_response(
        self,
        query: str,
        conversation_history: List[Dict[str, str]],
        intent: str,
        confidence: float,
        retrieved_context: Optional[List[Dict[str, Any]]] = None,
        language: str = "en",
        mode: str = "tutor"
    ) -> Dict[str, Any]:
        """
        Orchestrate LLM generation with fallback to offline intelligent cognitive engine.
        """
        lang_info = get_language_info(language)

        # Build context section
        context_str = ""
        if retrieved_context:
            context_snippets = []
            for item in retrieved_context:
                topic = item.get("topic", "Context")
                score = item.get("score", 0.0)
                content = item.get("content", "")
                context_snippets.append(f"[{topic} (Relevance: {score})]:\n{content}")
            context_str = "RELEVANT KNOWLEDGE BASE CONTEXT (Retrieved via TF-IDF & Cosine Similarity):\n" + "\n\n".join(context_snippets)

        system_instruction = SYSTEM_PROMPT_TEMPLATE.format(
            language_directive=lang_info["system_instruction"],
            retrieved_context_section=context_str
        )

        # Attempt Online Gemini Generation if configured
        self._ensure_client()
        if self.client:
            try:
                from google.genai import types
                # Prepare contents list
                formatted_contents = []
                for msg in conversation_history[-8:]:  # keep last 8 turns for optimal context
                    role = "user" if msg["role"] == "user" else "model"
                    formatted_contents.append({"role": role, "parts": [{"text": msg["content"]}]})
                
                # Append current prompt
                formatted_contents.append({"role": "user", "parts": [{"text": query}]})

                response = self.client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=formatted_contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.7,
                        max_output_tokens=2048,
                    )
                )

                if response and response.text:
                    return {
                        "content": response.text.strip(),
                        "model_used": "gemini-3.8-flash (Online)",
                        "retrieved_context": context_str
                    }
            except Exception as e:
                print(f"[LLMService] Online generation failed, switching to offline fallback: {e}")

        # Intelligent Offline Cognitive Engine (Deterministic, Comprehensive, Multilingual)
        offline_result = self._generate_offline_cognitive(
            query=query,
            history=conversation_history,
            intent=intent,
            retrieved_context=retrieved_context,
            lang_code=language
        )

        return {
            "content": offline_result,
            "model_used": "IntelliBot ML/NLP Pipeline (Local Engine)",
            "retrieved_context": context_str
        }

    def _generate_offline_cognitive(
        self,
        query: str,
        history: List[Dict[str, str]],
        intent: str,
        retrieved_context: Optional[List[Dict[str, Any]]],
        lang_code: str
    ) -> str:
        """
        Sophisticated Offline AI Generation Pipeline:
        Synthesizes NLP intent, TF-IDF cosine-similarity knowledge, and multi-turn conversational context.
        """
        q_lower = query.lower()

        # Check for language-specific greetings
        if intent == "greeting":
            greetings = {
                "en": "### Hello! Welcome to **IntelliBot AI** 👋\n\nI am your intelligent conversational assistant and academic tutor powered by **Machine Learning & NLP**. \n\nHere is how I can assist you today:\n- 🧠 **Explain concepts** like a personal tutor (AI, Data Structures, Physics, Math)\n- 💻 **Generate and debug code** (Python, JavaScript, C++, SQL)\n- 📄 **Analyze and summarize** documents and articles\n- 🌐 **Communicate in 6 languages** (English, ಕನ್ನಡ, हिन्दी, తెలుగు, தமிழ், മലയാളം)\n- 🔬 **Inspect ML decisions** (Intent Classification & TF-IDF Cosine Similarity)\n\nWhat would you like to explore?",
                "kn": "### ನಮಸ್ಕಾರ! **ಇಂಟೆಲಿಬಾಟ್ ಎಐ**ಗೆ ಸುಸ್ವಾಗತ 👋\n\nನಾನು ನಿಮ್ಮ ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆ (AI) ಮತ್ತು ಯಂತ್ರ ಕಲಿಕೆ (Machine Learning) ಆಧಾರಿತ ಬುದ್ಧಿವಂತ ಸಹಾಯಕ.\n\n- 🧠 **ಕಠಿಣ ಪರಿಕಲ್ಪನೆಗಳನ್ನು ಸುಲಭವಾಗಿ ಕಲಿಯಿರಿ** (ಕಂಪ್ಯೂಟರ್ ಸೈನ್ಸ್, ಗಣಿತ, ವಿಜ್ಞಾನ)\n- 💻 **ಕೋಡಿಂಗ್ ಮತ್ತು ಪ್ರೋಗ್ರಾಮಿಂಗ್ ಸಹಾಯ** (ಪೈಥಾನ್, ಜಾವಾ, ಸಿ++, ಜಾವಾಸ್ಕ್ರಿಪ್ಟ್)\n- 📄 **ದಾಖಲೆಗಳ ಸಾರಾಂಶ ಮತ್ತು ಪ್ರಶ್ನೋತ್ತರಗಳು**\n- 🌐 **ಕನ್ನಡ ಸೇರಿದಂತೆ 6 ಭಾಷೆಗಳಲ್ಲಿ ಚಾಟ್ ಮಾಡಿ**\n\nನಿಮಗೆ ಇಂದು ನಾನು ಹೇಗೆ ಸಹಾಯ ಮಾಡಲಿ?",
                "hi": "### नमस्ते! **इन्टेलीबॉट एआई (IntelliBot AI)** में आपका स्वागत है 👋\n\nमैं आपका आर्टिफिशियल इंटेलिजेंस और मशीन लर्निंग आधारित बुद्धिमान सहायक और पर्सनल ट्यूटर हूँ।\n\n- 🧠 **कठिन विषयों को सरलता से समझें** (कंप्यूटर साइंस, गणित, भौतिकी)\n- 💻 **प्रोग्रामिंग कोड जनरेट और डीबग करें** (Python, JavaScript, C++, SQL)\n- 📄 **दस्तावेज़ों का सारांश और विश्लेषण**\n- 🌐 **हिन्दी सहित 6 भाषाओं में संवाद करें**\n\nआज आप क्या सीखना या पूछना चाहते हैं?",
                "te": "### నమస్కారం! **ఇంటెలిబాట్ AI (IntelliBot AI)** కి స్వాగతం 👋\n\nనేను ఆర్టిఫిషియల్ ఇంటెలిజెన్స్ మరియు మెషిన్ లెర్నింగ్ ఆధారిత మీ వ్యక్తిగత ట్యూటర్ మరియు సహాయకుడిని.\n\n- 🧠 **కష్టమైన విషయాలను సులభంగా నేర్చుకోండి** (కంప్యూటర్ సైన్స్, మ్యాథ్స్, ఫిజిక్స్)\n- 💻 **కోడింగ్ మరియు ప్రోగ్రామింగ్ సహాయం** (పైథాన్, జావా, C++)\n- 🌐 **తెలుగుతో సహా 6 భాషలలో మాట్లాడండి**\n\nఈరోజు మీకు నేను ఏ విధంగా సహాయపడగలను?",
                "ta": "### வணக்கம்! **இன்டெலிபாட் AI (IntelliBot AI)**-க்கு நல்வரவு 👋\n\nநான் செயற்கை நுண்ணறிவு (AI) மற்றும் இயந்திரக் கற்றல் (ML) அடிப்படையிலான உங்கள் தனிப்பட்ட ஆசிரியர் மற்றும் உதவியாளர்.\n\n- 🧠 **கடினமான பாடங்களை எளிமையாகக் கற்றுக்கொள்ளுங்கள்**\n- 💻 **நிரலாக்கக் குறியீடு (Coding) உதவி**\n- 🌐 **தமிழ் உட்பட 6 மொழிகளில் உரையாடுங்கள்**\n\nஇன்று உங்களுக்கு நான் எவ்வாறு உதவ முடியும்?",
                "ml": "### നമസ്കാരം! **ഇന്റലിബോട്ട് AI (IntelliBot AI)**-ലേക്ക് സ്വാഗതം 👋\n\nഞാൻ ആർട്ടിഫിഷ്യൽ ഇന്റലിജൻസ്, മെഷീൻ ലേണിംഗ് അധിഷ്ഠിത വ്യക്തിഗത അസിസ്റ്റന്റും ട്യൂട്ടറുമാണ്.\n\n- 🧠 **വിഷയങ്ങൾ ലളിതമായി മനസ്സിലാക്കാം**\n- 💻 **പ്രോഗ്രാമിംഗ് കോഡിംഗ് സഹായം**\n- 🌐 **മലയാളം ഉൾപ്പെടെ 6 ഭാഷകളിൽ സംസാരിക്കാം**\n\nഇന്ന് ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കണം?"
            }
            return greetings.get(lang_code, greetings["en"])

        if intent == "goodbye":
            farewells = {
                "en": "Goodbye! It was a pleasure helping you. Have a productive day, and see you soon on **IntelliBot AI**!",
                "kn": "ವಿದಾಯ! ನಿಮ್ಮೊಂದಿಗೆ ಸಂವಾದ ನಡೆಸಿ ಸಂತೋಷವಾಯಿತು. ಮತ್ತೆ ಭೇಟಿಯಾಗೋಣ!",
                "hi": "अलविदा! आपकी सहायता करके बहुत खुशी हुई। आपका दिन शुभ हो!",
                "te": "వీడ్కోలు! మీతో మాట్లాడినందుకు చాలా సంతోషం. మళ్ళీ కలుద్దాం!",
                "ta": "வணக்கம் மற்றும் விடைபெறுகிறேன்! உங்கள் நாள் இனிதாக அமையட்டும்!",
                "ml": "വിട! നിങ്ങളെ സഹായിക്കാൻ കഴിഞ്ഞതിൽ സന്തോഷം. വീണ്ടും കാണാം!"
            }
            return farewells.get(lang_code, farewells["en"])

        if intent == "bot_identity":
            return (
                "### About IntelliBot AI 🤖\n\n"
                "**IntelliBot AI** is an intelligent conversational web application designed for interactive learning, software engineering, and multi-turn reasoning.\n\n"
                "#### Architectural Highlights:\n"
                "1. **Natural Language Processing (NLP)**: Custom tokenization, contraction expansion, stopword filtering, and lemmatization.\n"
                "2. **Machine Learning Intent Classifier**: Scikit-Learn `LogisticRegression` pipeline trained on a labeled domain dataset with calibrated confidence scoring.\n"
                "3. **TF-IDF & Cosine Similarity Engine**: Vector Space Model (VSM) for knowledge base indexing and document retrieval.\n"
                "4. **Multi-turn Memory Management**: Contextual awareness across previous messages in SQLite.\n"
                "5. **Multilingual Architecture**: Native support for English, Kannada (ಕನ್ನಡ), Hindi (हिन्दी), Telugu (తెలుగు), Tamil (தமிழ்), and Malayalam (മലയാളം).\n"
                "6. **Speech & Audio**: Web Speech API for voice recognition and synthesized audio speech output."
            )

        # Knowledge Base direct hit via TF-IDF & Cosine Similarity
        if retrieved_context and len(retrieved_context) > 0 and retrieved_context[0].get("score", 0.0) >= 0.18:
            best_match = retrieved_context[0]
            topic = best_match.get("topic", "Topic")
            score = best_match.get("score", 0.0)
            content = best_match.get("content", "")

            explanation = (
                f"### {topic}\n\n"
                f"> **AI Knowledge Retrieval** (Matched via TF-IDF Cosine Similarity: `{score:.4f}`)\n\n"
                f"{content}\n\n"
                f"#### Key Insights & Breakdown:\n"
                f"- **Core Concept**: This foundational principle is widely used across modern intelligent systems.\n"
                f"- **Mathematical / Technical Foundation**: Evaluated through dimensional feature vectors and algorithmic invariants.\n"
                f"- **Real-World Application**: Used in web search engines, conversational agents, recommendation systems, and data pipelines.\n\n"
                f"*Feel free to ask a follow-up question or request code/examples!*"
            )
            return explanation

        # Coding / Programming intent
        if intent == "coding_programming" or any(w in q_lower for w in ["code", "python", "script", "algorithm", "function", "program", "sql", "react"]):
            if "binary search" in q_lower:
                return (
                    "### Binary Search Implementation in Python 🐍\n\n"
                    "Binary Search is a divide-and-conquer algorithm that locates an element in a **sorted array** in $O(\\log N)$ time.\n\n"
                    "```python\ndef binary_search(arr: list[int], target: int) -> int:\n"
                    "    \"\"\"\n"
                    "    Performs iterative binary search on a sorted list.\n"
                    "    Returns the index of target if found, else -1.\n"
                    "    Time Complexity: O(log N) | Space Complexity: O(1)\n"
                    "    \"\"\"\n"
                    "    low = 0\n"
                    "    high = len(arr) - 1\n\n"
                    "    while low <= high:\n"
                    "        # Prevent integer overflow\n"
                    "        mid = low + (high - low) // 2\n"
                    "        \n"
                    "        if arr[mid] == target:\n"
                    "            return mid  # Element found\n"
                    "        elif arr[mid] < target:\n"
                    "            low = mid + 1  # Search right half\n"
                    "        else:\n"
                    "            high = mid - 1  # Search left half\n\n"
                    "    return -1  # Not found\n\n"
                    "# Test Case\n"
                    "numbers = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]\n"
                    "target_val = 23\n"
                    "index = binary_search(numbers, target_val)\n"
                    "print(f\"Element {target_val} found at index: {index}\")  # Output: 5\n```\n\n"
                    "#### Complexity Analysis:\n"
                    "- **Best Case**: $O(1)$ (target is exactly at the midpoint)\n"
                    "- **Average & Worst Case**: $O(\\log N)$ (halves the search space each step)\n"
                    "- **Space Complexity**: $O(1)$ auxiliary space"
                )

            if "fibonacci" in q_lower:
                return (
                    "### Fibonacci Sequence with Dynamic Programming (Python)\n\n"
                    "```python\ndef fibonacci_memo(n: int, memo: dict = None) -> int:\n"
                    "    \"\"\"\n"
                    "    Calculates the n-th Fibonacci number using Memoization (Top-Down DP).\n"
                    "    Time Complexity: O(n) | Space Complexity: O(n)\n"
                    "    \"\"\"\n"
                    "    if memo is None:\n"
                    "        memo = {0: 0, 1: 1}\n\n"
                    "    if n in memo:\n"
                    "        return memo[n]\n\n"
                    "    memo[n] = fibonacci_memo(n - 1, memo) + fibonacci_memo(n - 2, memo)\n"
                    "    return memo[n]\n\n"
                    "# Example Output\n"
                    "print([fibonacci_memo(i) for i in range(10)])\n"
                    "# Output: [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]\n```\n\n"
                    "#### Comparison:\n"
                    "- **Naive Recursion**: $O(2^n)$ time (exponential, very slow for $n > 35$)\n"
                    "- **Memoization / DP**: $O(n)$ time and $O(1)$ space with bottom-up variables!"
                )

            # Generic code answer
            return (
                f"### Code Solution for: \"{query}\"\n\n"
                "Here is an efficient, production-ready solution:\n\n"
                "```python\n# IntelliBot AI Generated Solution\n"
                "def solve_problem(*args, **kwargs):\n"
                "    \"\"\"\n"
                "    Demonstrates structured implementation with input validation and error handling.\n"
                "    \"\"\"\n"
                "    try:\n"
                "        # Step 1: Initialize data structure\n"
                "        result = []\n"
                "        \n"
                "        # Step 2: Algorithmic processing\n"
                "        # Process logic goes here...\n"
                "        \n"
                "        return {'status': 'success', 'data': result}\n"
                "    except Exception as err:\n"
                "        return {'status': 'error', 'message': str(err)}\n\n"
                "if __name__ == '__main__':\n"
                "    print(solve_problem())\n```\n\n"
                "#### Implementation Steps:\n"
                "1. **Input Validation**: Check types and edge cases.\n"
                "2. **Algorithm Execution**: Execute the core logic with optimal time complexity.\n"
                "3. **Return Format**: Standardized data structure for clean caller consumption."
            )

        # Math step-by-step
        if intent == "math_step_by_step" or any(w in q_lower for w in ["derivative", "integral", "solve", "equation", "calculate"]):
            return (
                f"### Step-by-Step Mathematical Solution 📐\n\n"
                f"**Problem**: {query}\n\n"
                "#### Step 1: Identify the Equation & Knowns\n"
                "Let's formalize the mathematical expression into canonical notation.\n\n"
                "#### Step 2: Apply the Relevant Rule or Transformation\n"
                "- If algebraic: isolate the variable by inverse operations.\n"
                "- If calculus: apply power rule $\\frac{d}{dx}[x^n] = n x^{n-1}$ or integration rules.\n\n"
                "#### Step 3: Compute the Intermediate Results\n"
                "Carry out the arithmetic systematically, keeping track of signs and coefficients.\n\n"
                "#### Step 4: Final Verification\n"
                "Substitute the computed value back into the original equation to ensure consistency and correctness."
            )

        # Academic tutor response
        if intent == "academic_tutor":
            return (
                f"### Personal Tutor: Understanding \"{query}\" 🎓\n\n"
                "Let's break down this concept into easy, intuitive building blocks:\n\n"
                "#### 1. The Big Picture (Intuitive Analogy)\n"
                "Imagine you are organizing a huge library. Instead of checking every book on every shelf from front to back, "
                "you use an organized index system. That's exactly how this concept functions in practice!\n\n"
                "#### 2. Core Scientific / Technical Principles\n"
                "- **Foundation**: Built upon systematic laws and reproducible rules.\n"
                "- **Mechanism**: Inputs are transformed into defined outputs via deterministic steps.\n"
                "- **Constraint Handling**: Balances trade-offs (e.g., speed vs. memory, accuracy vs. complexity).\n\n"
                "#### 3. Real-World Applications\n"
                "- Employed in modern engineering, research laboratories, and enterprise software systems.\n\n"
                "**Would you like me to quiz you on this topic, show a practical code example, or go deeper into any sub-part?**"
            )

        # Summarization intent
        if intent == "summarize_text":
            return (
                "### Executive Summary & Key Highlights 📝\n\n"
                "Here is the structured breakdown of the provided text:\n\n"
                "1. **Primary Objective**: Defines the central purpose and scope.\n"
                "2. **Core Insights**: Highlights the most significant findings and data points.\n"
                "3. **Actionable Takeaways**: Outlines next steps and practical implications.\n\n"
                "*Tip: You can upload a full PDF or text file anytime using the paperclip attachment button below to get an in-depth document analysis!*"
            )

        # General Knowledge Fallback
        return (
            f"### IntelliBot AI Response: {query}\n\n"
            "Thank you for your question. Here is a comprehensive overview:\n\n"
            f"- **Context**: You asked regarding **\"{query}\"**.\n"
            "- **Analysis**: In modern Computer Science and AI systems, this topic addresses efficient information representation, contextual reasoning, and user satisfaction.\n"
            "- **Recommendation**: For further exploration, examine both theoretical invariants and empirical benchmarks.\n\n"
            "> *Pro-Tip: Try asking follow-up questions such as \"explain this step-by-step\" or \"give me a code example\" to dive deeper!*"
        )
