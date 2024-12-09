// 🔥 Toggle chat window visibility
function toggleChat() {
    const chatDialog = document.getElementById('chatDialog');
    chatDialog.style.display = chatDialog.style.display === 'none' || chatDialog.style.display === '' ? 'block' : 'none';
}

// 🚀 Send message and get chatbot response
function sendMessage() {
    const chatInput = document.getElementById('chatInput');
    const chatMessages = document.querySelector('.chat-dialog-body');
    const userMessage = chatInput.value.trim();

    if (userMessage !== "") {
        // Add user's message to the chatbox
        addMessageToChat('You', userMessage);

        // 🔍 Check if message contains a transfer request
        if (isTransferRequest(userMessage)) {
            const { amount, recipient } = extractTransferDetails(userMessage);

            if (amount && recipient) {
                handleTransferFromChat(amount, recipient);
            } else {
                displayBotMessage('Bot: Invalid transfer command. Please use the format "Transfer [amount] to [recipient]"');
            }
        } else {
            // Handle normal chatbot messages
            fetch('/get_user_data/', { method: 'GET', headers: getHeaders() })
            .then(handleResponse)
            .then(data => {
                const userName = data.username;
                const userBalance = data.current_balance;

                return fetch('/get_chatbot_response/', {
                    method: 'POST',
                    headers: getHeaders(),
                    body: JSON.stringify({ userMessage, userBalance })
                });
            })
            .then(handleResponse)
            .then(data => {
                if (data.response) {
                    addMessageToChat('Chatbot', data.response);
                } else {
                    displayBotMessage("Bot: Unable to process your request. Please try again.");
                }
            })
            .catch(handleError)
            .finally(() => chatInput.value = '');
        }
    }
}

// 🔍 Check if the message is a transfer request
function isTransferRequest(message) {
    const transferPatterns = [
        /transfer (\d+)\s*(?:to|for)\s*(\w+)/i, // Example: Transfer 500 to John
        /send (\d+)\s*(?:to|for)\s*(\w+)/i,     // Example: Send 100 to Alice
        /pay (\d+)\s*(?:to|for)\s*(\w+)/i       // Example: Pay 300 to Bob
    ];
    return transferPatterns.some(pattern => pattern.test(message));
}

// 🔍 Extract transfer details from the message (amount and recipient)
function extractTransferDetails(message) {
    const transferPatterns = [
        /transfer (\d+)\s*(?:to|for)\s*(\w+)/i,
        /send (\d+)\s*(?:to|for)\s*(\w+)/i,
        /pay (\d+)\s*(?:to|for)\s*(\w+)/i
    ];
    for (let pattern of transferPatterns) {
        const match = message.match(pattern);
        if (match) {
            const amount = parseInt(match[1], 10);
            const recipient = match[2];
            return { amount, recipient };
        }
    }
    return {};
}

// 💸 Handle transfer logic for chat-based requests
function handleTransferFromChat(amount, recipient) {
    displayBotMessage(`Bot: Initiating transfer of ₹${amount} to ${recipient}...`);

    fetch('/transfer_payment/', {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify({
            receiver_secret_number: recipient,
            amount: amount
        })
    })
    .then(handleResponse)
    .then(data => {
        if (data.status === 'success') {
            displayBotMessage(`Bot: Transfer of ₹${amount} to ${recipient} was successful!`);
        } else {
            displayBotMessage(`Bot: ${data.message}`);
        }
    })
    .catch(handleError);
}

// 🧑‍💻 Display user or bot message in the chat
function addMessageToChat(sender, message) {
    const chatMessages = document.querySelector('.chat-dialog-body');
    const messageElement = document.createElement('p');
    messageElement.textContent = `${sender}: ${message}`;
    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight; // Scroll to bottom
}

// 🔐 Get CSRF token
function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]').value;
}

// 📦 Get headers for fetch requests
function getHeaders() {
    return {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCSRFToken()
    };
}

// ✅ Handle response and convert to JSON
function handleResponse(response) {
    if (!response.ok) throw new Error('Network response was not ok');
    return response.json();
}

// ⚠️ Display error messages
function handleError(error) {
    console.error('Error:', error);
    displayBotMessage('Bot: There was an error processing your message. Please try again later.');
}

// 💬 Display bot message
function displayBotMessage(message) {
    addMessageToChat('Bot', message);
}

// 📲 Handle "Enter" key to send message
document.getElementById('chatInput').addEventListener('keydown', function(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

// 📏 Dynamically adjust textarea height
document.getElementById('chatInput').addEventListener('input', function() {
    adjustTextareaHeight(this);
});

function adjustTextareaHeight(element) {
    element.style.height = 'auto';
    element.style.height = `${element.scrollHeight}px`;
}
