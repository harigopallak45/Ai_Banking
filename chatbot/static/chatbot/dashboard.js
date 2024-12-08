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
                displayBotMessage("Bot: Unable to fetch user data. Please try again later.");
                chatInput.value = ''; // Clear the input field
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
                    console.log('Bot Response:', data.response); // Debug log to check if response is valid
                    // Add chatbot response to the chatbox
                    const botMessage = document.createElement('p');
                    botMessage.textContent = `Chatbot: ${data.response}`;
                    chatMessages.appendChild(botMessage);

                    // Scroll to the bottom of the chat
                    chatMessages.scrollTop = chatMessages.scrollHeight;
                } else {
                    console.error('Error fetching chatbot response');
                    displayBotMessage("Bot: Unable to process your request. Please try again.");
                }
            })
            .catch(error => {
                console.error('Error fetching chatbot response:', error);
                displayBotMessage("Bot: There was an error processing your message. Please try again later.");
            });

            // Clear the input field after message is sent
            chatInput.value = '';
        })
        .catch(error => {
            console.error('Error fetching user data:', error);
            displayBotMessage("Bot: Unable to fetch user data. Please try again later.");
            chatInput.value = ''; // Clear the input field
        });
    }
}

// Display bot message in the chat window
function displayBotMessage(message) {
    const chatMessages = document.querySelector('.chat-dialog-body');
    const botMessage = document.createElement('p');
    botMessage.textContent = message;
    chatMessages.appendChild(botMessage);

    // Scroll to the bottom of the chat
    chatMessages.scrollTop = chatMessages.scrollHeight;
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

// Handle QR Code Scanning
function scanQRCode() {
    // You can use a QR code scanning library like `jsQR` or implement camera access to scan QR codes
    // After scanning, you will receive the secret number from the QR
}

// Handle Payment Form Submission
function handlePayment() {
    const secretNumber = document.getElementById('receiverSecretNumber').value;
    const amount = document.getElementById('amount').value;

    fetch('/transfer_payment/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            receiver_secret_number: secretNumber,
            amount: amount,
        }),
    })
    .then(response => response.json())
    .then(data => {
        alert(data.message);
        if (data.status === 'success') {
            window.location.reload(); // Reload to update balance
        }
    })
    .catch(error => console.error('Error:', error));
}

// Add event listeners for transaction buttons
document.querySelectorAll('.action-btn').forEach(button => {
    button.addEventListener('click', function () {
        const formType = button.getAttribute('data-form-type');
        showForm(formType);
    });
});

function showForm(formType) {
    const formContainer = document.getElementById('dynamicForm');
    formContainer.innerHTML = ''; // Clear previous form content

    // Display form based on the type of transaction
    switch (formType) {
        case 'qr':
            formContainer.innerHTML = getQRForm();
            break;
        case 'contacts':
            formContainer.innerHTML = getContactsForm();
            break;
        case 'number':
            formContainer.innerHTML = getNumberForm();
            break;
        case 'bank':
            formContainer.innerHTML = getBankForm();
            break;
        case 'self':
            formContainer.innerHTML = getSelfForm();
            break;
        case 'bill':
            formContainer.innerHTML = getBillForm();
            break;
        case 'recharge':
            formContainer.innerHTML = getRechargeForm();
            break;
        case 'google':
            formContainer.innerHTML = getGoogleForm();
            break;
        case 'tv':
            formContainer.innerHTML = getTVForm();
            break;
        case 'tax':
            formContainer.innerHTML = getTaxForm();
            break;
        case 'donation':
            formContainer.innerHTML = getDonationForm();
            break;
        case 'others':
            formContainer.innerHTML = getOtherPaymentsForm();
            break;
        default:
            formContainer.innerHTML = '<p>Unknown transaction type</p>';
            break;
    }

    // Add form submission handler
    formContainer.querySelector('form').addEventListener('submit', handleTransaction);
}

// Example Form Functions (implement these based on your requirements)

function getQRForm() {
    return `
        <form id="qrForm">
            <label for="qrReceiver">Receiver (QR Code):</label>
            <input type="text" id="qrReceiver" class="form-control" required>
            <label for="qrAmount">Amount:</label>
            <input type="number" id="qrAmount" class="form-control" required>
            <button type="submit" class="btn btn-primary">Pay</button>
        </form>
    `;
}

function getContactsForm() {
    return `
        <form id="contactsForm">
            <label for="contactName">Recipient:</label>
            <input type="text" id="contactName" class="form-control" required>
            <label for="contactAmount">Amount:</label>
            <input type="number" id="contactAmount" class="form-control" required>
            <button type="submit" class="btn btn-primary">Pay</button>
        </form>
    `;
}

// Add other form functions like getNumberForm(), getBankForm(), etc.

// Handle form submission for all transaction forms
function handleTransaction(event) {
    event.preventDefault();
    const form = event.target;
    const data = new FormData(form);

    // You can handle each transaction form here as required
    const formData = {};
    data.forEach((value, key) => {
        formData[key] = value;
    });

    // Process payment request
    fetch('/process_transaction/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
    })
    .then(response => response.json())
    .then(data => {
        alert(data.message);
        if (data.status === 'success') {
            window.location.reload(); // Reload to update balance
        }
    })
    .catch(error => console.error('Error:', error));
}
