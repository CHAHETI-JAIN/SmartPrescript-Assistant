import os
import json
from flask import Flask, request, jsonify
from google import genai
from google.genai import types
from PIL import Image
import database
from pydantic import BaseModel

app = Flask(__name__)

# Make sure our database is ready to accept information
database.init_db()

# Set up the connection to Google's Gemini AI
client = genai.Client


# This tells the AI exactly what pieces of information we want back
class PrescriptionAnalysis(BaseModel):
    raw_ocr_text: str
    medicines: list[dict]
    plain_english_explanation: str

@app.route('/api/process-prescription', methods=['POST'])
def process_prescription():
    if 'image' not in request.files:
        return jsonify({"error": "No image file provided"}), 400
    
    file = request.files['image']
    
    try:
        # Open the image file safely
        image = Image.open(file.stream)
        
        # Give clear, simple directions to the AI
        prompt = (
            "Perform OCR on this prescription image to extract all text. "
            "Then, organize the medicines into a structured list containing their name, dosage, and frequency. "
            "Finally, translate any complex medical shorthand or jargon (like QD, PRN, PO, bid) "
            "into simple, clear, reassuring plain English directions that a patient can easily understand."
        )
        
        # Send the image and directions to the Gemini model
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[image, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=PrescriptionAnalysis,
            ),
        )
        
        # Read the AI's response
        result_data = json.loads(response.text)
        
        raw_text = result_data.get("raw_ocr_text", "")
        structured_json = json.dumps(result_data.get("medicines", []))
        plain_english = result_data.get("plain_english_explanation", "")
        
        # Save the result into our history vault
        database.save_prescription(raw_text, structured_json, plain_english)
        
        return jsonify({
            "status": "success",
            "medicines": result_data.get("medicines", []),
            "plain_english": plain_english
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    try:
        records = database.get_history()
        history_list = []
        for row in records:
            history_list.append({
                "timestamp": row[0],
                "medicines": json.loads(row[1]),
                "plain_english": row[2]
            })
        return jsonify(history_list), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)