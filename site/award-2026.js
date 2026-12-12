// Progressive enhancement: the certificate link still works without JavaScript.
(() => {
  'use strict';
  const dialog = document.getElementById('cert-view');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const fullImage = dialog.querySelector('img');
  const title = document.getElementById('cert-view-title');
  const closeButton = dialog.querySelector('button');
  let activeTrigger;
  document.querySelectorAll('a.cert-button').forEach(trigger => {
    trigger.addEventListener('click', event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (dialog.open) return;
      const original = trigger.querySelector('img');
      if (!original) return;
      title.textContent = trigger.dataset.certTitle || 'Грамота крупным планом';
      fullImage.src = trigger.href;
      fullImage.alt = original.alt;
      dialog.showModal();
      activeTrigger = trigger;
      document.body.classList.add('award-view-open');
      event.preventDefault();
    });
  });
  closeButton.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
  dialog.addEventListener('close', () => {
    document.body.classList.remove('award-view-open');
    activeTrigger?.focus({ preventScroll: true });
    activeTrigger = undefined;
  });
})();
