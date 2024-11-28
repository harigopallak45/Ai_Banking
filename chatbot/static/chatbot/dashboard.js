// Toggle chat dialog visibility
function toggleChat() {
    document.getElementById('chatDialog').classList.toggle('d-none');
}

// Send message to the chat
function sendMessage() {
    const input = document.getElementById('chatInput');
    const messages = document.getElementById('chatMessages');
    const userMessage = input.value.trim();

    if (userMessage) {
        // Add user message to chat
        messages.innerHTML += `<p><strong>User:</strong> ${userMessage}</p>`;

        // Simulate a bot response
        messages.innerHTML += `<p><strong>Bot:</strong> I'm here to help!</p>`;

        // Scroll to the latest message
        messages.scrollTop = messages.scrollHeight;

        // Clear the input field
        input.value = '';
    }
}

// Dynamically show different forms based on the form type
function showForm(formType) {
    const formContainer = document.getElementById('dynamicForm');
    formContainer.innerHTML = '';  // Clear any existing form content

    // Define forms for each form type
    const forms = {
        qr: `
            <h6>Scan QR Code</h6>
            <input type="file" class="form-control mb-3" accept="image/*">
            <button class="btn btn-primary">Scan & Pay</button>
        `,
        contacts: `
            <h6>Pay to Contacts</h6>
            <input type="text" class="form-control mb-3" placeholder="Contact Name">
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Pay</button>
        `,
        number: `
            <h6>Pay to Number</h6>
            <input type="text" class="form-control mb-3" placeholder="Phone Number">
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Pay</button>
        `,
        bank: `
            <h6>Bank Transfer</h6>
            <input type="text" class="form-control mb-3" placeholder="Account Number">
            <input type="text" class="form-control mb-3" placeholder="Bank Name">
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Transfer</button>
        `,
        self: `
            <h6>Self Transfer</h6>
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Transfer</button>
        `,
        bill: `
            <h6>Pay Bill</h6>
            <input type="text" class="form-control mb-3" placeholder="Bill Type">
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Pay</button>
        `,
        recharge: `
            <h6>Mobile Recharge</h6>
            <input type="text" class="form-control mb-3" placeholder="Phone Number">
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Recharge</button>
        `,
        google: `
            <h6>Google Play Recharge</h6>
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Recharge</button>
        `,
        tv: `
            <h6>TV Cable Recharge</h6>
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Recharge</button>
        `,
        tax: `
            <h6>Pay Taxes</h6>
            <input type="text" class="form-control mb-3" placeholder="Tax Type">
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Pay</button>
        `,
        donation: `
            <h6>Make a Donation</h6>
            <input type="text" class="form-control mb-3" placeholder="Donation Type">
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Donate</button>
        `,
        others: `
            <h6>Other Payments</h6>
            <input type="text" class="form-control mb-3" placeholder="Payment Type">
            <input type="number" class="form-control mb-3" placeholder="Amount">
            <button class="btn btn-primary">Pay</button>
        `
    };

    // Insert the form for the selected form type
    formContainer.innerHTML = forms[formType] || 'Invalid Form Type';
}
