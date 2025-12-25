import gradio as gr
import os
import requests

# Load GROQ API key
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.1-8b-instant"

# Simple Design Categories
DESIGN_CATEGORIES = {
    "Creative": "You are a creative design assistant providing inspiration and ideas.",
    "Branding": "You provide expert branding guidance and color/font suggestions.",
    "UI/UX": "You give UI/UX feedback, layout suggestions, and usability tips.",
    "Typography": "You advise on fonts, hierarchy, and readable typography.",
    "General": "You answer general design questions with practical advice."
}

# Query function
def query_groq(message, chat_history, category_list):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    selected_category = category_list[0] if category_list else "General"
    system_prompt = DESIGN_CATEGORIES.get(selected_category, DESIGN_CATEGORIES["General"])
    
    messages = [{"role": "system", "content": system_prompt}]
    
    for user, bot in chat_history:
        messages.append({"role": "user", "content": user})
        messages.append({"role": "assistant", "content": bot})
    
    messages.append({"role": "user", "content": message})
    
    try:
        response = requests.post(GROQ_API_URL, headers=headers, json={
            "model": MODEL_NAME,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1000
        })
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        else:
            return f"Error {response.status_code}: {response.text}"
    except Exception as e:
        return f"Connection error: {str(e)}"

def respond_and_update(message, chat_history, category_list):
    if not message.strip():
        return "", chat_history
    bot_reply = query_groq(message, chat_history, category_list)
    chat_history.append((message, bot_reply))
    return "", chat_history

def clear_and_update():
    return "", []

# Dark Yellow / Amber Design Studio CSS
# Minimalist Gray & Dark Yellow CSS
custom_css = """
/* Global Container & Background */
.gradio-container {
    background: linear-gradient(135deg, #121212 0%, #1a1a1a 50%, #1e1e1e 100%) !important;
    min-height: 100vh !important;
    margin: 0 !important;
}

/* Sidebar with glass effect */
.sidebar {
    background: rgba(20, 20, 20, 0.8) !important;
    backdrop-filter: blur(12px);
    border-right: 1px solid #333 !important;
    padding: 25px !important;
}

/* Titles - Keeping Yellow for contrast */
h1 { 
    color: #ffcc00 !important; 
    text-shadow: 0px 2px 4px rgba(0,0,0,0.5);
}
h3 { color: #888 !important; text-transform: uppercase; letter-spacing: 1.5px; }

/* Chatbot Messages */
.message-wrap .message {
    border-radius: 12px !important;
    padding: 14px 18px !important;
    font-size: 15px !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.4) !important;
}

/* User Chat Bubble - Changed to Gray */
.message-wrap .user {
    background: #444444 !important; /* Professional Gray */
    color: #ffffff !important;
    border-bottom-right-radius: 2px !important;
    font-weight: 400;
}

/* Bot Chat Bubble */
.message-wrap .bot {
    background: #262626 !important; /* Darker Gray/Black */
    color: #e0e0e0 !important;
    border-bottom-left-radius: 2px !important;
    border: 1px solid #333 !important;
}

/* Input Fields */
.gradio-textbox input, .gradio-textbox textarea {
    background: #1e1e1e !important;
    border: 1px solid #333 !important;
    color: white !important;
    border-radius: 8px !important;
}

.gradio-textbox input:focus {
    border-color: #ffcc00 !important;
    box-shadow: 0 0 0 2px rgba(255, 204, 0, 0.1) !important;
}

/* Buttons - Keeping Yellow for Call-to-Action */
.gradio-button.primary, .gradio-button.lg {
    background: #ffcc00 !important;
    color: #000 !important;
    border: none !important;
    font-weight: bold !important;
}

.gradio-button:hover {
    background: #e6b800 !important;
    transform: translateY(-1px) !important;
}

/* Checkbox Styling */
.gradio-checkbox-group label {
    background: #262626 !important;
    border: 1px solid #333 !important;
    color: #bbb !important;
}

.gradio-checkbox-group label.selected {
    background: #ffcc00 !important;
    color: #000 !important;
    border-color: #ffcc00 !important;
}

/* Custom Scrollbar */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-thumb { background: #444; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #ffcc00; }
"""

# Build Gradio interface
with gr.Blocks(title="Akmal's Design Chat", css=custom_css) as demo:
    with gr.Row():
        # Sidebar
        with gr.Column(scale=1, elem_classes="sidebar"):
            gr.Markdown("# ARTHISAN AI!")
            gr.Markdown("### Categories")
            category = gr.CheckboxGroup(
                choices=list(DESIGN_CATEGORIES.keys()),
                value=["General"],
                interactive=True,
                show_label=False
            )
        # Chat Area
        with gr.Column(scale=2.5, elem_classes="chat-container"):
            gr.Markdown("# WELCOME!")
            gr.Markdown("Ask any design question and select a category.")
            chatbot = gr.Chatbot(label="ArtisanAI ChatBot", show_label=False)
            with gr.Row(elem_classes="input-row"):
                msg = gr.Textbox(placeholder="Type your question here...", scale=5, show_label=False, lines=1)
                send_btn = gr.Button("Send", scale=1, size="lg", elem_classes="send-btn")
                clear = gr.Button("Clear", scale=1, size="lg")
    state = gr.State([])
    msg.submit(respond_and_update, [msg, state, category], [msg, chatbot])
    send_btn.click(respond_and_update, [msg, state, category], [msg, chatbot])
    clear.click(clear_and_update, None, [chatbot, state])

if __name__ == "__main__":
    demo.launch()
