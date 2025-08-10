# 🎯 AI Career Coach

</div>

---

## ✨ What it does

- 📄 **Smart PDF parsing** - Handles complex multi-column résumé layouts
- 🧠 **Intelligent Q&A** - Answers using your actual résumé content when relevant
- 🔒 **Privacy-focused** - Local embeddings by default, data stays on your machine
- 🎯 **Contextual responses** - Cites résumé snippets or falls back to best practices
- ⚡ **Fast setup** - Ready to run in minutes

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or newer
- OpenAI API key

### Installation

1. **Clone and install**
   ```bash
   git clone https://github.com/yourusername/ai-career-coach.git
   cd ai-career-coach
   pip install -r requirements.txt
   ```

2. **Set up environment**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your OpenAI API key:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   EMBEDDING_BACKEND=local   # or 'openai'
   OPENAI_CHAT_MODEL=gpt-4o-mini
   ```

3. **Run the app**
   ```bash
   python run.py
   ```
   
   Open: `http://127.0.0.1:5000`

## 💡 How to Use

### 1. Upload Your Résumé
Upload a PDF file and get an instant structured summary with preview.

### 2. Ask Questions
Try these examples:

**📝 Résumé Enhancement**
- "Summarize my resume into 4 bullets for a senior data engineer role"
- "Rewrite this bullet to be more impact-driven: 'Worked on data pipelines'"
- "Identify my top 5 quantified achievements"

**🎯 Job Targeting**
- "What 3 skills should I add for an AI Architect position?"
- "How can I better highlight my leadership experience?"

**💼 Interview Prep**
- "What are my strongest selling points?"
- "How should I explain my career transition?"

### 3. Get Smart Answers
- **From your résumé**: Citations from relevant sections when found
- **Best practices**: General career advice when résumé content isn't applicable

## ⚙️ Configuration

### Embedding Options
- **Local** (`EMBEDDING_BACKEND=local`) - Complete privacy, runs on your machine
- **OpenAI** (`EMBEDDING_BACKEND=openai`) - Faster processing via API

### Model Selection
- **Primary**: `gpt-4o-mini` (default)
- **Fallback**: `gpt-3.5-turbo`

## 🛡️ Privacy & Security

- **Local storage**: All résumés stored on your machine in `data/` folder
- **Minimal sharing**: Only relevant snippets sent to OpenAI for answers
- **No tracking**: Zero analytics or data collection

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Index not found" | Upload a résumé before asking questions |
| Messy text extraction | Export a cleaner PDF format |
| API key errors | Check `.env` file and restart app |
| Slow processing | Large résumés take longer to process |

## 📄 License

MIT License © 2025 - Free to use, modify, and share.


</div>

