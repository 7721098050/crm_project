from flask import Flask, request, jsonify, send_from_directory
from config import SQLALCHEMY_DATABASE_URI, SQLALCHEMY_TRACK_MODIFICATIONS, TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER, META_WHATSAPP_TOKEN, META_WHATSAPP_PHONE_NUMBER_ID
from models import db, Client, Message
import os, requests
from twilio.rest import Client as TwilioClient

def create_app():
    app = Flask(__name__, static_folder='../frontend/build', static_url_path='/')
    app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = SQLALCHEMY_TRACK_MODIFICATIONS
    db.init_app(app)

    @app.route('/api/clients', methods=['POST'])
    def add_client():
        data = request.json
        c = Client(name=data.get('name'), phone=data.get('phone'), email=data.get('email'), notes=data.get('notes'))
        db.session.add(c); db.session.commit()
        return jsonify(c.to_dict()), 201

    @app.route('/api/clients', methods=['GET'])
    def list_clients():
        clients = Client.query.order_by(Client.created_at.desc()).all()
        return jsonify([c.to_dict() for c in clients])

    @app.route('/api/send_sms', methods=['POST'])
    def send_sms():
        data = request.json
        to = data.get('to')
        body = data.get('body')
        if not (TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and TWILIO_FROM_NUMBER):
            return jsonify({'error': 'Twilio keys not configured'}), 400
        tw = TwilioClient(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        msg = tw.messages.create(body=body, from_=TWILIO_FROM_NUMBER, to=to)
        # Save to DB
        m = Message(client_id=data.get('client_id'), direction='out', channel='sms', body=body)
        db.session.add(m); db.session.commit()
        return jsonify({'sid': msg.sid})

    @app.route('/api/send_whatsapp', methods=['POST'])
    def send_whatsapp():
        data = request.json
        to = data.get('to')  # international format: 15551234567
        body = data.get('body')
        media_url = data.get('media_url')
        if not (META_WHATSAPP_TOKEN and META_WHATSAPP_PHONE_NUMBER_ID):
            return jsonify({'error': 'Meta WhatsApp token not configured'}), 400
        url = f"https://graph.facebook.com/v17.0/{META_WHATSAPP_PHONE_NUMBER_ID}/messages"
        headers = {'Authorization': f'Bearer {META_WHATSAPP_TOKEN}', 'Content-Type': 'application/json'}
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": body}
        }
        if media_url:
            payload['type'] = 'image'
            payload['image'] = {'link': media_url}
        r = requests.post(url, headers=headers, json=payload)
        # Save to DB
        m = Message(client_id=data.get('client_id'), direction='out', channel='whatsapp', body=body, media_url=media_url)
        db.session.add(m); db.session.commit()
        return jsonify(r.json()), r.status_code

    @app.route('/api/upload_document', methods=['POST'])
    def upload_document():
        # Accept file and upload to a public hosting (for demo we just save locally and return a path)
        f = request.files.get('file')
        if not f:
            return jsonify({'error':'no file'}), 400
        save_path = os.path.join('uploads', f.filename)
        os.makedirs('uploads', exist_ok=True)
        f.save(save_path)
        # In production upload to S3 or similar and return public URL
        public_url = request.url_root.rstrip('/') + '/uploads/' + f.filename
        return jsonify({'url': public_url})

    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory('uploads', filename)

    # Webhook endpoint for receiving incoming WhatsApp messages (configure in Meta app)
    @app.route('/webhook/whatsapp', methods=['GET','POST'])
    def whatsapp_webhook():
        if request.method == 'GET':
            # verification challenge
            verify_token = request.args.get('hub.verify_token')
            hub_challenge = request.args.get('hub.challenge')
            # For demo we accept any verify token
            return hub_challenge or ''
        data = request.get_json()
        # This is a simplified handling — adjust to exact Meta payload
        # Save incoming messages to DB
        try:
            entry = data.get('entry', [])[0]
            changes = entry.get('changes', [])[0]
            value = changes.get('value', {})
            messages = value.get('messages', [])
            for m in messages:
                from_num = m.get('from')
                text = m.get('text', {}).get('body')
                media = None
                Message_obj = Message(client_id=None, direction='in', channel='whatsapp', body=text, media_url=media)
                db.session.add(Message_obj)
            db.session.commit()
        except Exception as e:
            print('webhook error', e)
        return jsonify({'status':'ok'})

    # Serve frontend build
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve(path):
        if path != "" and os.path.exists(app.static_folder + '/' + path):
            return send_from_directory(app.static_folder, path)
        else:
            return send_from_directory(app.static_folder, 'index.html')

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
