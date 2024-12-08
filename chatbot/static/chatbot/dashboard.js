// Toggle chat window visibility
function toggleChat() {
    const chatDialog = document.getElementById('chatDialog');
    chatDialog.style.display = chatDialog.style.display === 'none' || chatDialog.style.display === '' ? 'block' : 'none';
}

// Send message and get chatbot response
function sendMessage() {
    const chatInput = document.getElementById('chatInput');
    const chatMessages = document.querySelector('.chat-dialog-body');
    const userMessage = chatInput.value.trim();

    if (userMessage !== "") {
        // Add user's message to the chatbox
        const userMessageElement = document.createElement('p');
        userMessageElement.textContent = `You: ${userMessage}`;
        chatMessages.appendChild(userMessageElement);

        // Fetch user data from Django backend
        fetch('/get_user_data/', {
            method: 'GET',
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCSRFToken(), // CSRF protection
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                console.error('Error fetching user data:', data.error);
                return;
            }

            const userName = data.username;
            const userBalance = data.current_balance;

            // Send user input to the Django backend for chatbot response
            fetch('/get_chatbot_response/', {
                method: 'POST',
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCSRFToken(), // CSRF protection
                },
                body: JSON.stringify({ userMessage, userBalance }) // Send message and balance
            })
            .then(response => response.json())
            .then(data => {
                if (data.response) {
                    // Add chatbot response to the chatbox
                    const botMessage = document.createElement('p');
                    botMessage.textContent = `Chatbot: ${data.response}`;
                    chatMessages.appendChild(botMessage);

                    // Scroll to the bottom of the chat
                    chatMessages.scrollTop = chatMessages.scrollHeight;
                } else {
                    console.error('Error fetching chatbot response');
                }
            })
            .catch(error => console.error('Error fetching chatbot response:', error));

            // Clear the input field
            chatInput.value = '';
        })
        .catch(error => console.error('Error fetching user data:', error));
    }
}

// Enable "Enter" key to send message
document.getElementById('chatInput').addEventListener('keydown', function(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault(); // Prevent newline on Enter
        sendMessage();
    }
});

// Dynamically adjust textarea height
document.getElementById('chatInput').addEventListener('input', function() {
    const sendButton = document.getElementById('sendButton');
    sendButton.disabled = !this.value.trim();
    adjustTextareaHeight(this);
});

function adjustTextareaHeight(element) {
    element.style.height = 'auto';
    element.style.height = (element.scrollHeight) + 'px';
}

// Get CSRF token
function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]').value;
}
