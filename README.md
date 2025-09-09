CRM Project (Flask + React) - Demo
==================================

What you received:
- backend/: Flask app with routes for clients, sending SMS via Twilio, sending WhatsApp via Meta WhatsApp Cloud API, file upload, and webhook endpoint.
- frontend/: Minimal placeholder React app (static) with API helper.

How to set up (summary):
1. Backend:
   - cd backend
   - python -m venv venv
   - source venv/bin/activate   # Windows: venv\Scripts\activate
   - pip install -r requirements.txt
   - create a MySQL DB and update .env per backend/README.md
   - python app.py

2. Frontend (development):
   - This project contains a minimal frontend. For a full React dev experience, create-react-app or Vite is recommended.
   - Alternatively, serve frontend/src/index.html directly.

Notes:
- Replace Twilio and Meta credentials with your own in a .env file.
- For receiving WhatsApp messages, configure the webhook URL in your Meta App to /webhook/whatsapp.
- For production, serve frontend build from backend's static folder or use separate hosting.

If you'd like, I can expand the frontend into a full CRA/Vite app and wire up forms and lists.
