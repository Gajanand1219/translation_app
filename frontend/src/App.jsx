import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  Languages, 
  ArrowRightLeft, 
  Copy, 
  Trash2, 
  Loader2, 
  Sun, 
  Moon, 
  Sparkles 
} from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000';


const LANGUAGES = [
  { code: 'en', name: 'English' },
  { code: 'hi', name: 'Hindi' },
  { code: 'zh-CN', name: 'Chinese' },
  { code: 'ja', name: 'Japanese' },
  { code: 'fr', name: 'French' },
  { code: 'de', name: 'German' },
  { code: 'es', name: 'Spanish' },
];

function App() {
  const [inputText, setInputText] = useState('');
  const [outputText, setOutputText] = useState('');
  const [sourceLang, setSourceLang] = useState('en');
  const [targetLang, setTargetLang] = useState('hi');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isDarkMode, setIsDarkMode] = useState(true);
  const [showToast, setShowToast] = useState(false);
  const [toastMsg, setToastMsg] = useState('');

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', isDarkMode ? 'dark' : 'light');
  }, [isDarkMode]);

  const handleSourceLangChange = (val) => {
    if (val === targetLang) {
      setTargetLang(sourceLang);
    }
    setSourceLang(val);
  };

  const handleTargetLangChange = (val) => {
    if (val === sourceLang) {
      setSourceLang(targetLang);
    }
    setTargetLang(val);
  };

  const handleTranslate = async () => {
    if (!inputText.trim()) return;

    setIsLoading(true);
    setError(null);

    try {
  

      const response = await axios.post(
        `${API_BASE_URL}/translate`,
        {
          text: inputText,
          source_lang: sourceLang,
          target_lang: targetLang
        }
      );
      setOutputText(response.data.translated_text);
    } catch (err) {
      console.error(err);
      setError('Failed to translate. Please ensure the backend is running.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSwap = () => {
    setSourceLang(targetLang);
    setTargetLang(sourceLang);
    setInputText(outputText);
    setOutputText(inputText);
  };

  const handleCopy = (text) => {
    if (!text) return;
    navigator.clipboard.writeText(text);
    setToastMsg('Copied to clipboard!');
    setShowToast(true);
    setTimeout(() => setShowToast(false), 2000);
  };

  const handleClear = () => {
    setInputText('');
    setOutputText('');
    setError(null);
  };

  return (
    <div className="app-container">
      <button 
        className="theme-toggle" 
        onClick={() => setIsDarkMode(!isDarkMode)}
        title="Toggle Theme"
      >
        {isDarkMode ? <Sun size={20} /> : <Moon size={20} />}
      </button>

      <div className="glass-card">
        <header className="header">
          <h1>
            <Sparkles size={28} style={{ display: 'inline', marginRight: '10px', verticalAlign: 'middle' }} />
            AI Translate
          </h1>
          <p>Powered by Hunyuan 1.8B Model</p>
        </header>

        <div className="translator-grid">
          {/* Left Side - Input */}
          <div className="panel">
            <div className="lang-selectors">
              <div className="select-wrapper">
                <select 
                  value={sourceLang} 
                  onChange={(e) => handleSourceLangChange(e.target.value)}
                >
                  {LANGUAGES.map(lang => (
                    <option key={lang.code} value={lang.code}>{lang.name}</option>
                  ))}
                </select>
              </div>
              
             <button className="swap-btn" onClick={handleSwap} title="Swap Languages">
                <ArrowRightLeft size={18} />
              </button> 
            </div>

            <div className="text-area-container">
              <textarea 
                placeholder="Enter text here..."
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
              />
              <div className="actions">
                <button className="icon-btn" onClick={() => handleCopy(inputText)} title="Copy Source">
                  <Copy size={18} />
                </button>
                <button className="icon-btn" onClick={handleClear} title="Clear All">
                  <Trash2 size={18} />
                </button>
              </div>
            </div>
          </div>

          {/* Right Side - Output */}
          <div className="panel">
            <div className="lang-selectors">
              <div className="select-wrapper">
                <select 
                  value={targetLang} 
                  onChange={(e) => handleTargetLangChange(e.target.value)}
                >
                  {LANGUAGES.map(lang => (
                    <option key={lang.code} value={lang.code}>{lang.name}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="text-area-container">
              {isLoading ? (
                <div className="output-area" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Loader2 className="loading-spinner" size={40} color="#6366f1" />
                </div>
              ) : (
                <div className="output-area">
                  {error ? (
                    <span style={{ color: 'var(--error)' }}>{error}</span>
                  ) : (
                    outputText || <span style={{ color: 'var(--text-muted)' }}>Translation will appear here...</span>
                  )}
                </div>
              )}
              <div className="actions">
                <button className="icon-btn" onClick={() => handleCopy(outputText)} title="Copy Translation">
                  <Copy size={18} />
                </button>
              </div>
            </div>
          </div>
        </div>

        <div className="translate-btn-container">
          <button 
            className="translate-btn" 
            onClick={handleTranslate}
            disabled={isLoading || !inputText.trim()}
          >
            {isLoading ? 'Translating...' : 'Translate'}
            {!isLoading && <Languages size={20} />}
          </button>
        </div>
      </div>

      {showToast && <div className="toast">{toastMsg}</div>}
    </div>
  );
}

export default App;
