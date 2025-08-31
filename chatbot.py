import openai
import gradio as gr
import json
import datetime
import os

api_key = os.getenv("OPENAI_API_KEY")

openai.api_key = api_key

user_data = {}

# messages initiaux
system_messages = [
    "Salut ! Avant de commencer, à qui ai-je l'honneur de parler ?",
    "Quelle est ton adresse e-mail de contact pour cette conversation ?",
    "Quel mot de passe souhaites-tu utiliser si tu veux retrouver l'historique de cette discussion ?"
]

def log_message(role, message):
    now = datetime.datetime.now().isoformat()
    log_entry = {
        'timestamp': now,
        'role': role,
        'message': message
    }
    with open('chat_log.json', 'a') as f:
        f.write(json.dumps(log_entry) + "\n")
def get_chatbot_response(message):
    global user_data
    global system_messages
    if len(system_messages) > 0:
        data_key = ['name', 'email', 'password'][3 - len(system_messages)]
        user_data[data_key] = message
        log_message('user', message)
        next_message = system_messages.pop(0)
        log_message('system', next_message)
        return next_message
    else:
        conversation = [
            {'role': 'user', 'content': message},
        ]
        response = openai.ChatCompletion.create(
            model="gpt-4.1",#"gpt-3.5-turbo",
            messages=conversation
        )
        chatbot_message = response['choices'][0]['message']['content']
        log_message('assistant', chatbot_message)
        return chatbot_message

iface = gr.Interface(
    fn=get_chatbot_response,
    inputs=gr.Textbox(lines=1, label='Votre message'),
    outputs=gr.Textbox(label='Réponse du bot'),
    title='Bot Collecteur de Données',
    description="Ce bot commencera par vous authentifier en demandant votre nom, votre adresse e-mail et un mot de passe.",
    theme='default',
    allow_flagging="never"
)

iface.launch(share=True)
