import json
import os
import difflib
from io import BytesIO
from flask import Flask, render_template, request, jsonify, send_file
from dotenv import load_dotenv
from bible_parser import BibleParser
from groq import Groq
from docx import Document 

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = None
if GROQ_API_KEY:
    try:
        client = Groq(api_key=GROQ_API_KEY)
    except Exception as e:
        print(f"❌ ERROR: {e}")

# --- HELPER FUNCTIONS ---
def generate_diff(original, corrected):
    matcher = difflib.SequenceMatcher(None, original.split(), corrected.split())
    result = []
    for opcode, a0, a1, b0, b1 in matcher.get_opcodes():
        if opcode == 'equal':
            result.append(" ".join(original.split()[a0:a1]))
        elif opcode == 'insert':
            result.append(f'<span class="text-green-400 font-bold bg-green-900/40 px-1 rounded">{" ".join(corrected.split()[b0:b1])}</span>')
        elif opcode == 'replace':
            result.append(f'<span class="text-cyan-400 font-bold bg-cyan-900/40 px-1 rounded border-b-2 border-cyan-500">{" ".join(corrected.split()[b0:b1])}</span>')
    return " ".join(result)

def call_ai(user_text, rules_config):
    if not client: return {"corrected_text": "API Key Missing", "applied_rules": ["ERROR"]}
    
    sys_msg = "You are a Scientific Compliance Editor. Rewrite text to be professional and strictly follow the rules. Return JSON: {'corrected_text': '...', 'applied_rules': ['ID']}"
    prompt = f"RULES: {json.dumps(rules_config)}\n\nUSER TEXT: {user_text}"
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": sys_msg}, {"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        data = json.loads(completion.choices[0].message.content)
        data['highlighted_html'] = generate_diff(user_text, data['corrected_text'])
        return data
    except Exception as e:
        return {"corrected_text": str(e), "applied_rules": ["API_ERROR"]}

# --- APP ROUTES ---
app = Flask(__name__)
CONFIG_FILE = 'active_rules.json'

@app.route('/')
def index(): return render_template('index.html')

@app.route('/upload_bible', methods=['POST'])
def upload_bible():
    file = request.files['file']
    config = BibleParser().parse_text(file.read().decode('utf-8'))
    with open(CONFIG_FILE, 'w') as f: json.dump(config, f)
    return jsonify({"status": "success", "rule_count": len(config['rules'])})

@app.route('/upload_bible_manual', methods=['POST'])
def upload_bible_manual():
    config = BibleParser().parse_text(request.json.get('content', ''))
    with open(CONFIG_FILE, 'w') as f: json.dump(config, f)
    return jsonify({"status": "success", "rule_count": len(config['rules'])})

@app.route('/get_active_rules', methods=['GET'])
def get_active_rules():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return jsonify(json.load(f))
        except:
            return jsonify({"rules": []})
    return jsonify({"rules": []})

@app.route('/process_text', methods=['POST'])
def process_text():
    if not os.path.exists(CONFIG_FILE): return jsonify({"error": "No rules loaded"}), 400
    with open(CONFIG_FILE, 'r') as f: rules = json.load(f)
    return jsonify(call_ai(request.json.get('text', ''), rules))

@app.route('/extract_text_from_file', methods=['POST'])
def extract_text_from_file():
    if 'file' not in request.files: return jsonify({"error": "No file"}), 400
    file = request.files['file']
    try:
        if file.filename.lower().endswith('.docx'):
            doc = Document(file)
            text = "\n".join([p.text for p in doc.paragraphs])
        else:
            text = file.read().decode('utf-8')
        return jsonify({"text": text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/download_report', methods=['POST'])
def download_report():
    data = request.json
    fmt, text, rules = data.get('format'), data.get('text'), data.get('rules', [])
    byte_io = BytesIO()

    if fmt == 'docx':
        doc = Document()
        doc.add_heading('Scientific Compliance Report', 0).alignment = 1
        doc.add_heading('Corrected Text', 1)
        doc.add_paragraph(text)
        doc.add_heading('Applied Protocols', 1)
        for r in rules: doc.add_paragraph(r, style='List Bullet')
        doc.save(byte_io)
        mime = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    else:
        content = f"REPORT\n\n[TEXT]\n{text}\n\n[RULES]\n" + "\n".join(f"- {r}" for r in rules)
        byte_io.write(content.encode('utf-8'))
        mime = 'text/plain'
        
    byte_io.seek(0)
    return send_file(byte_io, as_attachment=True, download_name=f'report.{fmt}', mimetype=mime)

if __name__ == '__main__':
    app.run(debug=True, port=5000)