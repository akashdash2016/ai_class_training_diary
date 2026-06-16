# Video18 — Hindi Summary

यह सत्र मुख्य रूप से **Prompt Engineering** और **Context Engineering** के गहन विश्लेषण और उनके व्यावहारिक अनुप्रयोगों पर केंद्रित था। प्रशिक्षक ने यह समझाने का प्रयास किया कि कैसे सही निर्देशों और संदर्भ (Context) के माध्यम से AI मॉडल से सटीक और उच्च गुणवत्ता वाले परिणाम प्राप्त किए जा सकते हैं।

### 1. Prompt Engineering (प्रॉम्प्ट इंजीनियरिंग)
Prompt Engineering का अर्थ है AI मॉडल के लिए प्रभावी निर्देश लिखना ताकि वांछित परिणाम प्राप्त हो सकें। सत्र में 'Poor Prompt' (जैसे: "Write about Python") और 'Better Prompt' (विशिष्ट आवश्यकताओं, ऑडियंस और लंबाई के साथ) के बीच अंतर को स्पष्ट किया गया।

**Prompt Engineering के विभिन्न स्तर:**
*   **Level 1: Direct Instruction:** सरल और सीधे निर्देश देना (जैसे: "Summarize this article")।
*   **Level 2: Role Prompting:** AI को एक विशिष्ट भूमिका सौंपना (जैसे: "Act as a Senior Data Engineer")। इससे AI के उत्तर देने का लहजा और गहराई बदल जाती है।
*   **Level 3: Output Formatting:** उत्तर के प्रारूप को निर्धारित करना, जैसे कि जानकारी को **Tabular Format** में मांगना।
*   **Level 4: Few-Shot Prompting:** AI को कुछ उदाहरण (Input-Output pairs) देना ताकि वह पैटर्न को समझकर उत्तर दे सके।
*   **Level 5: Chain of Thought (Reasoning):** AI को "Step-by-Step" सोचने के लिए प्रेरित करना, जिससे जटिल गणितीय या तार्किक समस्याओं के समाधान में सटीकता आती है।

**Structured Prompt Template:** एक प्रभावी प्रॉम्प्ट के लिए **Role $\rightarrow$ Task $\rightarrow$ Audience $\rightarrow$ Format $\rightarrow$ Length** के ढांचे का पालन करने की सलाह दी गई।

### 2. JSON Prompting (जेसन प्रॉम्प्टिंग)
प्रशिक्षक ने बताया कि जब हम प्रोग्रामेटिक दृष्टिकोण या AI Agents के साथ काम करते हैं, तो साधारण टेक्स्ट के बजाय **JSON (JavaScript Object Notation)** प्रारूप में प्रॉम्प्ट देना अधिक प्रभावी होता है। 
*   **लाभ:** यह आउटपुट में निरंतरता (Consistency) लाता है और AI के लिए निर्देशों को ब्रेकडाउन करना आसान बनाता है।
*   **उपयोग:** इसका उपयोग विशेष रूप से वीडियो जनरेशन (जैसे Google Veo) में किया जाता है, जहाँ कैमरा एंगल, लाइटिंग और टाइमिंग को सटीक रूप से नियंत्रित करना होता है।

### 3. Context Engineering और RAG
Context Engineering का अर्थ है AI को वह सभी आवश्यक बैकग्राउंड जानकारी, इतिहास और डेटा प्रदान करना जो उसे सटीक उत्तर देने के लिए चाहिए।

**RAG (Retrieval Augmented Generation):**
RAG कॉन्टेक्स्ट इंजीनियरिंग का एक उन्नत रूप है। इसका कार्यप्रवाह (Workflow) इस प्रकार है:
`User Query` $\rightarrow$ `Vector Database Search` $\rightarrow$ `Relevant Documents Retrieval` $\rightarrow$ `LLM Processing` $\rightarrow$ `Final Answer`।
RAG के माध्यम से AI को कंपनी के निजी डेटा या विशिष्ट दस्तावेजों तक पहुंच दी जाती है, जिससे वह 'Hallucinations' (गलत जानकारी देना) को कम करता है और सटीक उत्तर देता है।

**Agentic AI और Multi-Agent Systems:**
भविष्य 'Agents' का है। एक **Orchestrator Agent** (पैरेंट एजेंट) कई चाइल्ड एजेंट्स (जैसे: Email Agent, Calendar Agent, Content Agent) को नियंत्रित करता है, जो मिलकर एक जटिल कार्य को पूरा करते हैं।

### 4. व्यावहारिक उदाहरण और प्रोजेक्ट्स
सत्र में दो प्रमुख व्यावहारिक उदाहरणों के माध्यम से अवधारणाओं को समझाया गया:

*   **PDF Merger App:** प्रशिक्षक ने दिखाया कि कैसे एक रिफाइंड प्रॉम्प्ट और **JSON Prompting** का उपयोग करके **VS Code** और **Codex** की मदद से मात्र कुछ मिनटों में एक पूर्ण कार्यात्मक Python ऐप बनाया जा सकता है, जिसमें GUI (Tkinter) और PDF ऑपरेशन शामिल थे।
*   **AI Training Diary Project:** यह एक जटिल पाइपलाइन थी जहाँ रॉ वीडियो ट्रांसक्रिप्ट्स (SRT files) को प्रोसेस किया गया। 
    *   **प्रक्रिया:** `Raw SRT` $\rightarrow$ `Cleaning (Regex)` $\rightarrow$ `Hindi Summarization` $\rightarrow$ `English Translation` $\rightarrow$ `Final Training Diary`।
    *   इसमें **Ollama** और **Cloud Models** (जैसे Gemma 4 31B) का उपयोग किया गया ताकि स्थानीय सिस्टम के संसाधनों (GPU/CPU) पर बोझ कम हो और गति बढ़े।

### 5. तकनीकी उपकरण और टिप्स
*   **Cloud Code:** VS Code में क्लाउड मॉडल्स को एकीकृत करने के लिए इसका उपयोग किया गया।
*   **Ollama:** स्थानीय स्तर पर LLMs को चलाने और क्लाउड मॉडल्स के साथ प्रयोग करने के लिए।
*   **टिप:** यदि आप बहुत अधिक डेटा प्रोसेस कर रहे हैं, तो सीधे अनुवाद करने के बजाय पहले समरी (Summary) बनाएं और फिर उसका अनुवाद करें, इससे **Tokens** की बचत होती है।
