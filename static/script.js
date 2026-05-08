// SEND MESSAGE FUNCTION
function sendMessage() {
    let input = document.getElementById("user-input");
    let chatBox = document.getElementById("chat-box");
    let userText = input.value.trim();
    if (userText === "") return;
    // USER MESSAGE
    let userMsg = document.createElement("div");
    userMsg.className = "user-msg";
    userMsg.innerText = userText;
    chatBox.appendChild(userMsg);
    // CLEAR INPUT
    input.value = "";
    // AUTO SCROLL
    chatBox.scrollTop = chatBox.scrollHeight;
    // LOADING MESSAGE
    let aiMsg = document.createElement("div");
    aiMsg.className = "ai-msg";
    aiMsg.innerText = "Thinking...";
    chatBox.appendChild(aiMsg);
    chatBox.scrollTop = chatBox.scrollHeight;
    // DUMMY RESPONSE (TEMP)
    setTimeout(() => {
        aiMsg.innerText = "Here are some recommendations for: " + userText;
        chatBox.scrollTop = chatBox.scrollHeight;
    }, 800);
}
// ENTER KEY SUPPORT
document.addEventListener("DOMContentLoaded", function () {
    let input = document.getElementById("user-input");

    input.addEventListener("keypress", function (event) {
        if (event.key === "Enter") {
            sendMessage();
        }
    });
});
// MICROPHONE BUTTON (UI ONLY)
function startVoice() {
    alert("🎤 Voice input coming soon...");
}
function openChat() {
    window.location.href = "/chat";  // or your chat page
}


