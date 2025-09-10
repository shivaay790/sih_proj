import React, { useState, useEffect } from 'react';

const TextToSpeech = ({ text, language = 'en', autoPlay = false }) => {
  const [isSupported, setIsSupported] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [voices, setVoices] = useState([]);
  const [selectedVoice, setSelectedVoice] = useState(null);
  const [speechSynthesis, setSpeechSynthesis] = useState(null);

  useEffect(() => {
    // Check for browser support
    if ('speechSynthesis' in window) {
      setIsSupported(true);
      setSpeechSynthesis(window.speechSynthesis);
      
      // Load available voices
      const loadVoices = () => {
        const availableVoices = window.speechSynthesis.getVoices();
        setVoices(availableVoices);
        
        // Select default voice for language
        const defaultVoice = availableVoices.find(voice => 
          voice.lang.startsWith(language)
        ) || availableVoices[0];
        
        setSelectedVoice(defaultVoice);
      };
      
      // Load voices immediately and on change
      loadVoices();
      window.speechSynthesis.onvoiceschanged = loadVoices;
      
      // Auto-play if enabled
      if (autoPlay && text) {
        speak();
      }
    }
  }, [language, autoPlay, text]);

  const speak = () => {
    if (!speechSynthesis || !text) return;
    
    // Stop any current speech
    speechSynthesis.cancel();
    
    const utterance = new SpeechSynthesisUtterance(text);
    
    if (selectedVoice) {
      utterance.voice = selectedVoice;
    }
    
    utterance.lang = language;
    utterance.rate = 0.9; // Slightly slower for better comprehension
    utterance.pitch = 1;
    utterance.volume = 1;
    
    utterance.onstart = () => {
      setIsPlaying(true);
      setIsPaused(false);
    };
    
    utterance.onend = () => {
      setIsPlaying(false);
      setIsPaused(false);
    };
    
    utterance.onerror = (event) => {
      console.error('Speech synthesis error:', event.error);
      setIsPlaying(false);
      setIsPaused(false);
    };
    
    speechSynthesis.speak(utterance);
  };

  const pause = () => {
    if (speechSynthesis) {
      if (speechSynthesis.speaking && !speechSynthesis.paused) {
        speechSynthesis.pause();
        setIsPaused(true);
      } else if (speechSynthesis.paused) {
        speechSynthesis.resume();
        setIsPaused(false);
      }
    }
  };

  const stop = () => {
    if (speechSynthesis) {
      speechSynthesis.cancel();
      setIsPlaying(false);
      setIsPaused(false);
    }
  };

  if (!isSupported) {
    return (
      <div className="p-2 bg-yellow-50 border border-yellow-200 rounded">
        <p className="text-yellow-800 text-xs">
          Text-to-speech is not supported in your browser.
        </p>
      </div>
    );
  }

  return (
    <div className="flex items-center space-x-2">
      {/* Voice Selection */}
      <select
        value={selectedVoice?.name || ''}
        onChange={(e) => {
          const voice = voices.find(v => v.name === e.target.value);
          setSelectedVoice(voice);
        }}
        className="text-xs border border-gray-300 rounded px-2 py-1"
        disabled={isPlaying}
      >
        {voices
          .filter(voice => voice.lang.startsWith(language))
          .map(voice => (
            <option key={voice.name} value={voice.name}>
              {voice.name} ({voice.lang})
            </option>
          ))
        }
      </select>

      {/* Control Buttons */}
      <div className="flex items-center space-x-1">
        {!isPlaying ? (
          <button
            onClick={speak}
            className="p-1 text-blue-600 hover:text-blue-800 transition-colors"
            title="Play"
          >
            <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
              <path d="M8 5v14l11-7z"/>
            </svg>
          </button>
        ) : (
          <button
            onClick={pause}
            className="p-1 text-yellow-600 hover:text-yellow-800 transition-colors"
            title={isPaused ? "Resume" : "Pause"}
          >
            {isPaused ? (
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                <path d="M8 5v14l11-7z"/>
              </svg>
            ) : (
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
              </svg>
            )}
          </button>
        )}
        
        <button
          onClick={stop}
          className="p-1 text-red-600 hover:text-red-800 transition-colors"
          title="Stop"
        >
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
            <path d="M6 6h12v12H6z"/>
          </svg>
        </button>
      </div>

      {/* Status Indicator */}
      {isPlaying && (
        <div className="flex items-center space-x-1 text-xs text-blue-600">
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
          <span>{isPaused ? 'Paused' : 'Speaking'}</span>
        </div>
      )}
    </div>
  );
};

export default TextToSpeech;
