import tempfile
import os
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save file temporarily
        filename = file.filename
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, filename)
        
        # Remove existing file if it exists
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        file.save(temp_path)
        
        # Simple success response
        return jsonify({
            'message': 'File uploaded successfully',
            'status': 'success'
        })
        
    except Exception as e:
        return jsonify({'error': f'Processing error: {str(e)}'}), 400
        finally:
            # Clean up temp file
            try:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            except Exception:
                pass

if __name__ == '__main__':
    app.run(debug=True)
