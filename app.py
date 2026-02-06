import gradio as gr
from groq import Groq
import os

# 1. Configuration - Securely fetch from Hugging Face Secrets
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

# 2. Custom CSS
custom_css = """
body { background-color: #0f172a; }
.gradio-container { background-color: #0f172a !important; border: none !important; }
#title { text-align: center; color: #38bdf8; font-family: 'Inter', sans-serif; margin-bottom: 5px; }
#editor-box, #output-box { border: 2px solid #1e293b !important; border-radius: 12px !important; background: #1e293b !important; color: white !important; }
.ghost-btn { 
    background: linear-gradient(90deg, #38bdf8 0%, #818cf8 100%) !important; 
    border: none !important; color: white !important; font-weight: bold !important;
}
.secondary-btn { background: #334155 !important; color: white !important; border: none !important; }
footer { display: none !important; }
"""

# 3. JavaScript for Copy Functionality
copy_js = """
function(text) {
    navigator.clipboard.writeText(text).then(function() {
        alert("Copied to clipboard!");
    }, function(err) {
        console.error('Could not copy text: ', err);
    });
}
"""

def ghost_writer_logic(user_text, tone, creativity):
    if not GROQ_API_KEY:
        return "Error: API Key not found in environment variables."
    if not user_text.strip():
        return "Please write something first!"
    try:
        client = Groq(api_key=GROQ_API_KEY)
        system_prompt = f"You are a Ghost Writer. Complete the text in the same language and script used by the user. Tone: {tone}. Give ONLY the continuation without any introductory text."
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": system_prompt},
                      {"role": "user", "content": f"Continue this: {user_text}"}],
            temperature=creativity,
            max_tokens=400
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

# 4. Professional UI Layout
with gr.Blocks(css=custom_css, theme=gr.themes.Default(primary_hue="sky")) as demo:
    gr.Markdown("# ✍️ GHOST WRITER ", elem_id="title")
    gr.Markdown("<p style='text-align:center; color:#94a3b8;'>Multi-language Script Brainstormer</p>")
    
    with gr.Row():
        with gr.Column(scale=1):
            input_text = gr.Textbox(label="Your Script", placeholder="Write in English, Urdu, or Roman Urdu...", lines=15, elem_id="editor-box")
            with gr.Row():
                tone_dropdown = gr.Dropdown(choices=["Professional", "Poetic", "Storytelling", "Casual"], value="Casual", label="Tone")
                temp_slider = gr.Slider(0.1, 1.0, value=0.7, label="Creativity")
            submit_btn = gr.Button("GENERATE ✨", variant="primary", elem_classes="ghost-btn")

        with gr.Column(scale=1):
            output_text = gr.Textbox(label="Ghost Writer's Result", lines=15, interactive=False, elem_id="output-box")
            with gr.Row():
                copy_btn = gr.Button("📋 Copy Text", elem_classes="secondary-btn")
                clear_btn = gr.Button("🗑️ Clear All", elem_classes="secondary-btn")

    submit_btn.click(fn=ghost_writer_logic, inputs=[input_text, tone_dropdown, temp_slider], outputs=output_text)
    clear_btn.click(lambda: [None, None], None, [input_text, output_text])
    copy_btn.click(fn=None, inputs=[output_text], js=copy_js)

if __name__ == "__main__":
    demo.launch()