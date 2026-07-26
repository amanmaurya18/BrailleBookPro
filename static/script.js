(() => {
    const byId = (id) => document.getElementById(id);
    const elements = {
        textInput: byId('textInput'),
        fileInput: byId('fileInput'),
        dropZone: byId('dropZone'),
        fileNameBadge: byId('fileNameBadge'),
        fileNameText: byId('fileNameText'),
        brailleText: byId('brailleText'),
        originalText: byId('originalTextView'),
        language: byId('langSelect'),
        languageBadge: byId('langBadge'),
        spinner: byId('loadingSpinner'),
        toast: byId('toast'),
        toastIcon: byId('toastIcon'),
        toastMessage: byId('toastMessage'),
        referenceModal: byId('modalRefChart'),
        historyModal: byId('modalHistory'),
        referenceGrid: byId('refGrid'),
        historyList: byId('historyList'),
        referenceSearch: byId('refSearchInput'),
        speed: byId('speedRange'),
        speedValue: byId('speedVal'),
        voice: byId('voiceSelect'),
        play: byId('btnPlay'),
        pause: byId('btnPause'),
        stop: byId('btnStop')
    };

    let selectedFile = null;
    let referenceData = { en: [], hi: [] };
    let currentReferenceTab = 'en';
    let toastTimer;
    let speechUtterance = null;

    function showToast(message, error = false) {
        clearTimeout(toastTimer);
        elements.toastMessage.textContent = message;
        elements.toast.classList.toggle('error', error);
        elements.toastIcon.className = error ? 'fa-solid fa-circle-exclamation' : 'fa-solid fa-check-circle';
        elements.toast.classList.remove('hidden');
        toastTimer = setTimeout(() => elements.toast.classList.add('hidden'), 3200);
    }

    async function request(url, options = {}) {
        const response = await fetch(url, options);
        const contentType = response.headers.get('content-type') || '';
        if (!contentType.includes('application/json')) {
            throw new Error('The application API is not available on this deployment.');
        }
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'The request could not be completed.');
        return data;
    }

    function setLoading(isLoading) {
        elements.spinner.classList.toggle('hidden', !isLoading);
        byId('btnConvert').disabled = isLoading;
        byId('btnTranslate').disabled = isLoading;
    }

    function updateResult(data) {
        const stats = data.stats || {};
        elements.brailleText.textContent = data.braille || 'No Braille output';
        elements.originalText.textContent = data.original_text || data.translated_text || elements.textInput.value;
        elements.languageBadge.textContent = (data.language || 'auto').toUpperCase();
        byId('statChars').textContent = stats.chars ?? 0;
        byId('statWords').textContent = stats.words ?? 0;
        byId('statLines').textContent = stats.lines ?? 0;
        byId('statReadTime').textContent = `${stats.reading_time_sec ?? 0}s`;
    }

    async function convert() {
        setLoading(true);
        try {
            let data;
            if (selectedFile) {
                const form = new FormData();
                form.append('file', selectedFile);
                form.append('language', elements.language.value);
                data = await request('/api/upload', { method: 'POST', body: form });
                elements.textInput.value = data.original_text || '';
            } else {
                const text = elements.textInput.value.trim();
                if (!text) throw new Error('Enter text or choose a file first.');
                data = await request('/api/convert', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text, language: elements.language.value })
                });
            }
            updateResult(data);
            showToast('Braille conversion completed.');
        } catch (error) {
            showToast(error.message, true);
        } finally {
            setLoading(false);
        }
    }

    async function translate() {
        const text = elements.textInput.value.trim();
        if (!text) return showToast('Enter text to translate first.', true);
        const targetLanguage = elements.language.value === 'hi' ? 'hi' : 'en';
        setLoading(true);
        try {
            const data = await request('/api/translate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text, target_lang: targetLanguage })
            });
            elements.textInput.value = data.translated_text;
            updateResult(data);
            showToast('Translation completed.');
        } catch (error) {
            showToast(error.message, true);
        } finally {
            setLoading(false);
        }
    }

    function selectFile(file) {
        if (!file) return;
        if (file.size > 16 * 1024 * 1024) return showToast('Files must be 16 MB or smaller.', true);
        selectedFile = file;
        elements.fileNameText.textContent = file.name;
        elements.fileNameBadge.classList.remove('hidden');
    }

    function clearFile() {
        selectedFile = null;
        elements.fileInput.value = '';
        elements.fileNameBadge.classList.add('hidden');
    }

    function reset() {
        clearFile();
        elements.textInput.value = '';
        elements.brailleText.textContent = '⠓⠑⠇⠇⠕ ⠺⠕⠗⠇⠙';
        elements.originalText.textContent = 'Hello World';
        elements.languageBadge.textContent = 'AUTO';
        ['statChars', 'statWords', 'statLines'].forEach((id) => { byId(id).textContent = '0'; });
        byId('statReadTime').textContent = '0s';
    }

    async function copyText(value, label) {
        try {
            await navigator.clipboard.writeText(value);
            showToast(`${label} copied.`);
        } catch {
            showToast('Clipboard access was blocked.', true);
        }
    }

    function downloadText() {
        const blob = new Blob([elements.brailleText.textContent], { type: 'text/plain;charset=utf-8' });
        const link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = 'braille_output.txt';
        link.click();
        URL.revokeObjectURL(link.href);
    }

    async function openReference() {
        elements.referenceModal.classList.remove('hidden');
        if (referenceData.en.length || referenceData.hi.length) return renderReference();
        elements.referenceGrid.innerHTML = '<div class="empty-state">Loading reference chart…</div>';
        try {
            const data = await request('/api/reference');
            referenceData = { en: data.english || data.en || [], hi: data.hindi || data.hi || [] };
            renderReference();
        } catch (error) {
            elements.referenceGrid.innerHTML = `<div class="empty-state">${error.message}</div>`;
        }
    }

    function renderReference() {
        const search = elements.referenceSearch.value.trim().toLowerCase();
        const items = (referenceData[currentReferenceTab] || []).filter((item) => item.char.toLowerCase().includes(search));
        elements.referenceGrid.innerHTML = items.length
            ? items.map((item) => `<div class="ref-item"><span class="ref-char"></span><strong class="ref-braille"></strong></div>`).join('')
            : '<div class="empty-state">No matching characters found.</div>';
        elements.referenceGrid.querySelectorAll('.ref-item').forEach((node, index) => {
            node.querySelector('.ref-char').textContent = items[index].char;
            node.querySelector('.ref-braille').textContent = items[index].braille;
        });
    }

    async function openHistory() {
        elements.historyModal.classList.remove('hidden');
        elements.historyList.innerHTML = '<div class="empty-state">Loading history…</div>';
        try {
            const data = await request('/api/history');
            const history = data.history || [];
            elements.historyList.innerHTML = history.length
                ? history.map(() => '<article class="history-item"><div class="history-meta"><span></span><time></time></div><p class="history-original"></p><p class="history-braille"></p></article>').join('')
                : '<div class="empty-state">No conversions saved yet.</div>';
            elements.historyList.querySelectorAll('.history-item').forEach((node, index) => {
                const item = history[index];
                node.querySelector('span').textContent = item.filename || 'Typed Text';
                node.querySelector('time').textContent = item.timestamp || '';
                node.querySelector('.history-original').textContent = item.original_snippet || '';
                node.querySelector('.history-braille').textContent = item.braille_snippet || '';
            });
        } catch (error) {
            elements.historyList.innerHTML = `<div class="empty-state">${error.message}</div>`;
        }
    }

    async function clearHistory() {
        try {
            await request('/api/history', { method: 'DELETE' });
            elements.historyList.innerHTML = '<div class="empty-state">No conversions saved yet.</div>';
            showToast('History cleared.');
        } catch (error) {
            showToast(error.message, true);
        }
    }

    function populateVoices() {
        const voices = speechSynthesis.getVoices();
        elements.voice.innerHTML = '<option value="">Default Voice</option>';
        voices.forEach((voice, index) => {
            const option = document.createElement('option');
            option.value = String(index);
            option.textContent = `${voice.name} (${voice.lang})`;
            elements.voice.appendChild(option);
        });
    }

    function updateSpeechButtons(speaking = false, paused = false) {
        elements.play.disabled = speaking && !paused;
        elements.pause.disabled = !speaking;
        elements.stop.disabled = !speaking;
    }

    function playSpeech() {
        if (!('speechSynthesis' in window)) return showToast('Speech playback is not supported in this browser.', true);
        if (speechSynthesis.paused) {
            speechSynthesis.resume();
            updateSpeechButtons(true, false);
            return;
        }
        const text = elements.originalText.textContent.trim();
        if (!text) return showToast('Convert some text before playing audio.', true);
        speechSynthesis.cancel();
        speechUtterance = new SpeechSynthesisUtterance(text);
        speechUtterance.rate = Number(elements.speed.value);
        const voices = speechSynthesis.getVoices();
        if (elements.voice.value) speechUtterance.voice = voices[Number(elements.voice.value)];
        speechUtterance.onend = () => updateSpeechButtons(false, false);
        speechUtterance.onerror = () => updateSpeechButtons(false, false);
        speechSynthesis.speak(speechUtterance);
        updateSpeechButtons(true, false);
    }

    byId('btnConvert').addEventListener('click', convert);
    byId('btnTranslate').addEventListener('click', translate);
    byId('btnClearInput').addEventListener('click', reset);
    byId('btnRemoveFile').addEventListener('click', (event) => { event.stopPropagation(); clearFile(); });
    elements.dropZone.addEventListener('click', () => elements.fileInput.click());
    elements.fileInput.addEventListener('change', () => selectFile(elements.fileInput.files[0]));
    ['dragenter', 'dragover'].forEach((type) => elements.dropZone.addEventListener(type, (event) => { event.preventDefault(); elements.dropZone.classList.add('dragover'); }));
    ['dragleave', 'drop'].forEach((type) => elements.dropZone.addEventListener(type, (event) => { event.preventDefault(); elements.dropZone.classList.remove('dragover'); }));
    elements.dropZone.addEventListener('drop', (event) => selectFile(event.dataTransfer.files[0]));
    byId('btnCopyBraille').addEventListener('click', () => copyText(elements.brailleText.textContent, 'Braille'));
    byId('btnCopyText').addEventListener('click', () => copyText(elements.originalText.textContent, 'Text'));
    byId('btnDownloadBraille').addEventListener('click', downloadText);
    byId('btnRefChart').addEventListener('click', openReference);
    byId('btnCloseRefChart').addEventListener('click', () => elements.referenceModal.classList.add('hidden'));
    byId('btnHistory').addEventListener('click', openHistory);
    byId('btnCloseHistory').addEventListener('click', () => elements.historyModal.classList.add('hidden'));
    byId('btnClearHistory').addEventListener('click', clearHistory);
    elements.referenceSearch.addEventListener('input', renderReference);
    document.querySelectorAll('.tab-btn').forEach((button) => button.addEventListener('click', () => {
        currentReferenceTab = button.dataset.tab;
        document.querySelectorAll('.tab-btn').forEach((tab) => tab.classList.toggle('active', tab === button));
        renderReference();
    }));
    [elements.referenceModal, elements.historyModal].forEach((modal) => modal.addEventListener('click', (event) => { if (event.target === modal) modal.classList.add('hidden'); }));
    document.addEventListener('keydown', (event) => { if (event.key === 'Escape') document.querySelectorAll('.modal-overlay').forEach((modal) => modal.classList.add('hidden')); });
    elements.speed.addEventListener('input', () => { elements.speedValue.textContent = `${Number(elements.speed.value).toFixed(1)}x`; });
    elements.play.addEventListener('click', playSpeech);
    elements.pause.addEventListener('click', () => { speechSynthesis.pause(); updateSpeechButtons(true, true); });
    elements.stop.addEventListener('click', () => { speechSynthesis.cancel(); updateSpeechButtons(false, false); });
    byId('btnDownloadAudio').addEventListener('click', () => showToast('Use the browser speech player to listen to this text.'));
    speechSynthesis.addEventListener?.('voiceschanged', populateVoices);
    populateVoices();
})();
