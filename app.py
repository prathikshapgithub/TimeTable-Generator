import os
import tempfile
import time
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Import MySQL connection
from mysql_connection import get_db_connection
from timetable_generator import load_input_to_database, TimetableGenerator

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

# Enable CORS for specific frontend origin
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:5173"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    print("🚀 STEP 1: Data received - Excel upload")
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only Excel files (.xlsx, .xls) are allowed'}), 400
        
        print(f"📁 DEBUG: Processing file: {file.filename}")
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, filename)
        
        # Remove existing file if it exists
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        file.save(temp_path)
        
        print(f"🔍 STEP 2: Loading Excel file: {temp_path}")
        
        # Load Excel data to MySQL database
        load_input_to_database(temp_path, 'timetable.db')
        print(f"✅ STEP 2: Data saved to MySQL database")
        
        # Generate timetable using database data
        print(f"🔍 STEP 3: Starting timetable generation from MySQL database")
        conn = get_db_connection()
        generator = TimetableGenerator(conn)
        success = generator.generate()
        
        print(f"🔍 STEP 4: Generation result: {success}")
        
        if success:
            print(f"✅ STEP 5: Timetable generated and saved to database")
            return jsonify({
                'message': 'Timetable generated successfully',
                'status': 'success',
                'data_saved': True
            })
        else:
            print(f"❌ FAILED: Timetable generation failed - no valid solution")
            return jsonify({
                'error': 'Failed to generate timetable - no valid solution exists',
                'status': 'failed'
            }), 400
                
    except Exception as e:
        print(f"❌ DEBUG: Processing error: {e}")
        import traceback
        print(f"❌ DEBUG: Full traceback: {traceback.format_exc()}")
        return jsonify({'error': f'Processing error: {str(e)}'}), 500
    finally:
        # Clean up temp file
        try:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
                print(f"🧹 DEBUG: Cleaned up temp file: {temp_path}")
        except Exception as cleanup_error:
            print(f"⚠️ DEBUG: Cleanup error: {cleanup_error}")

@app.route('/api/generate-from-form', methods=['POST'])
def generate_from_form():
    print("🚀 STEP 1: Data received - Form submission")
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data received'}), 400
            
        print(f"🔍 DEBUG: Form data received:")
        print(f"Subject-Class Map: {len(data.get('subject_class_map', []))} items")
        print(f"Teacher-Subject Map: {len(data.get('teacher_subject', []))} items") 
        print(f"Days Config: {len(data.get('days_config', []))} items")
        
        # Validate required sections
        required_sections = ['subject_class_map', 'teacher_subject', 'days_config']
        for section in required_sections:
            if section not in data or not data[section]:
                print(f"❌ DEBUG: Missing section: {section}")
                return jsonify({'error': f'Missing required section: {section}'}), 400
        
        # Debug log days config
        print("Days Config Data:", data['days_config'])
        
        # Auto-calculate periods_per_day if missing (MANDATORY SAFETY FIX)
        for day in data['days_config']:
            if 'periods_per_day' not in day:
                # Auto-calculate fallback: simple calculation based on time difference
                start_time = day.get('start_time', '09:00')
                end_time = day.get('end_time', '16:00')
                
                # Simple fallback: calculate hours between start and end
                try:
                    start_h, start_m = map(int, start_time.split(':'))
                    end_h, end_m = map(int, end_time.split(':'))
                    total_hours = (end_h * 60 + end_m) - (start_h * 60 + start_m)
                    day['periods_per_day'] = max(1, total_hours // 60)  # Minimum 1 period
                    print(f"🔧 AUTO-CALC: periods_per_day = {day['periods_per_day']} for {day.get('day_name', 'Unknown day')}")
                except:
                    # Fallback to 7 periods if calculation fails
                    day['periods_per_day'] = 7
                    print(f"🔧 FALLBACK: periods_per_day = 7 for {day.get('day_name', 'Unknown day')}")
        
        # Convert JSON to pandas DataFrames (mimic Excel structure)
        import pandas as pd
        df_subject_class = pd.DataFrame(data['subject_class_map'])
        df_teacher_subject = pd.DataFrame(data['teacher_subject'])
        df_days_config = pd.DataFrame(data['days_config'])
        
        # Ensure DataFrame has periods_per_day column
        assert 'periods_per_day' in df_days_config.columns, "periods_per_day column must exist in days_config"
        print(f"✅ DEBUG: days_config DataFrame has periods_per_day column")
        
        print(f"🔍 DEBUG: Creating DataFrames...")
        print(f"Subject-Class DataFrame shape: {df_subject_class.shape}")
        print(f"Teacher-Subject DataFrame shape: {df_teacher_subject.shape}")
        print(f"Days Config DataFrame shape: {df_days_config.shape}")
        
        # Save to MySQL database using existing function
        temp_dir = tempfile.gettempdir()
        temp_excel_path = os.path.join(temp_dir, 'temp_form_data.xlsx')
        
        # Create temporary Excel file
        with pd.ExcelWriter(temp_excel_path, engine='openpyxl') as writer:
            df_subject_class.to_excel(writer, sheet_name='subject_class_map', index=False)
            df_teacher_subject.to_excel(writer, sheet_name='teacher_subject', index=False)
            df_days_config.to_excel(writer, sheet_name='days_config', index=False)
        
        print(f"🔍 STEP 2: Loading form data from temporary Excel: {temp_excel_path}")
        load_input_to_database(temp_excel_path, 'timetable.db')
        print(f"✅ STEP 2: Data saved to MySQL database")
        
        # Generate timetable using database data
        print(f"🔍 STEP 3: Starting timetable generation from MySQL database")
        conn = get_db_connection()
        generator = TimetableGenerator(conn)
        success = generator.generate()
        
        print(f"🔍 STEP 4: Generation result: {success}")
        
        if success:
            print(f"✅ STEP 5: Timetable generated and saved to database")
            return jsonify({
                'message': 'Timetable generated successfully from form data',
                'status': 'success'
            })
        else:
            print(f"❌ FAILED: Timetable generation failed - no valid solution")
            return jsonify({
                'error': 'Failed to generate timetable - no valid solution exists',
                'status': 'failed'
            }), 400
                
    except Exception as e:
        print(f"❌ DEBUG: Processing error: {e}")
        import traceback
        print(f"❌ DEBUG: Full traceback: {traceback.format_exc()}")
        return jsonify({'error': f'Processing error: {str(e)}'}), 500
    finally:
        # Clean up temp file with delay to prevent file lock
        try:
            time.sleep(1)  # Wait for file handles to close
            if os.path.exists(temp_excel_path):
                os.unlink(temp_excel_path)
                print(f"🧹 DEBUG: Cleaned up temp form file: {temp_excel_path}")
        except Exception as cleanup_error:
            print(f"⚠️ DEBUG: Cleanup error: {cleanup_error}")

@app.route('/api/classes')
def get_classes():
    print("🔍 STEP 6: Fetching classes from database")
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT class_id, class_name FROM classes ORDER BY class_id")
        data = cursor.fetchall()
        conn.close()
        print(f"🔍 DEBUG: Found {len(data)} classes in database")
        print(f"🔍 STEP 6: API returning data")
        return jsonify(data)
    except Exception as e:
        print(f"❌ DEBUG: Error fetching classes: {e}")
        conn.close()
        return jsonify({'error': 'Failed to fetch classes'}), 500

@app.route('/api/timetable/<class_name>')
def get_timetable_by_name(class_name):
    print(f"🔍 STEP 6: Fetching timetable for class: {class_name}")
    conn = get_db_connection()
    try:
        # DEBUG: Show available classes
        debug_cursor = conn.cursor(dictionary=True)
        debug_cursor.execute("SELECT class_id, class_name FROM classes")
        all_classes = debug_cursor.fetchall()
        print(f"📋 DEBUG: Available classes: {[(c['class_id'], c['class_name']) for c in all_classes]}")
        
        # Normalize class name (URL decode first)
        import urllib.parse
        decoded_class_name = urllib.parse.unquote(class_name)
        normalized_class_name = decoded_class_name.strip().lower()
        print(f"🔍 DEBUG: Decoded class name: {decoded_class_name}")
        print(f"🔍 DEBUG: Normalized class name (lower+trim): {normalized_class_name}")
        
        # Get class_id from class_name (case-insensitive with TRIM)
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            'SELECT class_id, class_name FROM classes WHERE LOWER(TRIM(class_name)) = LOWER(TRIM(%s))',
            (decoded_class_name,)
        )
        class_row = cursor.fetchone()
        if not class_row:
            conn.close()
            print(f"❌ DEBUG: Class not found: '{class_name}' (decoded: '{decoded_class_name}')")
            print(f"❌ DEBUG: Available class names: {[c['class_name'] for c in all_classes]}")
            return jsonify({
                'error': 'Class not found',
                'requested_class': class_name,
                'decoded_class': decoded_class_name,
                'available_classes': [c['class_name'] for c in all_classes]
            }), 404
        
        class_id = class_row['class_id']
        print(f"🔍 DEBUG: Found class {class_name} with ID {class_id}")
        
        query = """
        SELECT d.day_name, ts.start_time, ts.end_time, ts.is_break, s.subject_name, t.name
        FROM days d
        CROSS JOIN time_slots ts ON ts.slot_id = ts.slot_id
        LEFT JOIN timetable tt ON tt.day_id = d.day_id AND tt.slot_id = ts.slot_id AND tt.class_id = %s
        LEFT JOIN subjects s ON tt.subject_id = s.subject_id
        LEFT JOIN teachers t ON tt.teacher_id = t.teacher_id
        ORDER BY d.day_id, ts.start_time
        """
        cursor.execute(query, (class_id,))
        rows = cursor.fetchall()
        conn.close()
        
        timetable = {}
        for row in rows:
            day = row['day_name']
            slot = f"{row['start_time']}-{row['end_time']}"
            if row['is_break']:
                subject_teacher = 'BREAK'
            else:
                subject = row['subject_name'] or ''
                teacher = row['name'] or ''
                subject_teacher = f"{subject} ({teacher})" if subject and teacher else ''
            
            if day not in timetable:
                timetable[day] = {}
            timetable[day][slot] = subject_teacher
        
        print(f"🔍 DEBUG: Returning timetable for class {class_name} with {len(timetable)} entries")
        print(f"🔍 STEP 6: API returning data")
        return jsonify(timetable)
        
    except Exception as e:
        print(f"❌ DEBUG: Error fetching timetable: {e}")
        conn.close()
        return jsonify({'error': 'Failed to fetch timetable'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    print("🔍 DEBUG: Received login request")
    conn = None
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'No data received'}), 400
            
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password required'}), 400
        
        conn = get_db_connection()
        print(f"🔍 DEBUG: Using MySQL connection for login")
        
        # Check user credentials
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id, email, name, role FROM users WHERE email = %s AND password = %s", (email, password))
        user = cursor.fetchone()
        
        if user:
            # Update last login
            cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE user_id = %s", (user['user_id'],))
            conn.commit()
            
            # Remove password from response
            user_data = {
                'user_id': user['user_id'],
                'email': user['email'],
                'name': user['name'],
                'role': user['role']
            }
            
            print(f"✅ User logged in: {email}")
            return jsonify({
                'success': True, 
                'user': user_data,
                'message': 'Login successful'
            })
        else:
            print(f"❌ Login failed: {email}")
            return jsonify({
                'success': False, 
                'message': 'Invalid email or password'
            }), 401
            
    except Exception as e:
        print(f"❌ DEBUG: Login error: {e}")
        return jsonify({
            'success': False, 
            'message': f'Server error: {str(e)}'
        }), 500
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    print("🚀 Starting Flask server...")
    print("📊 Database: MySQL - college_timetable")
    print("🌐 Frontend URL: http://localhost:5173")
    print("🔧 Backend URL: http://localhost:5000")
    print("✅ Server ready for connections!")
    app.run(host='127.0.0.1', port=5000, debug=True)
