document.addEventListener('DOMContentLoaded', function() {
    let chatSessionId = null;

    const drawButton = document.getElementById('draw-button');
    const cardTable = document.getElementById('card-table');
    const deckSelect = document.getElementById('deck-select');
    const spreadSelect = document.getElementById('spread-select');
    const chatWindow = document.querySelector('.chat-window');
    const chatInput = document.querySelector('.chat-input input');
    const sendButton = document.querySelector('.chat-input button');

    // --- Session Management ---
    function initializeSession() {
        fetch('/session')
            .then(response => {
                if (response.ok) return response.json();
                throw new Error('Not logged in');
            })
            .then(data => {
                if (data.session_id) {
                    chatSessionId = data.session_id;
                } else {
                    // No active session, create one
                    return fetch('/session', { method: 'POST' })
                        .then(res => res.json())
                        .then(newSession => {
                            chatSessionId = newSession.session_id;
                        });
                }
            })
            .catch(error => {
                console.log("User not logged in. Chat disabled.");
                chatInput.disabled = true;
                sendButton.disabled = true;
                chatInput.placeholder = "Please log in to chat.";
            });
    }


    // --- Card Drawing ---
    drawButton.addEventListener('click', () => {
        const deckId = deckSelect.value;
        const spreadSize = spreadSelect.value;

        fetch(`/draw?deck_id=${deckId}&num_cards=${spreadSize}`)
            .then(response => response.json())
            .then(cards => {
                displayCards(cards);
                appendMessage('You have drawn the cards. Ask a question to interpret them.', 'ai-message');
            });
    });

    function displayCards(cards) {
        cardTable.innerHTML = ''; // Clear the table first
        cards.forEach(card => {
            const cardElement = document.createElement('div');
            cardElement.classList.add('card');
            cardElement.textContent = card.name;
            cardTable.appendChild(cardElement);
        });
    }

    // --- Chat Functionality ---
    sendButton.addEventListener('click', () => {
        const messageText = chatInput.value.trim();
        if (messageText) {
            sendMessage(messageText);
            chatInput.value = '';
        }
    });

    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendButton.click();
        }
    });

    function sendMessage(messageText) {
        appendMessage(messageText, 'user-message');

        fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: messageText }),
        })
        .then(response => response.json())
        .then(data => {
            appendMessage(data.reply, 'ai-message');
        });
    }

    function appendMessage(text, className) {
        const messageElement = document.createElement('div');
        messageElement.classList.add('message', className);
        messageElement.textContent = text;
        chatWindow.appendChild(messageElement);
        chatWindow.scrollTop = chatWindow.scrollHeight; // Scroll to bottom
    }

    // Initialize the application
    initializeSession();
});