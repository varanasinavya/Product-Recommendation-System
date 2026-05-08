let chatHistory = JSON.parse(localStorage.getItem("chatHistory")) || [];
// SAVE CHAT TO localStorage
function saveChat() {
    localStorage.setItem("chatHistory", JSON.stringify(chatHistory));
}
// LOAD CHAT FROM localStorage
function loadChat() {
    let savedChats = JSON.parse(localStorage.getItem("chatHistory")) || [];
    if (savedChats.length > 0) {
        document.getElementById("chatBox").innerHTML = "";
        chatHistory = savedChats;

        savedChats.forEach((chat) => {
            addMessage(chat.user, "user-msg");
            addMessage(chat.bot, "bot-msg");
        });
        updateHistory();
    }
}
// SEND MESSAGE
function sendMessage() {
    let input = document.getElementById("userInput");
    let msg = input.value.trim();
    if (!msg) return;
    addMessage(msg, "user-msg");
    let chatBox = document.getElementById("chatBox");
    let typingDiv = document.createElement("div");
    typingDiv.className = "bot-msg";
    typingDiv.innerText = "🤖 Thinking";
    chatBox.appendChild(typingDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
    let dots = 0;
    let interval = setInterval(() => {
        dots = (dots + 1) % 4;
        typingDiv.innerText = "🤖 Thinking" + ".".repeat(dots);
    }, 300);
    fetch("/get", {
        method: "POST",
        body: new URLSearchParams({ msg: msg }),
        headers: {
            "Content-Type": "application/x-www-form-urlencoded"
        }
    })
    .then(res => res.json())
    .then(data => {
        setTimeout(() => {
            clearInterval(interval);
            typingDiv.remove();
            addMessage(data.response, "bot-msg");
            // SAVE BOTH USER + BOT MESSAGE
            chatHistory.push({
                user: msg,
                bot: data.response
            });
            saveChat();
            updateHistory();
        }, 1200);
    })
    .catch(error => {
        clearInterval(interval);
        typingDiv.remove();
        console.error("Chat error:", error);
        addMessage("Something went wrong. Please try again.", "bot-msg");
    });
    input.value = "";
}
// ADD MESSAGE
function addMessage(text, className) {
    let chatBox = document.getElementById("chatBox");
    let div = document.createElement("div");
    div.className = className;
    div.innerHTML = text;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}
// HISTORY
function updateHistory() {
    let historyList = document.getElementById("historyList");
    historyList.innerHTML = "";
    chatHistory.forEach((chat) => {
        let li = document.createElement("li");
        li.innerText = chat.user;
        historyList.appendChild(li);
    });
}
// NEW CHAT
function newChat() {
    document.getElementById("chatBox").innerHTML =
        '<div class="bot-msg">👋 Hi! How can I help you?</div>';
    document.getElementById("userInput").value = "";
}
// CLEAR CHAT
function clearChat() {
    document.getElementById("chatBox").innerHTML =
        '<div class="bot-msg">👋 Hi! How can I help you?</div>';
}
// ENTER KEY
function handleKey(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
}
// VOICE INPUT
function startVoice() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        alert("Use Google Chrome");
        return;
    }
    let recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.start();
    recognition.onresult = function (event) {
        let transcript = "";
        for (let i = event.resultIndex; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript;
        }
        document.getElementById("userInput").value = transcript;
    };
    recognition.onerror = function (event) {
        console.log("Mic error:", event.error);
    };
    recognition.onend = function () {
        console.log("Stopped listening");
    };
}
// MENU
function toggleMenu() {
    let menu = document.getElementById("menuOptions");
    menu.style.display = menu.style.display === "block" ? "none" : "block";}
// THEME
function toggleTheme() {
    document.body.classList.toggle("light-mode");
    let btn = document.querySelector(".theme-btn");
    if (document.body.classList.contains("light-mode")) {
        btn.innerText = "☀️";
    } else {
        btn.innerText = "🌙";
    }
}
// CLEAR HISTORY
function clearHistory() {
    chatHistory = [];
    localStorage.removeItem("chatHistory");
    document.getElementById("historyList").innerHTML = "";
    document.getElementById("menuOptions").style.display = "none";
}
// LOAD CHAT WHEN PAGE OPENS
window.onload = loadChat;

