import requests
import time
import json
import config
import denji 
 # استيراد الأوامر من المجلد الجديد

def send_message(chat_id, text):
    """دالة لإرسال الرسائل للواتساب"""
    try:
        url = f"{config.API_URL}/waInstance{config.ID_INSTANCE}/sendMessage/{config.API_TOKEN_INSTANCE}"
        requests.post(url, json={"chatId": chat_id, "message": text}, timeout=10)
    except: pass

def delete_message(chat_id, message_id):
    """دالة لحذف الرسائل (تستخدم في الكتم)"""
    try:
        url = f"{config.API_URL}/waInstance{config.ID_INSTANCE}/deleteMessage/{config.API_TOKEN_INSTANCE}"
        r = requests.post(url, json={"chatId": chat_id, "messageId": message_id}, timeout=10)
        return r.status_code
    except: return 500

print("--- [ 🛡️ بوت الإدارة الاحترافي ] ---")
print(f"📡 مراقبة الـ Instance: {config.ID_INSTANCE}")
print("💡 نظام الأوامر مفعل من مجلد commands")

while True:
    try:
        # طلب الإشعارات الجديدة
        url = f"{config.API_URL}/waInstance{config.ID_INSTANCE}/receiveNotification/{config.API_TOKEN_INSTANCE}"
        response = requests.get(url, timeout=20).json()

        if response and "receiptId" in response:
            receipt_id = response["receiptId"]
            body = response.get("body", {})
            type_webhook = body.get("typeWebhook")
            
            # معالجة الرسائل الواردة والصادرة
            if type_webhook in ["incomingMessageReceived", "outgoingMessageReceived", "outgoingAPIMessageReceived"]:
                sender_data = body.get("senderData", {})
                chat_id = sender_data.get("chatId")
                sender_id = sender_data.get("sender", "").split("@")[0]
                message_id = body.get("idMessage")
                
                # استخراج النص بطريقة ذكية
                message_text = ""
                msg_data = body.get("messageData", {})
                if "textMessageData" in msg_data:
                    message_text = msg_data["textMessageData"].get("textMessage", "")
                elif "extendedTextMessageData" in msg_data:
                    message_text = msg_data["extendedTextMessageData"].get("text", "")
                elif "typeMessage" in msg_data and msg_data["typeMessage"] == "textMessage":
                    message_text = msg_data.get("textMessage", "")

                if message_text:
                    print(f"📩 [{sender_id}]: {message_text}")

                    # 1. فحص الكتم (الحذف التلقائي)
                    try:
                        with open("database/muted_users.json", "r") as f:
                            muted_list = json.load(f)
                            if sender_id in muted_list:
                                status = delete_message(chat_id, message_id)
                                print(f"🗑️ حذف رسالة مكتوم ({sender_id}) - الحالة: {status}")
                    except: pass

                    # 2. فحص الأوامر (للمشرفين فقط)
                    if message_text.startswith(".") and sender_id in config.ADMINS:
                        parts = message_text.split()
                        cmd = parts[0].lower()
                        target = ""

                        # جلب الهدف من الرد (Reply)
                        ext_data = msg_data.get("extendedTextMessageData", {})
                        if "quotedMessage" in ext_data:
                            target = ext_data.get("participant", "").split("@")[0]
                        
                        # إذا لم يكن هناك رد، جلب الهدف من النص (المنشن أو الرقم)
                        if not target and len(parts) > 1:
                            target = parts[1].replace("@", "").strip()

                        # تنفيذ الأوامر باستخدام الدوال من مجلد commands
                        if cmd == ".طرد" and target:
                            status = admin.kick_user(chat_id, target)
                            if status == 200:
                                send_message(chat_id, f"✅ تم طرد {target} بنجاح.")
                            else:
                                send_message(chat_id, f"❌ فشل الطرد (كود {status}). تأكد أن البوت مشرف.")

                        elif cmd == ".كتم" and target:
                            admin.save_muted_user(target)
                            send_message(chat_id, f"🔇 تم كتم {target}. سيتم حذف رسائله فوراً.")

                        elif cmd == ".فك_كتم" and target:
                            admin.remove_muted_user(target)
                            send_message(chat_id, f"🔊 تم فك الكتم عن {target}.")

            # مسح الإشعار من السيرفر
            requests.delete(f"{config.API_URL}/waInstance{config.ID_INSTANCE}/deleteNotification/{config.API_TOKEN_INSTANCE}/{receipt_id}")
            
    except Exception as e:
        # print(f"⚠️ خطأ: {e}")
        pass
    
    time.sleep(1)

