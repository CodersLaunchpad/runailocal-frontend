# app.py - Simple Editor Proof of Concept
from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def editor():
    # return render_template('editor.html') # This page doesn't exist
    # return render_template('editor_tinymce.html') # this was open source is no longer open source
    return render_template('editor_quill.html') # this is the the best option
    # return render_template('editor_ckeditor5.html') # this doesnt have code blocks

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'location': ''})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'location': ''})
    
    if file and allowed_file(file.filename):
        filename = file.filename
        # Simple timestamp-based unique filename
        import time
        filename = f"{int(time.time())}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        return jsonify({'location': f'/static/uploads/{filename}'})
    
    return jsonify({'location': ''})

if __name__ == '__main__':
    app.run(debug=True, port=5050)