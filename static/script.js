const chatForm = document.getElementById('chatForm');
const questionInput = document.getElementById('questionInput');
const chatMessages = document.getElementById('chatMessages');
const sendBtn = document.getElementById('sendBtn');
const btnText = document.getElementById('btnText');
const btnSpinner = document.getElementById('btnSpinner');

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const question = questionInput.value.trim();
    if (!question) return;
    
    // Add user message
    addMessage(question, 'user');
    questionInput.value = '';
    
    // Disable input and show loading
    setLoading(true);
    
    try {
        const response = await fetch('/ask', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ question: question })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            addMessage(data.answer, 'bot', data.confidence, data.sources);
        } else {
            addMessage('Sorry, there was an error processing your request.', 'bot');
        }
    } catch (error) {
        addMessage('Sorry, I am unable to connect to the server. Please try again.', 'bot');
    } finally {
        setLoading(false);
    }
});

function addMessage(text, sender, confidence = null, sources = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    let confidenceBadge = '';
    let speakerIcon = '';
    
    if (confidence !== null && confidence > 0) {
        let badgeClass = 'confidence-badge';
        if (confidence < 50) badgeClass += ' low';
        else if (confidence < 75) badgeClass += ' medium';
        
        confidenceBadge = `<span class="${badgeClass}">Confidence: ${confidence}%</span>`;
        
        // Add speaker icon for bot messages
        if (sender === 'bot') {
            speakerIcon = `<button class="speaker-btn" onclick="speakText('${text.replace(/'/g, "\\'")}', this)" title="Read aloud">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16">
                    <path d="M11.536 14.01A8.473 8.473 0 0 0 14.026 8a8.473 8.473 0 0 0-2.49-6.01l-.708.707A7.476 7.476 0 0 1 13.025 8c0 2.071-.84 3.946-2.197 5.303l.708.707z"/>
                    <path d="M10.121 12.596A6.48 6.48 0 0 0 12.025 8a6.48 6.48 0 0 0-1.904-4.596l-.707.707A5.483 5.483 0 0 1 11.025 8a5.483 5.483 0 0 1-1.61 3.89l.706.706z"/>
                    <path d="M8.707 11.182A4.486 4.486 0 0 0 10.025 8a4.486 4.486 0 0 0-1.318-3.182L8 5.525A3.489 3.489 0 0 1 9.025 8 3.49 3.49 0 0 1 8 10.475l.707.707zM6.717 3.55A.5.5 0 0 1 7 4v8a.5.5 0 0 1-.812.39L3.825 10.5H1.5A.5.5 0 0 1 1 10V6a.5.5 0 0 1 .5-.5h2.325l2.363-1.89a.5.5 0 0 1 .529-.06z"/>
                </svg>
            </button>`;
        }
    }
    
    let sourcesHtml = '';
    if (sources && sources.length > 0) {
        sourcesHtml = '<div class="sources"><strong>Sources:</strong><ul>';
        sources.forEach(source => {
            sourcesHtml += `<li><a href="${source.url}" target="_blank">${source.title}</a></li>`;
        });
        sourcesHtml += '</ul></div>';
    }
    
    const label = sender === 'user' ? 'You' : 'AI Assistant';
    
    messageDiv.innerHTML = `
        <div class="message-content">
            <strong>${label}:</strong>
            <p>${text}</p>
            <div class="message-footer">
                ${confidenceBadge}
                ${speakerIcon}
            </div>
            ${sourcesHtml}
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Text-to-Speech functionality
let currentSpeech = null;

function speakText(text, button) {
    // Stop any ongoing speech
    if (currentSpeech) {
        window.speechSynthesis.cancel();
        currentSpeech = null;
        // Reset all buttons
        document.querySelectorAll('.speaker-btn').forEach(btn => {
            btn.classList.remove('speaking');
        });
    }
    
    // Check if already speaking this text
    if (button.classList.contains('speaking')) {
        button.classList.remove('speaking');
        return;
    }
    
    // Create speech synthesis
    const speech = new SpeechSynthesisUtterance(text);
    speech.lang = 'en-US';
    speech.rate = 0.9;
    speech.pitch = 1;
    speech.volume = 1;
    
    // Add visual feedback
    button.classList.add('speaking');
    
    // Handle speech end
    speech.onend = () => {
        button.classList.remove('speaking');
        currentSpeech = null;
    };
    
    speech.onerror = () => {
        button.classList.remove('speaking');
        currentSpeech = null;
    };
    
    currentSpeech = speech;
    window.speechSynthesis.speak(speech);
}

function setLoading(isLoading) {
    sendBtn.disabled = isLoading;
    questionInput.disabled = isLoading;
    
    if (isLoading) {
        btnText.classList.add('d-none');
        btnSpinner.classList.remove('d-none');
    } else {
        btnText.classList.remove('d-none');
        btnSpinner.classList.add('d-none');
    }
}
