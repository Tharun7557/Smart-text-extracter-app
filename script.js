// static/script.js
const fileInput = document.getElementById('fileInput');
const dropzone = document.getElementById('dropzone');
const preview = document.getElementById('preview');
const previewPlaceholder = document.getElementById('previewPlaceholder');
const extractBtn = document.getElementById('extractBtn');
const tessLang = document.getElementById('tessLang');
const extractedText = document.getElementById('extractedText');
const translateBtn = document.getElementById('translateBtn');
const translateTo = document.getElementById('translateTo');
const translatedText = document.getElementById('translatedText');
const downloadBtn = document.getElementById('downloadBtn');
const copyBtn = document.getElementById('copyBtn');
const alerts = document.getElementById('alerts');
const themeToggle = document.getElementById('themeToggle');

let currentFile = null;

function showAlert(msg, timeout=5000){
  const div = document.createElement('div');
  div.className = 'alert';
  div.innerText = msg;
  alerts.appendChild(div);
  setTimeout(()=> div.remove(), timeout);
}

fileInput.addEventListener('change', (e) => {
  const f = e.target.files[0];
  handleFileSelect(f);
});

dropzone.addEventListener('dragover', (e) => { e.preventDefault(); dropzone.style.transform='scale(1.01)'; });
dropzone.addEventListener('dragleave', (e) => { dropzone.style.transform=''; });
dropzone.addEventListener('drop', (e) => {
  e.preventDefault();
  dropzone.style.transform='';
  const f = e.dataTransfer.files[0];
  handleFileSelect(f);
});

function handleFileSelect(file){
  if(!file) return;
  if(!file.type.startsWith('image/')){ showAlert('Please select an image file.'); return; }
  currentFile = file;
  const url = URL.createObjectURL(file);
  preview.src = url;
  preview.style.display = 'block';
  previewPlaceholder.style.display = 'none';
}

extractBtn.addEventListener('click', async () => {
  if(!currentFile){ showAlert('No image selected.'); return; }
  const form = new FormData();
  form.append('file', currentFile);
  form.append('lang', tessLang.value);
  showAlert('Uploading image for OCR...', 3000);
  try{
    const res = await fetch('/api/extract', { method:'POST', body: form });
    if(!res.ok){
      const err = await res.json().catch(()=>({detail:'Extraction failed'}));
      showAlert(err.detail || 'Extraction failed');
      return;
    }
    const data = await res.json();
    extractedText.value = data.text || '';
    if(!data.text) showAlert('No text found in the image.', 3500);
    else showAlert('Extraction complete.', 2200);
  }catch(e){
    showAlert('Network error: ' + e.message);
  }
});

translateBtn.addEventListener('click', async () => {
  const text = extractedText.value.trim();
  if(!text){ showAlert('No text to translate.'); return; }
  const form = new FormData();
  form.append('text', text);
  form.append('target_lang', translateTo.value);
  showAlert('Translating...', 3000);
  try{
    const res = await fetch('/api/translate', { method:'POST', body: form });
    if(!res.ok){
      const err = await res.json().catch(()=>({detail:'Translation failed'}));
      showAlert(err.detail || 'Translation failed');
      return;
    }
    const data = await res.json();
    translatedText.value = data.translated || '';
    showAlert('Translation complete.', 2000);
  }catch(e){ showAlert('Network error: ' + e.message); }
});

downloadBtn.addEventListener('click', async () => {
  const text = (translatedText.value || extractedText.value).trim();
  if(!text){ showAlert('No text to download.'); return; }
  const form = new FormData();
  form.append('text', text);
  form.append('filename', 'extracted.docx');
  showAlert('Preparing download...', 2000);
  try{
    const res = await fetch('/api/download', { method:'POST', body: form });
    if(!res.ok){
      const err = await res.json().catch(()=>({detail:'Download failed'}));
      showAlert(err.detail || 'Download failed');
      return;
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'extracted.docx';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    showAlert('Downloaded .docx', 2200);
  }catch(e){ showAlert('Network error: ' + e.message); }
});

copyBtn.addEventListener('click', async () => {
  const text = (translatedText.value || extractedText.value).trim();
  if(!text){ showAlert('No text to copy.'); return; }
  try{
    await navigator.clipboard.writeText(text);
    showAlert('Text copied to clipboard.', 2000);
  }catch(e){ showAlert('Copy failed: ' + e.message); }
});

// theme toggle (simple)
themeToggle.addEventListener('change', (e) => {
  if(e.target.checked){
    document.documentElement.style.setProperty('--bg', '#f6f8fb');
    document.body.style.background = 'linear-gradient(160deg,#eef2ff 0%, #f8fafc 100%)';
    document.body.style.color = '#06121a';
  } else {
    document.documentElement.style.setProperty('--bg', '#0f1724');
    document.body.style.background = 'linear-gradient(160deg,#071028 0%, #0b1220 100%)';
    document.body.style.color = '#e6eef8';
  }
});
