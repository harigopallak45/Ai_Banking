
    // Toggle chat window visibility
    function toggleChat() {
        const chatDialog = document.getElementById('chatDialog');
        chatDialog.style.display = chatDialog.style.display === 'none' || chatDialog.style.display === '' ? 'block' : 'none';
    }

    // Send message and get chatbot response
    function sendMessage() {
        const chatInput = document.getElementById('chatInput');
        const chatMessages = document.querySelector('.chat-dialog-body');

        // Fetch user data from the Django backend
        fetch('/get_user_data/')
            .then(response => response.json())
            .then(data => {
                const userName = data.username;
                const userBalance = data.current_balance;

                if (chatInput.value.trim() !== "") {
                    // Add user's message
                    const userMessage = document.createElement('p');
                    userMessage.textContent = userName + ": " + chatInput.value;
                    chatMessages.appendChild(userMessage);

                    // Simulate chatbot response after a delay
                    setTimeout(() => {
                        const botMessage = document.createElement('p');
                        botMessage.textContent = "Chatbot: " + getBotResponse(userName, userBalance);
                        chatMessages.appendChild(botMessage);

                        // Scroll to the bottom of the chat
                        chatMessages.scrollTop = chatMessages.scrollHeight;
                    }, 1000);  // Simulate delay (e.g., 1 second)

                    // Clear the input field
                    chatInput.value = '';
                }
            })
            .catch(error => console.error('Error fetching user data:', error));
    }

    // Generate dynamic chatbot response based on user's data
    function getBotResponse(userName, userBalance) {
        // Personalized response based on user's balance or other info
        if (userBalance >= 10000) {
            return `Hi ${userName}, your balance is healthy! How can I assist you with your banking today?`;
        } else if (userBalance < 10000 && userBalance >= 5000) {
            return `Hi ${userName}, your balance is a bit low. Can I help you with transferring funds or reviewing your account?`;
        } else if (userBalance < 5000) {
            return `Hi ${userName}, your balance is quite low. Would you like assistance with a loan or fixed deposit?`;
        } else {
            return `Hi ${userName}, how can I assist you today?`;
        }
    }

    // Enable "Enter" key to send message (without adding a new line)
    document.getElementById('chatInput').addEventListener('keydown', function(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();  // Prevents a new line from being added on Enter key
            sendMessage();
        }
    });

    // Fetch and display the user's balance
    function getBalance() {
        const balanceElement = document.getElementById('balance');
        const balanceAmountElement = document.getElementById('balanceAmount');

        // Fetch balance data from the backend
        fetch('/get_balance/')
            .then(response => response.json())
            .then(data => {
                if (data.balance) {
                    const balance = data.balance;
                    // Set balance and show it
                    balanceAmountElement.innerHTML = "₹ " + balance; // Update with dynamic balance
                    balanceElement.style.visibility = 'visible';

                    // After 20 seconds, fade or blur the balance
                    setTimeout(() => {
                        balanceElement.style.transition = "visibility 0s 20s, opacity 20s linear";  // Fade-out after 20 seconds
                        balanceElement.style.opacity = 0;
                    }, 20000); // 20 seconds

                    // After 1 minute (60 seconds), reset the balance visibility
                    setTimeout(() => {
                        balanceElement.style.visibility = 'hidden';
                        balanceElement.style.opacity = 1; // Reset opacity for next time
                    }, 60000); // 1 minute (60000 ms)
                } else {
                    console.error('Error: Balance not found');
                }
            })
            .catch(error => console.error('Error fetching balance:', error));
    }
