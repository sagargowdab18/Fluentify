document.addEventListener('DOMContentLoaded', () => {
    // State
    const state = {
        sessionId: localStorage.getItem('fluentify_session') || generateUUID(),
        mode: 'casual',
        isRecording: false,
        isProcessing: false
    };
    localStorage.setItem('fluentify_session', state.sessionId);

    // DOM Elements
    const chatWindow = document.getElementById('chat-window');
    const inputField = document.getElementById('chat-input');
    const sendBtn = document.getElementById('send-btn');
    const micBtn = document.getElementById('mic-btn');
    const modeSwitch = document.getElementById('mode-switch-checkbox');
    const grammarContent = document.getElementById('grammar-content');
    const scoreContent = document.getElementById('score-content');

    // Speech Recognition Setup
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    let recognition = null;
    let silenceTimer = null;

    if (SpeechRecognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';

        recognition.onresult = (event) => {
            let interimTranscript = '';
            let finalTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) {
                    finalTranscript += event.results[i][0].transcript;
                } else {
                    interimTranscript += event.results[i][0].transcript;
                }
            }

            inputField.value = finalTranscript || interimTranscript;
            
            // Silence detection for auto-stop (2.5 seconds)
            clearTimeout(silenceTimer);
            silenceTimer = setTimeout(() => {
                if(state.isRecording) stopRecording();
            }, 2500);
        };

        recognition.onerror = (e) => {
            console.error('Speech error:', e.error);
            stopRecording();
        };

        recognition.onend = () => {
             // If stopped forcefully by logic, submit.
             if(!state.isRecording && inputField.value.trim().length > 0) {
                 sendMessage('voice');
             }
             stopRecording();
        };
    }

    // Handlers
    modeSwitch.addEventListener('change', async (e) => {
        const newMode = e.target.checked ? 'interview' : 'casual';
        document.getElementById('mode-casual').classList.toggle('active', newMode === 'casual');
        document.getElementById('mode-interview').classList.toggle('active', newMode === 'interview');
        
        state.mode = newMode;
        
        try {
            const res = await fetch('/api/mode', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: state.sessionId, mode: newMode })
            });
            const data = await res.json();
            appendMessage('tutor', data.message);
        } catch(err) {
            console.error(err);
        }
    });

    sendBtn.addEventListener('click', () => sendMessage('text'));
    inputField.addEventListener('keypress', (e) => {
        if(e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage('text');
        }
    });

    micBtn.addEventListener('click', async () => {
        if (!recognition) {
            alert("Your browser doesn't support Web Speech API natively. A server-side fallback would be used here.");
            return;
        }

        if (state.isRecording) {
            stopRecording();
        } else {
            try {
                await navigator.mediaDevices.getUserMedia({ audio: true });
                startRecording();
            } catch (err) {
                alert("Microphone access denied! Please allow access to use voice features.");
            }
        }
    });

    function startRecording() {
        state.isRecording = true;
        micBtn.classList.add('recording');
        inputField.value = '';
        inputField.placeholder = 'Listening...';
        recognition.start();
        
        silenceTimer = setTimeout(() => {
            if(state.isRecording) stopRecording();
        }, 5000); // Stop if absolutely nothing heard for 5s initially
    }

    function stopRecording() {
        if(!state.isRecording) return;
        state.isRecording = false;
        micBtn.classList.remove('recording');
        inputField.placeholder = 'Type a message or click the mic to speak...';
        recognition.stop(); // Triggers onend which calls sendMessage
        clearTimeout(silenceTimer);
    }

    async function sendMessage(source = 'text') {
        const text = inputField.value.trim();
        if (!text || state.isProcessing) return;

        state.isProcessing = true;
        inputField.value = '';
        
        appendMessage('user', text, source);
        showTypingIndicator();

        try {
            const res = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    session_id: state.sessionId,
                    message: text,
                    input_source: source
                })
            });
            const data = await res.json();
            
            removeTypingIndicator();
            appendMessage('tutor', data.response);
            
            updateGrammarPanel(text, data.grammar);
            
            if (data.interview_evaluation) {
                updateScorePanel(data.interview_evaluation);
            }
            
        } catch (err) {
            console.error(err);
            removeTypingIndicator();
            appendMessage('tutor', "Oops, my server connection failed.");
        } finally {
            state.isProcessing = false;
        }
    }

    function appendMessage(role, content, source) {
        const div = document.createElement('div');
        div.className = `message ${role} ${source === 'voice' ? 'voice' : ''}`;
        div.innerHTML = `<div class="bubble">${content}</div>`;
        chatWindow.appendChild(div);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    function showTypingIndicator() {
        const div = document.createElement('div');
        div.className = 'message tutor typing-indicator-wrap';
        div.id = 'typing-indicator';
        div.innerHTML = `
            <div class="bubble typing-indicator">
                <div class="dot"></div><div class="dot"></div><div class="dot"></div>
            </div>`;
        chatWindow.appendChild(div);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    function removeTypingIndicator() {
        const ind = document.getElementById('typing-indicator');
        if (ind) ind.remove();
    }

    function updateGrammarPanel(original, grammar) {
        if(!grammar) return;
        grammarContent.innerHTML = '';
        
        const card = document.createElement('div');
        card.className = `grammar-card ${grammar.has_errors ? 'error' : 'success'}`;
        
        let html = `<strong>Input:</strong> "${original}"<br>`;
        if (grammar.has_errors) {
            html += `<span class="g-label">Correction:</span><span class="g-val">${grammar.corrected}</span>`;
            html += `<span class="g-label">Why:</span><span class="g-val">${grammar.explanation}</span>`;
        } else {
            html += `<br><span style="color:var(--success); font-size:0.85rem;">No grammatical errors detected!</span>`;
        }
        
        if (grammar.better_alternative) {
            html += `<span class="g-label">Better phrasing:</span><span class="g-val">${grammar.better_alternative}</span>`;
        }
        
        card.innerHTML = html;
        grammarContent.prepend(card);
    }
    
    function updateScorePanel(evalData) {
        scoreContent.innerHTML = '';
        const card = document.createElement('div');
        card.className = 'grammar-card';
        
        const avg = evalData.scores.overall;
        
        let html = `<strong>Score: ${avg}/10</strong><br>`;
        html += `<span class="g-label">Feedback:</span><span class="g-val">${evalData.feedback}</span>`;
        html += `<span class="g-label">Example Answer:</span><span class="g-val">${evalData.improved_answer}</span>`;
        
        card.innerHTML = html;
        scoreContent.prepend(card);
    }

    function generateUUID() {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
            var r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    }
});
