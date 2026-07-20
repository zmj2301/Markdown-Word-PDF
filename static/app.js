const editor = document.getElementById('editor');
const preview = document.getElementById('preview');
const fileInput = document.getElementById('fileInput');
const btnDocx = document.getElementById('btnDocx');
const btnPdf = document.getElementById('btnPdf');

function renderPreview() {
  const text = editor.value;
  const html = marked.parse(text);
  preview.innerHTML = html;
  if (window.renderMathInElement) {
    renderMathInElement(preview, {
      delimiters: [
        { left: '$$', right: '$$', display: true },
        { left: '$', right: '$', display: false }
      ]
    });
  }
}

let renderTimer;
editor.addEventListener('input', () => {
  clearTimeout(renderTimer);
  renderTimer = setTimeout(renderPreview, 300);
});

fileInput.addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = (ev) => {
    editor.value = ev.target.result;
    renderPreview();
  };
  reader.readAsText(file);
});

function getContent() {
  return editor.value.trim() || '';
}

function exportDocx() {
  const content = getContent();
  if (!content) { alert('请输入内容'); return; }
  const form = new FormData();
  form.append('content', content);
  fetch('/convert/docx', { method: 'POST', body: form })
    .then(r => {
      if (!r.ok) throw new Error('转换失败');
      return r.blob();
    })
    .then(blob => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'output.docx';
      a.click();
    })
    .catch(e => alert(e.message));
}

function exportPdf() {
  const content = getContent();
  if (!content) { alert('请输入内容'); return; }
  const form = new FormData();
  form.append('content', content);
  fetch('/convert/pdf', { method: 'POST', body: form })
    .then(r => {
      if (r.status === 501) throw new Error('PDF 转换暂不可用（未配置转换服务）');
      if (!r.ok) throw new Error('转换失败');
      return r.blob();
    })
    .then(blob => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'output.pdf';
      a.click();
    })
    .catch(e => alert(e.message));
}

btnDocx.addEventListener('click', exportDocx);
btnPdf.addEventListener('click', exportPdf);

document.addEventListener('DOMContentLoaded', () => {
  if (editor.value) renderPreview();
});
