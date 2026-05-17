document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('inputText');
    input.addEventListener('input', () => {
        document.getElementById('charCount').textContent = input.value.length;
    });
});

async function humanize() {
    const text = document.getElementById('inputText').value;
    const btn = document.getElementById('humanizeBtn');
    const err = document.getElementById('error');
    err.classList.add('hidden');

    if (text.length < 30) {
        err.textContent = 'Text must be at least 30 characters.';
        err.classList.remove('hidden');
        return;
    }

    btn.disabled = true;
    btn.querySelector('.btn-text').classList.add('hidden');
    btn.querySelector('.btn-loader').classList.remove('hidden');

    try {
        const res = await fetch('/api/humanize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: new URLSearchParams({ text }).toString(),
        });
        const data = await res.json();

        if (data.success) {
            document.getElementById('outputText').textContent = data.humanized;
            document.getElementById('resultSection').classList.remove('hidden');

            const stats = document.getElementById('stats');
            const s = data.stats;
            let note = `Original: ${s.original_words} words → Humanized: ${s.humanized_words} words`;
            if (s.used_fallback) note += ' • Basic mode (AI model rate-limited)';
            stats.textContent = note;

            document.getElementById('resultSection').scrollIntoView({ behavior: 'smooth', block: 'start' });
        } else {
            err.textContent = data.error || 'Failed to process';
            err.classList.remove('hidden');
        }
    } catch (e) {
        err.textContent = 'Network error. Please try again.';
        err.classList.remove('hidden');
    } finally {
        btn.disabled = false;
        btn.querySelector('.btn-text').classList.remove('hidden');
        btn.querySelector('.btn-loader').classList.add('hidden');
    }
}

function copyResult() {
    const text = document.getElementById('outputText').textContent;
    navigator.clipboard.writeText(text).then(() => {
        const btn = document.querySelector('.actions button:first-child');
        const orig = btn.textContent;
        btn.textContent = 'Copied!';
        setTimeout(() => btn.textContent = orig, 1500);
    }).catch(() => {
        const range = document.createRange();
        const sel = window.getSelection();
        range.selectNodeContents(document.getElementById('outputText'));
        sel.removeAllRanges();
        sel.addRange(range);
    });
}

function swapResult() {
    const output = document.getElementById('outputText').textContent;
    document.getElementById('inputText').value = output;
    document.getElementById('charCount').textContent = output.length;
    document.getElementById('resultSection').classList.add('hidden');
    window.scrollTo({ top: 0, behavior: 'smooth' });
}
