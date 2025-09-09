// Minimal helper using fetch (you can replace with axios)
const API_BASE = (window.location.origin.indexOf('3000') !== -1) ? 'http://localhost:5000' : '';
export async function listClients(){
  const r = await fetch(API_BASE + '/api/clients');
  return r.json();
}
export async function addClient(payload){
  const r = await fetch(API_BASE + '/api/clients', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
  return r.json();
}
export async function sendSMS(payload){
  const r = await fetch(API_BASE + '/api/send_sms', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
  return r.json();
}
export async function sendWhatsApp(payload){
  const r = await fetch(API_BASE + '/api/send_whatsapp', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
  return r.json();
}
