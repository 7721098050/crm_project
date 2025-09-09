Flask backend for CRM
---------------------

Setup:
1. Create a virtualenv: python -m venv venv
2. Activate and install: pip install -r requirements.txt
3. Create a MySQL database (e.g. crm_db) and set env vars in a .env file:
   MYSQL_USER=youruser
   MYSQL_PASSWORD=yourpass
   MYSQL_HOST=localhost
   MYSQL_DB=crm_db
   TWILIO_ACCOUNT_SID=
   TWILIO_AUTH_TOKEN=
   TWILIO_FROM_NUMBER=
   META_WHATSAPP_TOKEN=
   META_WHATSAPP_PHONE_NUMBER_ID=
4. Run: python app.py
