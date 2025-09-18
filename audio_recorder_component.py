"""
HTML5 Audio Recording Component for Streamlit
"""

import streamlit as st
import streamlit.components.v1 as components

def audio_recorder_component():
    """Create an HTML5 audio recording component"""
    
    html_code = """
    <div id="audio-recorder">
        <style>
            .recorder-container {
                background: #f0f2f6;
                border-radius: 10px;
                padding: 20px;
                text-align: center;
                margin: 10px 0;
            }
            .record-button {
                background: #e74c3c;
                color: white;
                border: none;
                border-radius: 50px;
                padding: 15px 30px;
                font-size: 16px;
                cursor: pointer;
                margin: 10px;
                transition: background-color 0.3s;
            }
            .record-button:hover {
                background: #c0392b;
            }
            .record-button:disabled {
                background: #95a5a6;
                cursor: not-allowed;
            }
            .stop-button {
                background: #27ae60;
                color: white;
                border: none;
                border-radius: 50px;
                padding: 15px 30px;
                font-size: 16px;
                cursor: pointer;
                margin: 10px;
                display: none;
                transition: background-color 0.3s;
            }
            .stop-button:hover {
                background: #219a52;
            }
            .status {
                margin: 10px 0;
                font-weight: bold;
            }
            .recording {
                color: #e74c3c;
            }
            .ready {
                color: #27ae60;
            }
            audio {
                margin: 10px 0;
                width: 100%;
                max-width: 400px;
            }
            .download-link {
                display: none;
                margin: 10px;
                padding: 10px 20px;
                background: #3498db;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                cursor: pointer;
            }
            .download-link:hover {
                background: #2980b9;
            }
        </style>
        
        <div class="recorder-container">
            <h3>🎙️ Voice Recorder</h3>
            <div id="status" class="status ready">Ready to record</div>
            <button id="recordButton" class="record-button">🎤 Start Recording</button>
            <button id="stopButton" class="stop-button">⏹️ Stop Recording</button>
            <br>
            <audio id="audioPlayback" controls style="display: none;"></audio>
            <br>
            <a id="downloadLink" class="download-link" download="recorded_audio.wav">💾 Download Recording</a>
        </div>
        
        <script>
            let mediaRecorder;
            let recordedChunks = [];
            
            const recordButton = document.getElementById('recordButton');
            const stopButton = document.getElementById('stopButton');
            const status = document.getElementById('status');
            const audioPlayback = document.getElementById('audioPlayback');
            const downloadLink = document.getElementById('downloadLink');
            
            recordButton.onclick = async () => {
                try {
                    const stream = await navigator.mediaDevices.getUserMedia({ 
                        audio: {
                            echoCancellation: true,
                            noiseSuppression: true,
                            autoGainControl: true
                        } 
                    });
                    
                    mediaRecorder = new MediaRecorder(stream);
                    recordedChunks = [];
                    
                    mediaRecorder.ondataavailable = (event) => {
                        if (event.data.size > 0) {
                            recordedChunks.push(event.data);
                        }
                    };
                    
                    mediaRecorder.onstop = () => {
                        const blob = new Blob(recordedChunks, { type: 'audio/wav' });
                        const audioURL = URL.createObjectURL(blob);
                        
                        audioPlayback.src = audioURL;
                        audioPlayback.style.display = 'block';
                        
                        downloadLink.href = audioURL;
                        downloadLink.style.display = 'inline-block';
                        
                        status.textContent = '✅ Recording completed! You can play or download it.';
                        status.className = 'status ready';
                        
                        // Stop all tracks
                        stream.getTracks().forEach(track => track.stop());
                    };
                    
                    mediaRecorder.start();
                    
                    recordButton.style.display = 'none';
                    stopButton.style.display = 'inline-block';
                    status.textContent = '🔴 Recording... Speak clearly about your civic issue';
                    status.className = 'status recording';
                    
                } catch (error) {
                    console.error('Error accessing microphone:', error);
                    status.textContent = '❌ Microphone access denied. Please allow microphone permission.';
                    status.className = 'status';
                }
            };
            
            stopButton.onclick = () => {
                if (mediaRecorder && mediaRecorder.state === 'recording') {
                    mediaRecorder.stop();
                    
                    recordButton.style.display = 'inline-block';
                    stopButton.style.display = 'none';
                    status.textContent = '⏳ Processing recording...';
                }
            };
        </script>
    </div>
    """
    
    return components.html(html_code, height=400)