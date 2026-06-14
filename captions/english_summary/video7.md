# Video7 — English Summary

# AI/ML Training Session Summary: Agentic AI, Python Projects, and Local LLMs

This training session focused on the practical applications of Artificial Intelligence, specifically emphasizing **Agentic AI**, Python-based automation, and the integration of **Local LLMs**. The primary objective of the session was to shift the students' focus from theoretical knowledge toward "problem solving" and "creative control." The instructor encouraged the development of real-world projects using powerful, free AI alternatives to eliminate cost barriers.

## 1. AI Context Engineering and Agentic Workflows

The session highlighted that in the current landscape, **Prompt Engineering** alone is insufficient; the importance of **Context Engineering** has grown significantly. The core premise is that the more precise and detailed the context provided to an AI model, the more accurate and relevant the output will be.

### AI Agents vs. Traditional AI
The instructor explained the fundamental difference between traditional AI (such as standard Chatbots) and **AI Agents**. While traditional AI primarily responds to queries, **AI Agents** are capable of self-decision making and executing multi-step tasks autonomously.

### Agentic Orchestration and 'Man-in-the-Loop'
This concept was illustrated using the analogy of a musical orchestra, where a Trigger Agent, a Decision Making Agent, and a Management Agent coordinate together.
- **Practical Example:** A workflow where a Telegram message acts as a trigger, which then retrieves data from a Google Sheet and concludes by sending an email.
- **Man-in-the-Loop:** The instructor emphasized that AI agents should not be 100% autonomous. A human (e.g., an HR Manager) must remain in the loop for final decision-making to correct AI hallucinations or errors in document verification.
- **Tools:** **n8n** was utilized for this orchestration, hosted locally via **Docker** to ensure data privacy.

## 2. Integration of Local LLMs (Local Large Language Models)

To address the limitations of cloud-based AI (such as ChatGPT and Gemini) regarding API costs and privacy, the benefits of **Local LLMs** were discussed:
- **Data Privacy and Cost:** Data remains on local hardware, eliminating monthly subscriptions and **API Costs**.
- **Offline Access:** These models function without internet connectivity, allowing developers to test "Edge Cases" without restrictions.

### Key Tools and Hardware Requirements:
1. **LM Studio:** Used for browsing and running various **Open Weights Models** (e.g., Llama, Gemma, Qwen).
2. **Ollama:** A lightweight backend tool that allows models to run via CLI. To connect this to **n8n** workflows, specific ports such as `http://host.docker.internal:11434` are used.
3. **Quantized Models:** Compressed models (such as the `.gguf` format) are used for systems with limited compute power.
   - **8GB RAM:** Suitable for smaller models (Gemma 2B, Llama 3.2 1B/3B).
   - **16GB+ RAM:** Required for larger models (Qwen 14B/32B).

## 3. Practical Python Projects and Automation

The integration of AI and Python was demonstrated through two primary projects:

- **Telegram Image Scheduler:** A GUI-based tool that sends selected image files to a Telegram channel at specified time intervals. For security, the instructor advised storing **API Keys** and **Bot Tokens** in a `.env` file.
- **Desktop File Organizer:** A tool that organizes files based on their extensions using the `shutil` and `os` libraries. The concept of a **Dry Run** feature was introduced here, allowing users to see where files will be moved before the actual execution.

## 4. AI-Powered Website and App Development

The session discussed the process of building modern applications without extensive deep-coding knowledge:
- **Lovable.dev:** An AI website builder where sites can be created via prompts. The instructor recommended writing a detailed **SRS (Software Requirement Specification)** and using **Mermaid Diagrams** (via Mermaid.live) to plan the application structure.
- **Alternative Tools:** Mention was made of AI Studio, Replit, and Bolt.new.
- **Development Workflow:** The use of **Codex**, **GitHub Copilot**, and **Claude** for code generation, combined with **VS Code** and **GitHub** for version control, was deemed essential.
- **Deployment:** For making local projects public, free platforms such as **Vercel**, **Netlify**, **Railway**, and **Cloudflare** were suggested.

## 5. Advanced Concepts and Additional Resources

- **Thinking Models:** The instructor explained the difference between models that provide immediate answers and "Thinking" models, which solve problems by breaking them down step-by-step.
- **Real-time Dashboard:** A demo was provided showing how Google Sheets data can be analyzed via AI and converted into an interactive web dashboard and PDF report using **Webhooks**.
- **Resources:** Students were encouraged to follow experts on Twitter (X) and use `FutureTools.io` to stay updated on the latest AI trends.

The session concluded that Local Hosting is the safest and most cost-effective way to experiment, urging students to develop custom tools tailored to their own specific use cases.
