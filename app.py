from flask import Flask, render_template, request, jsonify
from chat_logic import chat_handler   
app = Flask(__name__)
# -------------------------
# HOME PAGE
# -------------------------
@app.route('/')
def home():
    return render_template("landing.html")
# -------------------------
# CHAT PAGE
# -------------------------
@app.route('/chat')
def chat():
    return render_template("chat.html")
# -------------------------
# CHATBOT API
# -------------------------
@app.route('/get', methods=['POST'])
def chatbot():
    user_input = request.form['msg']

    # send to chat handler
    response = chat_handler(user_input)

    return jsonify({"response": response})
# -------------------------
# RUN APP
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)



    