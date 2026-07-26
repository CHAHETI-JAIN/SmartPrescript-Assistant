import streamlit as st
import requests

# This tells our frontend where to find the backend server you just started
FLASK_API_URL = "http://127.0.0.1:5000/api"

# Set up the page layout and title
st.set_page_config(page_title="SmartPrescript Assistant", page_icon="🏥", layout="wide")

st.title("🏥 SmartPrescript Assistant")
st.subheader("Clear Medical Insights from Unstructured Prescriptions")

# Create two columns on the screen (left for upload, right for results)
left_col, right_col = st.columns([1, 1])

with left_col:
    st.markdown("### 📸 Upload Prescription Image")
    uploaded_file = st.file_uploader(
        "Choose a clear image of your handwritten or printed prescription...", 
        type=["jpg", "jpeg", "png"]
    )
    
    if uploaded_file is not None:
        st.image(uploaded_file, caption="Uploaded Document Asset", use_container_width=True)
        
        if st.button("🚀 Process & Translate Prescription", type="primary"):
            with st.spinner("Gemini AI is reading and translating medical terms..."):
                files = {"image": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                try:
                    # Send the image to our Flask backend
                    response = requests.post(f"{FLASK_API_URL}/process-prescription", files=files)
                    
                    if response.status_code == 200:
                        st.success("Analysis Complete!")
                        data = response.json()
                        
                        # Save the results temporarily to show on the right side
                        st.session_state['current_medicines'] = data.get('medicines', [])
                        st.session_state['current_explanation'] = data.get('plain_english', '')
                    else:
                        st.error("Error from server. Make sure your image is clear.")
                except Exception as e:
                    st.error(f"Could not connect to backend server. Is your Flask terminal still running?")

with right_col:
    st.markdown("### 📋 Plain-English Translation")
    
    if 'current_explanation' in st.session_state:
        # Show the structured table of medicines
        st.markdown("#### 🔬 Extracted Regimen Data")
        st.table(st.session_state['current_medicines'])
        
        # Show the clear, simple explanation
        st.markdown("#### 🗣️ Patient Guidance Breakdown")
        st.info(st.session_state['current_explanation'])
    else:
        st.write("Upload and process an image on the left to see the breakdown here.")

st.markdown("---")
st.markdown("### 📜 Historic Patient Prescription Logs")

# A button to fetch past records from our SQLite database
if st.button("🔄 Refresh History Log"):
    try:
        history_response = requests.get(f"{FLASK_API_URL}/history")
        if history_response.status_code == 200:
            history_data = history_response.json()
            
            if not history_data:
                st.info("No logs present yet.")
            
            for index, item in enumerate(history_data):
                with st.expander(f"Record from: {item['timestamp']}"):
                    st.markdown("**Patient Guidance Summary:**")
                    st.write(item['plain_english'])
                    st.markdown("**Structured Regimen Details:**")
                    st.table(item['medicines'])
        else:
            st.error("Failed to load history metrics.")
    except Exception as e:
        st.error("Backend offline. Cannot fetch history.")