let history = [];

function addMessage(text, cls) {
    const chat = document.getElementById("chat");
    const div = document.createElement("div");
    div.className = cls;
    div.innerText = text;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

function sendMessage() {
    const input = document.getElementById("userInput");
    const text = input.value.trim();
    if(!text) return;
    addMessage(text, "user"); // ユーザのメッセージをチャットに追加
    input.value = "";
    
    fetch("/ask", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body: JSON.stringify({question:text, history:history})
    })
    .then(r=>r.json())
    .then(data=>{
        addMessage(data.answer, "bot"); // AIの回答をチャットに追加
        history = data.history; // 履歴を更新
    });
}
